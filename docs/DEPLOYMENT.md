# Deployment guide: GitHub → Supabase → Render → Vercel (all free)

```
Browser ──► Vercel (React frontend) ──HTTPS──► Render (FastAPI backend) ──► Supabase (PostgreSQL)
                                                        └──► Groq (AI, optional)
```

Do the parts **in order**. Allow about 45-60 minutes the first time.

---

## Part A - Push the code to GitHub

### A1. Create the repository on GitHub
1. Sign in at https://github.com (create a free account if needed).
2. Click **+** (top right) → **New repository**.
3. Name: `compliance-copilot`, set to **Public**, and do **NOT** tick "Add a README" / ".gitignore" / "license" (we already have them).
4. Click **Create repository** and copy the URL, e.g. `https://github.com/YOUR-USERNAME/compliance-copilot.git`.

### A2. Tell Git who you are (once per computer)
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

### A3. Initialise, commit and push
Open a terminal **in the `compliance-copilot` folder** (VS Code: *Terminal → New Terminal*):
```bash
git init
git status
```
**Check the `git status` list before going on.** You must NOT see `.env`, `venv/`, `node_modules/` or `*.db`. `.gitignore` hides them. If you see any of them, stop and fix `.gitignore` first.

```bash
git add .
git commit -m "Initial commit: Hiring Compliance Copilot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/compliance-copilot.git
git push -u origin main
```

| Command | What it does |
|---|---|
| `git init` | Turns the folder into a Git repository (creates a hidden `.git` folder) |
| `git add .` | Stages every file not listed in `.gitignore` |
| `git commit -m "..."` | Saves a snapshot with a message |
| `git branch -M main` | Names the branch `main` |
| `git remote add origin URL` | Links your local repo to the GitHub repo |
| `git push -u origin main` | Uploads the commits; `-u` remembers the link so later you just type `git push` |

When asked to log in, use your browser sign-in (Git Credential Manager). GitHub no longer accepts your account password on the command line. If you are asked for a password, create a **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens) and paste that instead.

Refresh the GitHub page: you should see `backend/`, `frontend/`, `docs/`, `README.md`, `render.yaml`. Open `backend/` and confirm there is **no `.env`** file.

**Later changes:** `git add .` → `git commit -m "Describe change"` → `git push`. Render and Vercel redeploy automatically.

### Common Git errors
| Error | Fix |
|---|---|
| `remote origin already exists` | `git remote set-url origin https://github.com/YOU/compliance-copilot.git` |
| `failed to push some refs` / `rejected (fetch first)` | You created the repo with a README. Run `git pull origin main --allow-unrelated-histories`, then `git push` |
| `src refspec main does not match any` | You have no commit yet. Run `git add .` and `git commit` first |
| `Permission denied` / `403` | Sign in with the correct GitHub account, or use a Personal Access Token |
| You committed `.env` by mistake | `git rm --cached backend/.env` → commit → push, **and change every secret in it** (keys stay in Git history) |

---

## Part B - Create the database (Supabase)

1. Go to https://supabase.com → **Start your project** → sign in with GitHub.
2. **New project**: name `compliance-copilot`, choose a strong **database password** using **letters and numbers only** (symbols like `@ # / ?` break connection URLs). Pick the region closest to your users (e.g. an EU or South Africa region) → **Create**.
3. Wait ~2 minutes for it to start.
4. Click **Connect** (top of the project page) → choose **Session pooler**. Copy the URI. It looks like:
   ```
   postgresql://postgres.abcdefghijklmnop:[YOUR-PASSWORD]@aws-0-eu-central-1.pooler.supabase.com:5432/postgres
   ```
5. Replace `[YOUR-PASSWORD]` with your database password (remove the brackets). This is your **DATABASE_URL**. Keep it secret.

> **Why "Session pooler"?** Render cannot reach Supabase's *direct* connection (it is IPv6 only on the free plan). The session pooler works over IPv4 and supports everything SQLAlchemy needs.

You do **not** need to create tables: the backend creates them and inserts demo data on first start.

*Optional local test:* put the URL in `backend/.env` as `DATABASE_URL=...`, run `uvicorn app.main:app --reload`, then check Supabase → **Table Editor**: you should see `users`, `hiring_cases`, `kb_articles`, etc.

---

## Part C - Deploy the backend (Render)

1. Go to https://render.com → **Get Started** → sign up **with GitHub**.
2. **New +** → **Web Service** → connect your GitHub account → select `compliance-copilot`.
3. Fill in:

| Field | Value |
|---|---|
| Name | `compliance-copilot-api` |
| Language / Runtime | **Python 3** |
| Branch | `main` |
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | **Free** |

4. **Environment Variables** → add:

| Key | Value |
|---|---|
| `PYTHON_VERSION` | `3.13.5` |
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | your Supabase Session pooler URL (Part B) |
| `JWT_SECRET` | a long random string. Generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `ALLOWED_ORIGINS` | `http://localhost:5173` for now (you'll add the Vercel URL in Part E) |
| `GROQ_API_KEY` | your key from https://console.groq.com/keys (optional, enables AI) |
| `ADMIN_EMAIL` | the email you'll use as admin |
| `ADMIN_PASSWORD` | a strong admin password |
| `SEED_DEMO_DATA` | `true` |

5. Click **Create Web Service**. Watch the **Logs**: the build takes 2-4 minutes. Success looks like:
   ```
   INFO app.seed: Admin account created: you@example.com
   INFO app.seed: Knowledge base loaded (16 articles).
   INFO app.seed: Demo data seeded (1 employer, 3 candidates, 3 cases).
   INFO compliance-copilot: Startup complete. AI enabled: True
   ==> Your service is live
   ```
6. Copy your URL (e.g. `https://compliance-copilot-api.onrender.com`) and test:
   - `https://compliance-copilot-api.onrender.com/health` should return `{"status":"ok",...,"ai_enabled":true}`
   - `https://compliance-copilot-api.onrender.com/docs` shows the API docs

---

## Part D - Deploy the frontend (Vercel)

1. Go to https://vercel.com → **Sign Up** → **Continue with GitHub**.
2. **Add New...** → **Project** → **Import** `compliance-copilot`.
3. Configure:

| Field | Value |
|---|---|
| Framework Preset | **Vite** (auto-detected) |
| Root Directory | click **Edit** → choose `frontend` |
| Build Command | `npm run build` (default) |
| Output Directory | `dist` (default) |

4. **Environment Variables**: `VITE_API_URL` = your Render URL **without a trailing slash**, e.g. `https://compliance-copilot-api.onrender.com`
5. **Deploy**. After ~1 minute you get a URL like `https://compliance-copilot-xyz.vercel.app`.

> `VITE_` variables are baked in at **build time**. If you change `VITE_API_URL` later, go to *Deployments → ... → Redeploy*.
> `frontend/vercel.json` makes page refreshes on routes like `/guides/class-m-permit` work (otherwise Vercel would return 404).

---

## Part E - Connect frontend and backend (CORS)

The backend only accepts requests from websites listed in `ALLOWED_ORIGINS`.

1. Render → your service → **Environment** → edit `ALLOWED_ORIGINS`:
   ```
   https://compliance-copilot-xyz.vercel.app,http://localhost:5173
   ```
   (your exact Vercel URL, no trailing slash, comma-separated, no spaces needed)
2. **Save Changes**. Render redeploys automatically (~2 min).

---

## Part F - Test the live app

1. Open your Vercel URL. The landing page loads.
2. Open **Payroll calculator** (no login): KSh 100,000 gross should give net pay KSh 70,441.65.
3. **Log in** → "Use Employer" → 3 demo hires → open one → tick a step → status updates.
4. **New compliance check** → paste the code `demo-dawit` → **Pre-fill** → generate a checklist.
5. **Ask the Copilot** a question in Kiswahili. With a Groq key you get a cited AI answer; without one, the matching guides.
6. Log in with your `ADMIN_EMAIL` → verify a candidate document → edit a knowledge-base article.
6. Run through [`TESTING_CHECKLIST.md`](TESTING_CHECKLIST.md).

**Before your demo:** open `https://YOUR-API.onrender.com/health` 1-2 minutes before you present, so the free server is awake.

---

## Troubleshooting

| Symptom | Likely cause → fix |
|---|---|
| Frontend shows "Cannot reach the server" | `VITE_API_URL` wrong or has a trailing `/` → fix in Vercel and **Redeploy**. Or Render is waking up, so wait 60 s |
| Browser console: "blocked by CORS policy" | Vercel URL missing from `ALLOWED_ORIGINS` on Render, or typo / trailing slash |
| Render log: `connection refused` / `Network is unreachable` | You used Supabase's *direct* connection. Use the **Session pooler** URL |
| Render log: `password authentication failed` | Wrong DB password in `DATABASE_URL`, or `[ ]` brackets left in |
| Render log: `RuntimeError: JWT_SECRET must be set` | Add `JWT_SECRET` env var |
| Render log: `ModuleNotFoundError` | Root Directory isn't `backend`, or Build Command wrong |
| Refreshing a page on Vercel gives 404 | Root Directory must be `frontend` so `vercel.json` is used |
| `ai_enabled: false` on /health | `GROQ_API_KEY` missing/wrong. The checklist, payroll and guides still work; the Copilot shows matching guides and translation is off |
| AI stops working mid-demo | Groq free-tier rate limit (HTTP 429). The Copilot falls back to matching guides automatically; it resets after a short wait |
| No admin account in production | `ADMIN_EMAIL`/`ADMIN_PASSWORD` not set before first start. Set them and redeploy (admin is created on startup) |

## Free-tier limits to know

| Service | Limit | Impact |
|---|---|---|
| Render free web service | Sleeps after 15 min without traffic; disk is wiped on restart | First request after idle is slow. Never use SQLite there (we use Supabase) |
| Supabase free | Small DB size limit; projects pause after a period of inactivity | Plenty for the hackathon. Un-pause from the dashboard if needed |
| Vercel Hobby | Generous bandwidth/builds for personal projects | No practical limit for a demo |
| Groq free | Per-minute and per-day request/token limits (see your console's Limits page) | Copilot falls back to showing the matching guides |
