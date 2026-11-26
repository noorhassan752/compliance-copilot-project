# Hiring Compliance Copilot

**Step-by-step, cited guidance for hiring refugee talent lawfully in Kenya.**
PLP x ILO Mini Hackathon 2026 - **Track 2: Legal, Regulatory & Financial Access** (SDG 8, 10, 16)

Kenya's Refugees Act 2021 (s.28(5)) gives recognised refugees the right to work, but employers hesitate: Class M permits, KRA PINs, NSSF, SHIF, the Housing Levy and how to pay someone safely all feel uncertain. The Copilot turns those rules into a clear checklist, explains them in five languages, and tracks each hire until it is compliant.

> General information based on Kenyan rules checked on **26 November 2026** - not legal advice.

## Features

**Employers**
- **Compliance check wizard** → a deterministic rules engine produces a checklist split into *before day one* (blockers), *before first payroll* and *ongoing*. Every step has an owner, its legal basis and official sources.
- Live status: **Not ready / Can start - finish before first payroll / Compliant**, recalculated as steps are ticked off; notes per step; update answers without losing progress.
- **Pre-fill from a candidate's readiness code**, print/PDF, and **AI translation** of the checklist (Kiswahili, Somali, Arabic, French) to share with the candidate.
- Payroll estimate inside each case.

**Refugee professionals**
- Track documents (Refugee ID, Class M, KRA PIN, SHA, NSSF, own-name SIM/mobile money, bank, qualifications) → **readiness score** and personalised next steps.
- **Share link + QR** for employers. Shows statuses only: no document numbers or scans are ever stored.

**Everyone**
- **AI Copilot** (Groq Llama 3.3, free tier) that answers **only** from a curated knowledge base (BM25 retrieval + grounded prompt), cites the guides, answers in 5 languages and falls back to showing the matching guides when AI is unavailable.
- **16 sourced guides** with last-reviewed dates (Refugees Act, Class M, 2026 High Court ruling, asylum seekers, EAC/Class R, KRA PIN, PAYE, NSSF Year 4, SHIF, Housing Levy, mobile money & banking, movement, contracts, qualifications, data protection, where to get help).
- **Payroll calculator** (public): PAYE bands + personal relief, NSSF Year 4 (LEL 9,000 / UEL 108,000), SHIF 2.75% (min 300), Housing Levy 1.5% + employer costs.

**Programme admin**
- Impact dashboard (cases by status, most common blockers, Copilot usage), **verify candidate documents** after seeing originals, **edit the knowledge base** (changes take effect in the Copilot immediately), recent questions.

**Security & privacy**: bcrypt + JWT, role-based access, per-user case isolation, candidates can't self-verify, verification resets when a document changes, daily Copilot limits, strict input validation, no stack traces exposed, secrets only in environment variables.

## Tech stack

| Layer | Technology | Free hosting |
|---|---|---|
| Frontend | React 19, Vite, Tailwind CSS v4, React Router, qrcode.react | Vercel |
| Backend | Python 3.13, FastAPI, SQLAlchemy 2, Pydantic | Render |
| Database | PostgreSQL (SQLite locally) | Supabase |
| AI | Groq API (Llama 3.3 70B) + pure-Python BM25 retrieval | Groq free tier |

## Project structure

```
compliance-copilot/
├── backend/
│   ├── app/
│   │   ├── main.py  config.py  database.py  models.py  schemas.py  security.py  seed.py
│   │   ├── routes/      auth, cases, readiness, knowledge (guides, copilot, payroll), admin
│   │   └── services/    rules_engine, payroll, kb_content, retrieval, ai_service, readiness
│   ├── tests/           33 pytest tests (rules, payroll maths, retrieval, API flows)
│   ├── requirements.txt  requirements-dev.txt  .env.example
├── frontend/            React app (src/pages, src/components, src/lib), vercel.json
├── docs/                DEPLOYMENT.md, TESTING_CHECKLIST.md, SUBMISSION.md
├── render.yaml  .gitignore  LICENSE  README.md
```

## Run locally

Prerequisites: Python 3.11+, Node.js 20+, Git.

**Backend** (terminal 1)
```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Mac/Linux: source venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env           # Mac/Linux: cp .env.example .env
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs. A local SQLite database with guides and demo data is created automatically. Add `GROQ_API_KEY` to `backend/.env` to enable AI answers and translation.

**Frontend** (terminal 2)
```bash
cd frontend
npm install
copy .env.example .env           # Mac/Linux: cp .env.example .env
npm run dev
```
Open http://localhost:5173.

**Demo accounts** (fictional people)

| Role | Email | Password |
|---|---|---|
| Employer | employer@copilot.demo | Demo@2026 |
| Refugee candidate | amina@copilot.demo (also dawit@, eric@) | Demo@2026 |
| Admin (local only) | admin@copilot.demo | Admin@2026 |

Readiness codes to try in "Pre-fill": `demo-dawit`, `demo-amina`, `demo-eric`.

**Tests**
```bash
cd backend
pytest -v
```

## Deployment

Step by step in **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)**: GitHub → Supabase → Render → Vercel.

## Keeping the rules current

- Payroll rates live in one place: `backend/app/services/payroll.py` (`RATES`, with `as_of` date).
- Legal guidance: edit articles in the admin **Knowledge base** page (or `kb_content.py` for the initial seed). Update "last reviewed" when you re-check a source.
- Checklist logic: `backend/app/services/rules_engine.py`, covered by `tests/test_rules_and_payroll.py`.

## Limitations

- Guidance, not legal advice; rules change (e.g. pending PAYE reforms, implementation of the 2026 High Court ruling).
- Assumes a resident employee with no extra benefits/reliefs; does not file returns or make payments.
- AI translation is for convenience; the English checklist is authoritative.
- Free hosting: the backend sleeps after 15 minutes idle (first request can take up to a minute).

## License

MIT - see [LICENSE](LICENSE).
