"""Employer hiring cases: wizard -> rules engine -> trackable checklist."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import ROLE_ADMIN, ROLE_EMPLOYER, CaseStep, HiringCase, Readiness, User
from app.schemas import CaseCreate, CaseFacts, CaseOut, CaseSummary, StepOut, StepUpdate, TranslateRequest
from app.security import require_roles
from app.services import ai_service, payroll, rules_engine
from app.services.readiness import to_case_facts

router = APIRouter(prefix="/api/cases", tags=["Hiring cases"])
employer_only = require_roles(ROLE_EMPLOYER, ROLE_ADMIN)


def _owned(case_id: int, user: User, db: Session) -> HiringCase:
    case = db.get(HiringCase, case_id)
    if not case or (case.employer_id != user.id and user.role != ROLE_ADMIN):
        raise HTTPException(status_code=404, detail="Case not found.")
    return case


def _apply_steps(case: HiringCase, facts: dict, db: Session) -> None:
    """(Re)generate steps from facts, keeping 'done' ticks and notes for steps that still apply."""
    previous = {s.key: s for s in case.steps}
    generated = rules_engine.build_steps(facts)
    keep_keys = {g["key"] for g in generated}
    for key, step in previous.items():
        if key not in keep_keys:
            case.steps.remove(step)
    for pos, g in enumerate(generated):
        step = previous.get(g["key"])
        if step is None:
            step = CaseStep(key=g["key"])
            case.steps.append(step)
        step.position = pos
        for field in ("title", "detail", "category", "owner", "timing", "legal_basis", "sources", "kb_slug"):
            setattr(step, field, g[field])
    db.flush()
    case.status = rules_engine.overall_status([{"timing": s.timing, "done": s.done} for s in case.steps])


def _out(case: HiringCase) -> CaseOut:
    gross = float(case.facts.get("monthly_gross") or 0)
    pay = None
    if gross and case.facts.get("engagement") != "consultant":
        pay = {**payroll.calculate(gross).as_dict(), "as_of": payroll.RATES["as_of"]}
    return CaseOut(
        id=case.id, candidate_name=case.candidate_name, role_title=case.role_title, linked_slug=case.linked_slug,
        facts=case.facts, status=case.status, status_label=rules_engine.STATUS_LABEL[case.status],
        created_at=case.created_at, updated_at=case.updated_at,
        steps=[StepOut.model_validate(s) for s in sorted(case.steps, key=lambda s: s.position)], payroll=pay,
    )


@router.get("", response_model=list[CaseSummary])
def list_cases(user: User = Depends(employer_only), db: Session = Depends(get_db)):
    cases = db.scalars(
        select(HiringCase).where(HiringCase.employer_id == user.id)
        .options(selectinload(HiringCase.steps)).order_by(HiringCase.updated_at.desc())
    )
    out = []
    for c in cases:
        s = CaseSummary.model_validate(c)
        s.steps_total = len(c.steps)
        s.steps_done = sum(st.done for st in c.steps)
        s.blockers = sum(1 for st in c.steps if st.timing == "before_start" and not st.done)
        out.append(s)
    return out


@router.get("/prefill/{slug}", response_model=dict)
def prefill_from_candidate(slug: str, _: User = Depends(employer_only), db: Session = Depends(get_db)):
    """Pre-fill wizard answers from a candidate's shared readiness profile."""
    r = db.scalar(select(Readiness).where(Readiness.share_slug == slug.strip()))
    if not r or not r.is_shared:
        raise HTTPException(status_code=404, detail="No shared readiness profile with that code.")
    return {"candidate_name": r.user.full_name, "profession": r.profession, "facts": to_case_facts(r)}


@router.post("", response_model=CaseOut, status_code=201)
def create_case(body: CaseCreate, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    facts = body.facts.model_dump()
    case = HiringCase(
        employer_id=user.id, candidate_name=body.candidate_name.strip(), role_title=body.role_title.strip(),
        linked_slug=(body.linked_slug or None), facts=body.facts.model_dump(mode="json"),
    )
    db.add(case)
    _apply_steps(case, facts, db)
    db.commit()
    db.refresh(case)
    return _out(case)


@router.get("/{case_id}", response_model=CaseOut)
def get_case(case_id: int, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    return _out(_owned(case_id, user, db))


@router.put("/{case_id}/facts", response_model=CaseOut)
def update_facts(case_id: int, facts: CaseFacts, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    case = _owned(case_id, user, db)
    case.facts = facts.model_dump(mode="json")
    _apply_steps(case, facts.model_dump(), db)
    case.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(case)
    return _out(case)


@router.patch("/{case_id}/steps/{step_id}", response_model=CaseOut)
def update_step(case_id: int, step_id: int, body: StepUpdate, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    case = _owned(case_id, user, db)
    step = next((s for s in case.steps if s.id == step_id), None)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found.")
    if body.done is not None:
        step.done = body.done
        step.done_at = datetime.now(timezone.utc) if body.done else None
    if body.note is not None:
        step.note = body.note.strip()
    case.status = rules_engine.overall_status([{"timing": s.timing, "done": s.done} for s in case.steps])
    case.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(case)
    return _out(case)


@router.delete("/{case_id}", status_code=204)
def delete_case(case_id: int, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    db.delete(_owned(case_id, user, db))
    db.commit()
    return Response(status_code=204)


@router.post("/{case_id}/translate", response_model=list[dict])
def translate_case(case_id: int, body: TranslateRequest, user: User = Depends(employer_only), db: Session = Depends(get_db)):
    """AI translation of the checklist so it can be shared with the candidate in their language."""
    case = _owned(case_id, user, db)
    if body.language == "en":
        raise HTTPException(status_code=400, detail="The checklist is already in English.")
    steps = [{"key": s.key, "title": s.title, "detail": s.detail} for s in sorted(case.steps, key=lambda s: s.position)]
    translated = ai_service.translate_steps(steps, body.language)
    if translated is None:
        raise HTTPException(status_code=503, detail="Translation needs the AI service, which is unavailable right now. Please try again later.")
    return translated
