"""
Startup data.

* Knowledge-base articles are ALWAYS loaded into an empty table (they are core content).
* Demo people, organisations and cases are FICTIONAL and only added when SEED_DEMO_DATA=true
  and the database has no non-admin users yet.
"""
import logging
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import ROLE_ADMIN, ROLE_EMPLOYER, ROLE_REFUGEE, CaseStep, HiringCase, KBArticle, Readiness, User
from app.security import hash_password
from app.services import rules_engine
from app.services.kb_content import ARTICLES, REVIEWED

logger = logging.getLogger(__name__)


def seed_articles(db: Session) -> None:
    if db.scalar(select(func.count(KBArticle.id))):
        return
    for a in ARTICLES:
        db.add(KBArticle(**a, last_reviewed=REVIEWED))
    db.commit()
    logger.info("Knowledge base loaded (%d articles).", len(ARTICLES))


def seed_admin(db: Session) -> None:
    email, password = settings.admin_email, settings.admin_password
    if not (email and password):
        if settings.is_production:
            logger.warning("ADMIN_EMAIL/ADMIN_PASSWORD not set - no admin account created.")
            return
        email, password = "admin@copilot.demo", "Admin@2026"  # development only
    if db.scalar(select(User.id).where(func.lower(User.email) == email.lower())):
        return
    db.add(User(email=email.lower(), password_hash=hash_password(password), full_name="Programme Admin",
                role=ROLE_ADMIN, organization="Compliance Copilot Programme"))
    db.commit()


def _doc(status, expiry=None, verified=False):
    return {"status": status, "expiry": expiry.isoformat() if expiry else None, "verified": verified}


def seed_demo(db: Session) -> None:
    if db.scalar(select(func.count(User.id)).where(User.role != ROLE_ADMIN)):
        return
    pw = hash_password(settings.demo_password)
    today = date.today()

    employer = User(email="employer@copilot.demo", password_hash=pw, full_name="Grace Wanjiru",
                    role=ROLE_EMPLOYER, organization="SunBridge Energy Co-op (demo)")
    db.add(employer)

    candidates = [
        ("amina@copilot.demo", "Amina Hassan Abdi", "so", "Registered Nurse", "Dadaab, Garissa County", False, True, {
            "refugee_id": _doc("have", today + timedelta(days=900), True),
            "class_m": _doc("have", today + timedelta(days=60)),
            "kra_pin": _doc("have", verified=True), "sha": _doc("have"), "nssf": _doc("none"),
            "sim_mobile_money": _doc("have"), "bank_account": _doc("none"), "qualifications": _doc("applied"),
        }),
        ("dawit@copilot.demo", "Dawit Tesfaye", "en", "Electrical Technician", "Kalobeyei, Turkana County", False, True, {
            "refugee_id": _doc("have", today + timedelta(days=1200)), "class_m": _doc("applied"),
            "kra_pin": _doc("none"), "sha": _doc("have"), "nssf": _doc("none"), "sim_mobile_money": _doc("have"),
            "bank_account": _doc("none"), "qualifications": _doc("not_needed"),
        }),
        ("eric@copilot.demo", "Eric Niyonzima", "fr", "Data Analyst", "Nairobi", True, True, {
            "refugee_id": _doc("have", today + timedelta(days=1500), True), "class_m": _doc("have", today + timedelta(days=500), True),
            "kra_pin": _doc("have"), "sha": _doc("have"), "nssf": _doc("have"), "sim_mobile_money": _doc("have"),
            "bank_account": _doc("have"), "qualifications": _doc("not_needed"),
        }),
    ]
    readiness_by_name = {}
    for email, name, lang, profession, location, eac, shared, docs in candidates:
        u = User(email=email, password_hash=pw, full_name=name, role=ROLE_REFUGEE, preferred_language=lang)
        db.add(u)
        db.flush()
        r = Readiness(user_id=u.id, share_slug=f"demo-{name.split()[0].lower()}", is_shared=shared,
                      legal_status="recognised_refugee", eac_national=eac, registered_location=location,
                      profession=profession, documents=docs)
        db.add(r)
        readiness_by_name[name] = r
    db.flush()

    demo_cases = [
        ("Dawit Tesfaye", "Solar PV Installation Technician", "demo-dawit", {
            "legal_status": "recognised_refugee", "eac_national": False, "refugee_id": "valid", "class_m": "applied",
            "class_m_expiry": None, "kra_pin": False, "nssf": False, "sha": True, "engagement": "fixed_term",
            "job_outside_registered_area": False, "regulated_profession": False, "monthly_gross": 45000,
            "payment_method": "mobile_money", "candidate_has_mobile_money": True, "candidate_has_bank": False}, []),
        ("Amina Hassan Abdi", "Community Health Nurse", "demo-amina", {
            "legal_status": "recognised_refugee", "eac_national": False, "refugee_id": "valid", "class_m": "valid",
            "class_m_expiry": today + timedelta(days=60), "kra_pin": True, "nssf": False, "sha": True, "engagement": "permanent",
            "job_outside_registered_area": False, "regulated_profession": True, "monthly_gross": 68000,
            "payment_method": "mobile_money", "candidate_has_mobile_money": True, "candidate_has_bank": False},
         ["written_contract", "qualifications"]),
        ("Eric Niyonzima", "M&E Data Analyst", "demo-eric", {
            "legal_status": "recognised_refugee", "eac_national": True, "refugee_id": "valid", "class_m": "valid",
            "class_m_expiry": today + timedelta(days=500), "kra_pin": True, "nssf": True, "sha": True, "engagement": "permanent",
            "job_outside_registered_area": False, "regulated_profession": False, "monthly_gross": 120000,
            "payment_method": "bank", "candidate_has_mobile_money": True, "candidate_has_bank": True},
         ["written_contract"]),
    ]
    db.flush()
    for name, role, slug, facts, done_keys in demo_cases:
        case = HiringCase(employer_id=employer.id, candidate_name=name, role_title=role, linked_slug=slug,
                          facts={**facts, "class_m_expiry": facts["class_m_expiry"].isoformat() if facts["class_m_expiry"] else None})
        for pos, s in enumerate(rules_engine.build_steps(facts)):
            case.steps.append(CaseStep(position=pos, done=s["key"] in done_keys, **s))
        case.status = rules_engine.overall_status([{"timing": s.timing, "done": s.done} for s in case.steps])
        db.add(case)
    db.commit()
    logger.info("Demo data seeded (1 employer, %d candidates, %d cases).", len(candidates), len(demo_cases))


def run_seed(db: Session) -> None:
    seed_articles(db)
    seed_admin(db)
    if settings.seed_demo_data:
        seed_demo(db)
