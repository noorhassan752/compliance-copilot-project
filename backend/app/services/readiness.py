"""Candidate work-readiness score and personalised next steps."""
from datetime import date

DOC_LABELS = {
    "refugee_id": "Refugee ID card",
    "class_m": "Class M work permit",
    "kra_pin": "KRA PIN",
    "nssf": "NSSF registration",
    "sha": "SHA (health insurance) registration",
    "sim_mobile_money": "SIM & mobile money in own name",
    "bank_account": "Bank account",
    "qualifications": "Qualifications recognised / licence",
}

# Weights add up to 100. Bank account and qualifications are useful but not always required.
WEIGHTS = {"refugee_id": 25, "class_m": 30, "kra_pin": 15, "sha": 10, "nssf": 10, "sim_mobile_money": 10}

ADVICE = {
    "refugee_id": ("Get or renew your Refugee ID at the Department of Refugee Services (DRS). You need it for everything else.", "kra-pin-refugees"),
    "class_m": ("Apply for a free Class M work permit on eCitizen (eFNS). You need a valid Refugee ID, recognition letters from UNHCR and DRS, and a cover letter (an employer's offer letter helps).", "class-m-permit"),
    "kra_pin": ("Apply for a KRA PIN on iTax with your Refugee ID, a DRS introduction letter and (if employed) an employer letter.", "kra-pin-refugees"),
    "sha": ("Register with the Social Health Authority (SHA) using your Refugee ID. Your employer will deduct 2.75% for SHIF.", "shif-sha"),
    "nssf": ("Your employer registers you with NSSF. If you are not yet employed, you can register yourself and bring the number to your employer.", "nssf"),
    "sim_mobile_money": ("Register a SIM card in your own name with your Refugee ID (allowed since 2025). Stop using SIMs registered with someone else's ID.", "payments-banking"),
    "bank_account": ("Ask banks near you about their requirements; many ask for a Refugee ID and KRA PIN.", "payments-banking"),
    "qualifications": ("If your profession is regulated (nursing, medicine, engineering, accounting, teaching), get your qualifications recognised and register with the professional body.", "qualification-recognition"),
}


def effective_status(doc: dict, today: date | None = None) -> str:
    today = today or date.today()
    status = doc.get("status", "none")
    expiry = doc.get("expiry")
    if isinstance(expiry, str):
        expiry = date.fromisoformat(expiry)
    if status == "have" and expiry and expiry < today:
        return "expired"
    return status


def score(documents: dict, legal_status: str) -> int:
    total = 0.0
    for key, weight in WEIGHTS.items():
        st = effective_status(documents.get(key, {}))
        total += weight * {"have": 1.0, "applied": 0.5, "not_needed": 1.0}.get(st, 0.0)
    if legal_status == "asylum_seeker":
        total = min(total, 20)  # cannot be work-ready until status is recognised
    return round(total)


def next_steps(documents: dict, legal_status: str) -> list[dict]:
    steps = []
    if legal_status == "asylum_seeker":
        steps.append({
            "key": "status", "label": "Refugee status",
            "advice": "Formal employment needs recognised refugee status. Follow up your status determination with DRS; free legal aid organisations can help if it is delayed.",
            "kb_slug": "asylum-seekers",
        })
    for key in ["refugee_id", "class_m", "kra_pin", "sha", "nssf", "sim_mobile_money", "bank_account", "qualifications"]:
        st = effective_status(documents.get(key, {}))
        if st in ("have", "not_needed"):
            continue
        advice, slug = ADVICE[key]
        if st == "applied":
            advice = "Applied - keep your receipt and follow up. " + advice
        elif st == "expired":
            advice = "Expired - renew it. " + advice
        steps.append({"key": key, "label": DOC_LABELS[key], "advice": advice, "kb_slug": slug})
    return steps


def to_case_facts(readiness) -> dict:
    """Pre-fill an employer's case from a candidate's shared readiness profile."""
    docs = readiness.documents or {}

    def st(k):
        return effective_status(docs.get(k, {}))

    rid = st("refugee_id")
    cm = st("class_m")
    expiry = (docs.get("class_m") or {}).get("expiry")
    return {
        "legal_status": readiness.legal_status,
        "eac_national": readiness.eac_national,
        "refugee_id": {"have": "valid", "expired": "expired"}.get(rid, "none"),
        "class_m": {"have": "valid", "applied": "applied", "expired": "expired"}.get(cm, "none"),
        "class_m_expiry": expiry if cm == "have" else None,
        "kra_pin": st("kra_pin") == "have",
        "nssf": st("nssf") == "have",
        "sha": st("sha") == "have",
        "candidate_has_mobile_money": st("sim_mobile_money") == "have",
        "candidate_has_bank": st("bank_account") == "have",
        # Only treat the profession as regulated if the candidate is actively tracking a licence/recognition.
        "regulated_profession": st("qualifications") in ("have", "applied", "expired"),
    }
