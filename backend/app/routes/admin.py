"""Programme admin: impact stats, document verification, question insights."""
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.database import get_db
from app.models import ROLE_ADMIN, ROLE_EMPLOYER, ROLE_REFUGEE, CaseStep, CopilotLog, HiringCase, KBArticle, Readiness, User
from app.routes.readiness import _docs
from app.schemas import AdminCandidate, AdminStats, VerifyRequest
from app.security import require_roles
from app.services import readiness as rsvc

router = APIRouter(prefix="/api/admin", tags=["Admin"])
admin_only = require_roles(ROLE_ADMIN)


@router.get("/stats", response_model=AdminStats)
def stats(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    count = lambda stmt: db.scalar(stmt) or 0  # noqa: E731
    by_status = dict(db.execute(select(HiringCase.status, func.count(HiringCase.id)).group_by(HiringCase.status)).all())
    open_blockers = db.execute(
        select(CaseStep.title, func.count(CaseStep.id))
        .where(CaseStep.timing.in_(["before_start", "before_first_payroll"]), CaseStep.done.is_(False))
        .group_by(CaseStep.title).order_by(func.count(CaseStep.id).desc()).limit(5)
    ).all()
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    return AdminStats(
        employers=count(select(func.count(User.id)).where(User.role == ROLE_EMPLOYER)),
        candidates=count(select(func.count(User.id)).where(User.role == ROLE_REFUGEE)),
        cases_total=count(select(func.count(HiringCase.id))),
        cases_by_status={k: by_status.get(k, 0) for k in ("blocked", "conditional", "ready")},
        top_blockers=[{"title": t, "count": c} for t, c in open_blockers],
        readiness_shared=count(select(func.count(Readiness.id)).where(Readiness.is_shared.is_(True))),
        articles=count(select(func.count(KBArticle.id))),
        questions_total=count(select(func.count(CopilotLog.id))),
        questions_7d=count(select(func.count(CopilotLog.id)).where(CopilotLog.created_at >= week_ago)),
        ai_enabled=settings.ai_enabled,
    )


@router.get("/candidates", response_model=list[AdminCandidate])
def candidates(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    users = db.scalars(select(User).where(User.role == ROLE_REFUGEE).options(selectinload(User.readiness)).order_by(User.full_name))
    out = []
    for u in users:
        r = u.readiness
        if r is None:
            continue
        out.append(AdminCandidate(
            user_id=u.id, full_name=u.full_name, email=u.email, profession=r.profession, legal_status=r.legal_status,
            score=rsvc.score(r.documents or {}, r.legal_status), documents=_docs(r), is_shared=r.is_shared, updated_at=r.updated_at,
        ))
    return out


@router.post("/candidates/{user_id}/verify", response_model=AdminCandidate)
def verify_document(user_id: int, body: VerifyRequest, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    """Mark a document as checked by programme staff (they saw the original)."""
    user = db.get(User, user_id)
    if not user or user.role != ROLE_REFUGEE or not user.readiness:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    r = user.readiness
    docs = dict(r.documents or {})
    doc = dict(docs.get(body.doc_key) or {})
    if body.verified and doc.get("status") not in ("have",):
        raise HTTPException(status_code=409, detail="Only documents the candidate holds ('have') can be verified.")
    doc["verified"] = body.verified
    docs[body.doc_key] = doc
    r.documents = docs  # reassign so SQLAlchemy detects the JSON change
    db.commit()
    db.refresh(r)
    return AdminCandidate(
        user_id=user.id, full_name=user.full_name, email=user.email, profession=r.profession, legal_status=r.legal_status,
        score=rsvc.score(r.documents or {}, r.legal_status), documents=_docs(r), is_shared=r.is_shared, updated_at=r.updated_at,
    )


@router.get("/questions", response_model=dict)
def recent_questions(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    """Recent copilot questions + most-used articles: shows where users are confused (no user identities)."""
    logs = list(db.scalars(select(CopilotLog).order_by(CopilotLog.created_at.desc()).limit(50)))
    slug_counts = Counter(s for log in logs for s in (log.article_slugs or []))
    return {
        "recent": [
            {"question": log.question, "language": log.language, "answered_by": log.answered_by,
             "created_at": log.created_at.isoformat(), "articles": log.article_slugs}
            for log in logs
        ],
        "top_articles": [{"slug": slug, "count": n} for slug, n in slug_counts.most_common(5)],
    }
