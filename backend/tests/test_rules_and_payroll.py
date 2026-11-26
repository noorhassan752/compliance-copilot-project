"""Unit tests for the parts that must be exactly right: payroll maths and compliance rules."""
from datetime import date, timedelta

import pytest

from app.services import payroll
from app.services.retrieval import KBIndex
from app.services.kb_content import ARTICLES
from app.services.rules_engine import build_steps, overall_status

TODAY = date(2026, 11, 26)

BASE = {
    "legal_status": "recognised_refugee", "eac_national": False, "refugee_id": "valid", "class_m": "valid",
    "class_m_expiry": TODAY + timedelta(days=400), "kra_pin": True, "nssf": True, "sha": True,
    "engagement": "permanent", "job_outside_registered_area": False, "regulated_profession": False,
    "monthly_gross": 50000, "payment_method": "mobile_money", "candidate_has_mobile_money": True, "candidate_has_bank": False,
}


def keys(facts):
    return [s["key"] for s in build_steps({**BASE, **facts}, today=TODAY)]


# ------------------------------------------------------------------ payroll
def test_payroll_100k_matches_hand_calculation():
    p = payroll.calculate(100_000)
    assert p.nssf_tier1 == pytest.approx(540)          # 6% of 9,000
    assert p.nssf_tier2 == pytest.approx(5_460)        # 6% of (100,000 - 9,000)
    assert p.shif == pytest.approx(2_750)
    assert p.housing_levy == pytest.approx(1_500)
    assert p.taxable_pay == pytest.approx(89_750)
    # 24,000*10% + 8,333*25% + (89,750-32,333)*30% - 2,400
    assert p.paye == pytest.approx(2_400 + 2_083.25 + 17_225.10 - 2_400, abs=0.01)
    assert p.net_pay == pytest.approx(100_000 - 6_000 - 2_750 - 1_500 - p.paye, abs=0.01)
    assert p.employer_total_cost == pytest.approx(100_000 + 6_000 + 1_500)


def test_nssf_capped_at_upper_earnings_limit():
    assert payroll.calculate(500_000).nssf_employee == pytest.approx(6_480)  # 6% of 108,000


def test_low_wage_minimum_shif_and_no_paye():
    p = payroll.calculate(8_000)
    assert p.shif == 300            # 2.75% = 220 -> minimum 300 applies
    assert p.paye == 0              # tax below personal relief
    assert p.nssf_tier2 == 0


def test_top_band_35_percent():
    low, high = payroll.calculate(1_000_000), payroll.calculate(1_001_000)
    # Extra 1,000 gross: NSSF capped, SHIF+levy 4.25% -> taxable +957.5, taxed at 35%
    assert high.paye - low.paye == pytest.approx(957.5 * 0.35, abs=0.01)


def test_zero_and_negative():
    assert payroll.calculate(0).net_pay == 0
    with pytest.raises(ValueError):
        payroll.calculate(-1)


# ------------------------------------------------------------------ rules engine
def test_fully_documented_hire_has_no_blockers_after_contract():
    steps = build_steps(BASE, today=TODAY)
    blockers = [s["key"] for s in steps if s["timing"] == "before_start"]
    assert blockers == ["written_contract"]
    for s in steps:
        if s["key"] == "written_contract":
            s["done"] = True
    assert overall_status(steps) == "ready"


def test_asylum_seeker_is_blocked_and_gets_no_permit_steps():
    k = keys({"legal_status": "asylum_seeker"})
    assert "status_asylum" in k
    assert not any(x.startswith("class_m") for x in k)
    assert overall_status(build_steps({**BASE, "legal_status": "asylum_seeker"}, today=TODAY)) == "blocked"


def test_class_m_states():
    assert "class_m_apply" in keys({"class_m": "none"})
    assert "class_m_pending" in keys({"class_m": "applied"})
    assert "class_m_renew_soon" in keys({"class_m_expiry": TODAY + timedelta(days=30)})
    assert "class_m_apply" in keys({"class_m_expiry": TODAY - timedelta(days=1)})  # expired date
    assert "class_m_ok" in keys({})


def test_missing_documents_and_payroll_registrations():
    k = keys({"refugee_id": "expired", "kra_pin": False, "nssf": False, "sha": False})
    assert {"refugee_id", "kra_pin", "nssf_register", "sha_register"} <= set(k)
    steps = build_steps({**BASE, "kra_pin": False}, today=TODAY)
    for s in steps:
        if s["timing"] == "before_start":
            s["done"] = True
    assert overall_status(steps) == "conditional"  # KRA PIN is before_first_payroll


def test_eac_location_regulated_and_engagement_rules():
    assert "eac_info" in keys({"eac_national": True})
    assert "movement" in keys({"job_outside_registered_area": True})
    assert "qualifications" in keys({"regulated_profession": True})
    k = keys({"engagement": "consultant"})
    assert "consultant_check" in k and "payroll_monthly" not in k and "nssf_register" not in k
    assert "short_term_terms" in keys({"engagement": "short_term"})


def test_payment_rules():
    assert "mobile_money" in keys({"candidate_has_mobile_money": False})
    assert "bank_account" in keys({"payment_method": "bank", "candidate_has_bank": False})
    assert "avoid_cash" in keys({"payment_method": "cash"})


def test_every_step_has_sources_and_valid_timing():
    for facts in ({}, {"legal_status": "unsure", "class_m": "none", "kra_pin": False, "eac_national": True,
                       "job_outside_registered_area": True, "regulated_profession": True, "payment_method": "cash"}):
        for s in build_steps({**BASE, **facts}, today=TODAY):
            assert s["sources"], s["key"]
            assert s["timing"] in {"before_start", "before_first_payroll", "ongoing", "info"}
            assert all(src["url"].startswith("https://") for src in s["sources"])


def test_payroll_amounts_in_checklist():
    step = next(s for s in build_steps(BASE, today=TODAY) if s["key"] == "payroll_monthly")
    assert "KSh 50,000" in step["detail"] and "net pay" in step["detail"]


# ------------------------------------------------------------------ retrieval
@pytest.mark.parametrize("question,expected", [
    ("How do I apply for a Class M permit?", "class-m-permit"),
    ("Can we pay salary by M-Pesa?", "payments-banking"),
    ("What are the NSSF limits in 2026?", "nssf"),
    ("Can an asylum seeker work?", "asylum-seekers"),
    ("Candidate is a nurse with a foreign degree", "qualification-recognition"),
    ("How does a refugee get a KRA PIN?", "kra-pin-refugees"),
    ("What did the High Court rule about work permits?", "court-ruling-2026"),
])
def test_retrieval_finds_right_article(question, expected):
    hits = KBIndex(ARTICLES).search(question)
    assert hits and hits[0][0]["slug"] == expected


def test_retrieval_ignores_unrelated_questions():
    assert KBIndex(ARTICLES).search("what's the weather like in Mombasa tomorrow") == []
