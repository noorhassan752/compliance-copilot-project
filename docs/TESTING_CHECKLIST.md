# Testing checklist

Tick each item on the **live** site before submitting.

## Automated
- [ ] `cd backend && pytest -v` → 33 passed

## Public pages
- [ ] Landing page loads; "Guides" and "Payroll calculator" work without logging in
- [ ] Payroll: KSh 100,000 → net pay **KSh 70,441.65**; KSh 8,000 → SHIF KSh 300 and PAYE 0
- [ ] Guides search "M-Pesa" finds the payments guide; each guide shows sources + last reviewed date
- [ ] Refreshing `/guides/class-m-permit` does not give a 404

## Accounts & security
- [ ] Register employer and refugee; weak password rejected; duplicate email rejected
- [ ] Logged-out visit to `/dashboard` → login page; refugee visiting `/cases/new` is redirected
- [ ] GitHub repo has **no** `.env` file and no keys

## Employer
- [ ] New compliance check: "Asylum seeker" → **Not ready to start** with "Wait for refugee status"
- [ ] Class M "Applied" → blocker "Wait for the Class M permit decision" (mentions the 180-day ruling)
- [ ] Pre-fill with `demo-dawit` fills the answers
- [ ] Tick all "Before the first day" steps → status changes to "Can start - finish before first payroll"; tick the rest → **Compliant**
- [ ] Add a note to a step; open "Legal basis, sources & notes" and click a source link
- [ ] Update answers (e.g. Class M → valid) → checklist regenerates, previous ticks kept
- [ ] Translate to Kiswahili (needs `GROQ_API_KEY`) → translated steps + "English is authoritative" note
- [ ] Print / PDF shows a clean checklist; Delete asks for confirmation
- [ ] Dashboard filters (Not ready / Before payroll / Compliant) and search work

## Refugee candidate
- [ ] Set document statuses + Refugee ID expiry → score and next steps update
- [ ] Turn on sharing → link + QR appear; open link in a private window (no email shown)
- [ ] Turn sharing off → link shows "not shared"
- [ ] Copilot opens in the preferred language; suggested question gets an answer with guide links

## Admin
- [ ] Dashboard stats, blockers and recent questions load
- [ ] Verify a candidate's Refugee ID → "Verified by programme" on the shared profile
- [ ] Edit a guide summary → visible on `/guides`; unpublish → guide disappears from the public list

## Integration & resilience
- [ ] `/health` shows `"ai_enabled": true`; with the key removed the Copilot still returns matching guides
- [ ] Mobile (390px): menu button, wizard, checklist and shared profile readable, no sideways scroll
- [ ] With Render asleep, the yellow "server is waking up" banner appears, then the page loads
