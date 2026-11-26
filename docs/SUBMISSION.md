# Hackathon submission pack

Fill in the two URLs after deploying, then copy each section into the form.

**1. Project name:** Hiring Compliance Copilot

**2. Track:** Track 2 - Legal, Regulatory & Financial Access

**3. Problem statement**
Kenya's Refugees Act 2021 gives recognised refugees the right to work, yet very few are formally employed. Employers don't know what is legally required (Class M permit, KRA PIN, NSSF, SHIF, Housing Levy, contracts), fear getting it wrong, and refugees face confusing, multi-agency processes, often in a language that isn't their own. A 2026 High Court ruling found refugees had been unlawfully excluded from work permits, showing how much clarity is needed.

**4. Proposed solution**
A web app that turns Kenya's refugee employment, tax, social-security and payment rules into a cited, step-by-step compliance checklist for each hire, plus a multilingual AI copilot grounded only in a verified knowledge base, a payroll calculator, and a readiness tracker refugees can share with employers.

**5. Project description**
Employers answer a short wizard about a candidate (legal status, Refugee ID, Class M permit, KRA/NSSF/SHA, job type, salary, payment method). A deterministic rules engine produces a checklist grouped into *before day one*, *before first payroll* and *ongoing*, each step with an owner, legal basis and official sources. The case status updates as steps are completed. Refugees track their own documents, get a readiness score and next steps, and can share a privacy-safe readiness link (statuses only) that pre-fills an employer's check. The AI copilot answers questions in English, Kiswahili, Somali, Arabic or French, citing the guides it used. Programme admins verify documents, maintain the knowledge base and see the most common blockers.

**6. Main features**
- Compliance wizard + rules engine with cited, owner-assigned steps and live status
- Step tracking with notes, editable answers, print/PDF, AI translation of the checklist
- Multilingual AI copilot grounded in 16 sourced guides (retrieval-augmented), with an offline fallback
- 2026 payroll calculator (PAYE, NSSF Year 4, SHIF, Housing Levy, employer cost)
- Candidate readiness tracker, score, next steps, shareable link/QR (no document numbers stored)
- Admin: document verification, knowledge-base editor, blocker and question analytics
- Role-based security, responsive design

**7. Technologies used**
React 19, Vite, Tailwind CSS v4, FastAPI (Python), SQLAlchemy, PostgreSQL (Supabase), Groq API (Llama 3.3 70B), BM25 retrieval in Python, PyJWT, bcrypt, pytest, Playwright (testing). Hosted on Vercel, Render and Supabase free tiers.

**8. AI integration**
- *Grounded Q&A (RAG):* questions are matched to knowledge-base articles with BM25 search; only those articles are given to the LLM, which must cite them and refuse if they don't cover the question. Users can open every cited guide and its official sources.
- *Multilingual access:* answers in 5 languages; checklists can be AI-translated for candidates, with the English version kept authoritative.
- *Responsible design:* legal decisions come from a deterministic, tested rules engine, not the LLM. AI explains and translates. If AI is unavailable the app still works (guides shown instead).

**9. SDG alignment**
- **SDG 8 Decent Work:** formal, compliant employment with social security and health cover.
- **SDG 10 Reduced Inequalities:** removes information barriers that keep refugees out of formal jobs and financial services.
- **SDG 16 Strong Institutions:** makes laws, rights (incl. the 2026 court ruling) and official processes transparent and accessible.

**10. Expected social impact**
Fewer employers saying "no" out of uncertainty; faster, correct onboarding; refugees knowing exactly which document to get next; programme teams seeing which bottleneck (e.g. pending Class M decisions) blocks the most hires, as evidence for advocacy.

**Evaluation benchmarks**
| Benchmark | How the Copilot addresses it |
|---|---|
| Credential & skills verification | Admin verification of documents; qualification-recognition guidance (KNQA / CUE / KNEC) for regulated professions |
| Access & compliance readiness | Core of the product: work authorisation, tax, NSSF, SHIF, Housing Levy, contracts, payment access |
| Practical & market fit | Built for real employer workflows: per-hire checklist, payroll cost, printable record, pre-fill from candidate code |
| Social & SDG impact | SDG 8/10/16; multilingual; privacy by design; blocker analytics for advocacy |
| Sustainability & scalability | Rules and rates in one tested place; admins update guides without code; free-tier stack; reusable for any employer or county |

**11. GitHub repository URL:** `https://github.com/YOUR-USERNAME/compliance-copilot`

**12. Live application URL:** `https://YOUR-APP.vercel.app`

**13. Brief summary (≈50 words)**
Hiring Compliance Copilot helps Kenyan employers hire refugees lawfully. A rules engine turns a 2-minute wizard into a cited checklist (Class M, KRA PIN, NSSF, SHIF, Housing Levy, contracts, payments) with live status. A multilingual AI copilot answers only from verified guides, and refugees track and share their work readiness.

---

## Demo script (3-4 minutes)

*Open `/health` on Render 2 minutes before to wake the server.*

1. **Problem (20 s):** "The law says refugees can work. Employers still say no, because they don't know the rules."
2. **Employer (90 s):** log in as the demo employer → dashboard with 3 hires in different states → **New compliance check** → paste `demo-dawit` → Pre-fill → set salary 45,000 → Generate. Show the blocker (Class M pending + 2026 court ruling), legal basis & sources, payroll box. Tick steps → status turns to **Compliant**.
3. **Copilot (45 s):** ask in Kiswahili "Je, ninaweza kumlipa mfanyakazi mkimbizi kupitia M-Pesa?" → cited answer → click the guide → official source.
4. **Candidate (30 s):** log in as Amina → readiness score, next steps, share link/QR.
5. **Admin (20 s):** verify a document; show "most common blockers".
6. **Close (15 s):** SDG 8/10/16, rules engine + grounded AI = trustworthy, free to run, easy to update.

Keep a screen recording as backup in case of venue Wi-Fi problems.
