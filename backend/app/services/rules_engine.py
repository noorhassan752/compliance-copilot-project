"""
Hiring compliance rules engine.

Takes the facts about one hire (CaseFacts) and returns an ordered checklist.
It is deterministic on purpose: the same facts always give the same answer,
every step names its legal basis and sources, and it is easy to test.
The AI copilot explains; the rules engine decides.

Step timing drives the overall status:
    before_start          -> must be done before the person starts work (blocker)
    before_first_payroll  -> can start, but must be done before the first salary
    ongoing               -> good practice / recurring obligations
    info                  -> context, no action needed to be compliant
"""
from datetime import date, timedelta

from app.services import payroll
from app.services.kb_content import (
    S_CHARTER, S_CLASS_M, S_CLASS_R, S_CGDEV, S_COURT, S_DPA, S_EMPLOYMENT_ACT, S_EY_SHIF, S_FSD,
    S_KNQA, S_KRA_BROCHURE, S_KRA_PAYE, S_KRA_PIN, S_NSSF, S_PWC_SHIF, S_REFUGEES_ACT, S_SIM_LN90,
)

STATUS_BLOCKED = "blocked"
STATUS_CONDITIONAL = "conditional"
STATUS_READY = "ready"

TIMING_ORDER = {"before_start": 0, "before_first_payroll": 1, "ongoing": 2, "info": 3}


def _step(key, title, detail, category, owner, timing, legal_basis="", sources=None, kb=None):
    return {
        "key": key, "title": title, "detail": detail, "category": category, "owner": owner,
        "timing": timing, "legal_basis": legal_basis, "sources": sources or [], "kb_slug": kb,
    }


def money(x: float) -> str:
    return f"KSh {x:,.0f}"


def build_steps(f: dict, today: date | None = None) -> list[dict]:
    """f = validated CaseFacts as a dict. Returns ordered steps."""
    today = today or date.today()
    steps: list[dict] = []
    status = f["legal_status"]

    # ---------------------------------------------------------- legal status
    if status == "asylum_seeker":
        steps.append(_step(
            "status_asylum", "Wait for refugee status before formal employment",
            "The candidate is still an asylum seeker. The right to work in s.28(5) and the Class M permit are for recognised refugees. "
            "Do not formally employ them yet. Encourage them to follow up their refugee status determination with the Department of "
            "Refugee Services (DRS) and to contact a free legal aid organisation if the decision is delayed.",
            "Work authorisation", "candidate", "before_start", "Refugees Act 2021 s.23, s.28(5)",
            [S_REFUGEES_ACT, S_CLASS_M], "asylum-seekers"))
    elif status == "unsure":
        steps.append(_step(
            "status_confirm", "Confirm the candidate's legal status",
            "Ask the candidate (respectfully) whether they are a recognised refugee holding a Refugee ID, or an asylum seeker with an asylum "
            "seeker's pass. The rest of this checklist depends on the answer. Update this case once confirmed.",
            "Work authorisation", "both", "before_start", "Refugees Act 2021 s.28(5)", [S_REFUGEES_ACT], "asylum-seekers"))

    recognised = status in ("recognised_refugee", "unsure")

    # ---------------------------------------------------------- refugee ID
    if recognised:
        if f["refugee_id"] != "valid":
            steps.append(_step(
                "refugee_id", "Get a valid Refugee ID" if f["refugee_id"] == "none" else "Renew the expired Refugee ID",
                "A valid Refugee ID is needed for the Class M permit, a KRA PIN, SHA registration and SIM/mobile money registration. "
                "The candidate applies through the Department of Refugee Services (DRS). KRA notes Refugee IDs are now valid for 5 years.",
                "Documents", "candidate", "before_start", "Refugees Act 2021", [S_KRA_PIN, S_REFUGEES_ACT], "kra-pin-refugees"))
        else:
            steps.append(_step(
                "refugee_id_ok", "Refugee ID checked",
                "Look at the original card, confirm the name and expiry date, and keep a note that you checked it. Do not keep unnecessary copies.",
                "Documents", "employer", "ongoing", "", [S_DPA], "data-protection"))

    # ---------------------------------------------------------- Class M permit
    if recognised:
        cm = f["class_m"]
        common = ("Requirements: application form, valid refugee certificate/ID, recognition letters from UNHCR and DRS, and a cover letter. "
                  "It is free (gratis). Apply on eCitizen > Directorate of Immigration Services > eFNS > Permit Class M (KEP/M).")
        if cm in ("none", "expired"):
            steps.append(_step(
                "class_m_apply", "Apply for a Class M work permit" if cm == "none" else "Renew the Class M work permit",
                f"{common} Give the candidate a signed offer letter/cover letter to support the application. Make the job offer conditional on "
                "the permit; do not start work before it is issued.",
                "Work authorisation", "both", "before_start", "Kenya Citizenship and Immigration Act 2011 (Class M); Refugees Act 2021 s.28(5)",
                [S_CLASS_M, S_CHARTER], "class-m-permit"))
        elif cm == "applied":
            steps.append(_step(
                "class_m_pending", "Wait for the Class M permit decision",
                "The application is pending. Do not start formal work until the permit is issued. Following the 2026 High Court ruling, "
                "applications lodged before the judgment must be decided within 180 days of service and any refusal must include written "
                "reasons. If the application is old, the candidate can request a decision; legal aid organisations can help.",
                "Work authorisation", "candidate", "before_start", "High Court ruling (reported Nov 2026); Constitution Art. 47",
                [S_COURT, S_CLASS_M], "court-ruling-2026"))
        else:  # valid
            expiry = f.get("class_m_expiry")
            if expiry and expiry < today:
                steps.append(_step(
                    "class_m_apply", "Renew the Class M work permit (expired)",
                    f"The permit expired on {expiry.isoformat()}. {common}", "Work authorisation", "both", "before_start",
                    "Kenya Citizenship and Immigration Act 2011", [S_CLASS_M], "class-m-permit"))
            elif expiry and expiry <= today + timedelta(days=90):
                steps.append(_step(
                    "class_m_renew_soon", "Start Class M renewal now (expires within 90 days)",
                    f"The permit expires on {expiry.isoformat()}. Start renewal early so employment is not interrupted. {common}",
                    "Work authorisation", "both", "ongoing", "Kenya Citizenship and Immigration Act 2011", [S_CLASS_M], "class-m-permit"))
            else:
                steps.append(_step(
                    "class_m_ok", "Class M permit valid - record the expiry date",
                    "Record the expiry date in your HR system and set a reminder 3 months before it. Permits are reported to last about two years.",
                    "Work authorisation", "employer", "ongoing", "Kenya Citizenship and Immigration Act 2011", [S_CLASS_M], "class-m-permit"))

        if f.get("eac_national"):
            steps.append(_step(
                "eac_info", "EAC national: know the Class R option, but do not push it",
                "Refugees from East African Community partner states can follow the Class M route like any refugee. The free Class R permit "
                "is also available to EAC citizens, but under s.28(8) a refugee would have to voluntarily give up refugee status. This is the "
                "candidate's own decision and needs independent legal advice. Employers must not pressure them.",
                "Work authorisation", "candidate", "info", "Refugees Act 2021 s.28(8)", [S_CLASS_R, S_CGDEV], "eac-class-r"))

    # ---------------------------------------------------------- location
    if f.get("job_outside_registered_area"):
        steps.append(_step(
            "movement", "Check movement/registration for the job location",
            "The job is outside the area where the candidate is registered. Refugees generally remain restricted to designated areas, so "
            "ask the Department of Refugee Services about a movement pass or transfer of registration before the start date, or consider remote work.",
            "Location & movement", "candidate", "before_start", "Refugees Act 2021 (designated areas)", [S_CGDEV], "movement-location"))

    # ---------------------------------------------------------- qualifications
    if f.get("regulated_profession"):
        steps.append(_step(
            "qualifications", "Get qualifications recognised and the professional licence",
            "s.28(5) refers to qualifications recognised by competent authorities. Submit foreign qualifications for recognition (KNQA's KNREV "
            "portal, CUE for university degrees, KNEC for certificates) and register with the relevant professional body (e.g. Nursing Council, "
            "Engineers Board, ICPAK, TSC). Until then, only assign duties the person is allowed to perform.",
            "Qualifications", "candidate", "before_start", "Refugees Act 2021 s.28(5)", [S_KNQA, S_REFUGEES_ACT], "qualification-recognition"))

    # ---------------------------------------------------------- tax & social security
    is_employee = f["engagement"] != "consultant"
    gross = float(f.get("monthly_gross") or 0)
    slip = payroll.calculate(gross) if gross else None

    if not f.get("kra_pin"):
        steps.append(_step(
            "kra_pin", "Get a KRA PIN for the candidate",
            "Apply on iTax with the original and a copy of a valid Refugee ID, an introduction letter from DRS and an employer letter. "
            "The PIN is needed to file PAYE returns for the employee.",
            "Tax", "both", "before_first_payroll", "Income Tax Act; KRA PIN requirements for refugees", [S_KRA_PIN], "kra-pin-refugees"))

    if is_employee:
        if not f.get("nssf"):
            steps.append(_step(
                "nssf_register", "Register the employee with NSSF",
                "Register the employee on the NSSF employer portal before the first payroll.", "Social security", "employer",
                "before_first_payroll", "NSSF Act 2013", [S_NSSF], "nssf"))
        if not f.get("sha"):
            steps.append(_step(
                "sha_register", "Register the employee with the Social Health Authority (SHA)",
                "Register the employee with SHA so SHIF deductions are credited and they can access cover.",
                "Health insurance", "employer", "before_first_payroll", "Social Health Insurance Act 2023", [S_PWC_SHIF, S_EY_SHIF], "shif-sha"))

        amounts = ""
        if slip:
            amounts = (f" For a gross salary of {money(gross)}: NSSF {money(slip.nssf_employee)} (+ employer {money(slip.nssf_employer)}), "
                       f"SHIF {money(slip.shif)}, Housing Levy {money(slip.housing_levy)} (+ employer {money(slip.housing_levy_employer)}), "
                       f"PAYE {money(slip.paye)}. Estimated net pay {money(slip.net_pay)}; total employer cost {money(slip.employer_total_cost)}.")
        steps.append(_step(
            "payroll_monthly", "Deduct and remit statutory payments every month by the 9th",
            "Each month deduct PAYE, NSSF (6% + 6% employer), SHIF (2.75%, min KSh 300) and the Housing Levy (1.5% + 1.5% employer), "
            "and remit them by the 9th of the following month. Issue a payslip." + amounts,
            "Tax", "employer", "ongoing", "Income Tax Act; NSSF Act 2013; SHI Act 2023; Affordable Housing Act 2024",
            [S_KRA_PAYE, S_NSSF, S_PWC_SHIF, S_KRA_BROCHURE], "paye"))

    # ---------------------------------------------------------- contract
    if f["engagement"] in ("permanent", "fixed_term"):
        steps.append(_step(
            "written_contract", "Sign a written employment contract",
            "Contracts of three months or more must be in writing (s.9). Include job title, pay, hours, leave and the permit expiry date "
            "as a condition. Explain it in a language the employee understands and give them a signed copy.",
            "Employment law", "employer", "before_start", "Employment Act 2007 s.9-10", [S_EMPLOYMENT_ACT], "contracts-equality"))
    elif f["engagement"] == "short_term":
        steps.append(_step(
            "short_term_terms", "Put short-term terms in writing anyway",
            "Short engagements under three months need not be in writing, but a short letter stating pay, duties and dates protects both "
            "sides. Engagements that run longer must move to a written contract.",
            "Employment law", "employer", "ongoing", "Employment Act 2007 s.9", [S_EMPLOYMENT_ACT], "contracts-equality"))
    else:  # consultant
        steps.append(_step(
            "consultant_check", "Confirm this is genuinely a consultancy",
            "A genuine independent contractor sets their own hours, invoices for deliverables and needs a KRA PIN. Payments may attract "
            "withholding tax - confirm with KRA. If you control their hours and duties like an employee, treat them as an employee.",
            "Employment law", "employer", "before_start", "Employment Act 2007; Income Tax Act", [S_EMPLOYMENT_ACT, S_KRA_PAYE], "contracts-equality"))

    steps.append(_step(
        "equal_treatment", "Apply the same pay and conditions as other staff",
        "Refugee employees are entitled to the same pay, leave and protections as other employees in the same role. Discrimination in "
        "employment is prohibited.", "Employment law", "employer", "ongoing", "Employment Act 2007 s.5; Constitution Art. 27",
        [S_EMPLOYMENT_ACT], "contracts-equality"))

    # ---------------------------------------------------------- payments
    pm = f["payment_method"]
    if pm == "mobile_money":
        if not f.get("candidate_has_mobile_money"):
            steps.append(_step(
                "mobile_money", "Candidate registers a SIM and mobile money in their own name",
                "Refugees can register SIM cards with their Refugee ID (Legal Notice 90 of 2025), which enables mobile money. Never pay salary "
                "to a number registered in someone else's name.", "Payments", "candidate", "before_first_payroll",
                "KIC (Registration of Telecommunications Service Subscribers) Regulations 2025", [S_SIM_LN90], "payments-banking"))
    elif pm == "bank":
        if not f.get("candidate_has_bank"):
            steps.append(_step(
                "bank_account", "Candidate opens a bank account in their own name",
                "Requirements vary by bank; many ask for a Refugee ID and KRA PIN. Confirm with the bank. Until then, pay to mobile money in the "
                "candidate's own name.", "Payments", "candidate", "before_first_payroll", "", [S_FSD], "payments-banking"))
    else:  # cash
        steps.append(_step(
            "avoid_cash", "Avoid paying salary in cash",
            "Cash salaries leave no record for the employee or for audits. Use mobile money or a bank account in the employee's own name and "
            "issue a payslip.", "Payments", "employer", "ongoing", "", [S_SIM_LN90], "payments-banking"))

    # ---------------------------------------------------------- data protection
    steps.append(_step(
        "data_protection", "Protect the candidate's personal data",
        "Collect only the documents you need, explain why, store them securely with limited access, and never share refugee status "
        "without consent.", "Data protection", "employer", "ongoing", "Data Protection Act 2019", [S_DPA], "data-protection"))

    steps.sort(key=lambda s: TIMING_ORDER[s["timing"]])
    return steps


def overall_status(steps: list[dict]) -> str:
    """Status from the steps that are NOT yet done."""
    open_timings = {s["timing"] for s in steps if not s.get("done")}
    if "before_start" in open_timings:
        return STATUS_BLOCKED
    if "before_first_payroll" in open_timings:
        return STATUS_CONDITIONAL
    return STATUS_READY


STATUS_LABEL = {
    STATUS_BLOCKED: "Not ready to start",
    STATUS_CONDITIONAL: "Can start - finish before first payroll",
    STATUS_READY: "Compliant",
}
