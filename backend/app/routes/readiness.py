"""Refugee candidate: own work-readiness record + public share link."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ROLE_REFUGEE, Readiness, User
from app.routes.auth import new_share_slug
from app.schemas import DOC_KEYS, DocumentState, PublicReadiness, ReadinessOut, ReadinessUpdate
from app.security import require_roles
from app.services import readiness as svc

router = APIRouter(prefix="/api/readiness", tags=["Candidate readiness"])
refugee_only = require_roles(ROLE_REFUGEE)


def _docs(r: Readiness) -> dict[str, DocumentState]:
    stored = r.documents or {}
    return {k: DocumentState(**stored.get(k, {})) for k in DOC_KEYS}


def _get(user: User, db: Session) -> Readiness:
    if user.readiness is None:
        user.readiness = Readiness(user_id=user.id, share_slug=new_share_slug(db), documents={})
        db.commit()
    return user.readiness


def to_out(r: Readiness) -> ReadinessOut:
    docs = r.documents or {}
    return ReadinessOut(
        share_slug=r.share_slug, is_shared=r.is_shared, legal_status=r.legal_status, eac_national=r.eac_national,
        registered_location=r.registered_location, profession=r.profession, documents=_docs(r),
        score=svc.score(docs, r.legal_status), next_steps=svc.next_steps(docs, r.legal_status), updated_at=r.updated_at,
    )


@router.get("/me", response_model=ReadinessOut)
def my_readiness(user: User = Depends(refugee_only), db: Session = Depends(get_db)):
    return to_out(_get(user, db))


@router.put("/me", response_model=ReadinessOut)
def update_readiness(body: ReadinessUpdate, user: User = Depends(refugee_only), db: Session = Depends(get_db)):
    r = _get(user, db)
    old = r.documents or {}
    new_docs = {}
    for key, state in body.documents.items():
        data = state.model_dump(mode="json")
        prev = old.get(key, {})
        # Candidates cannot verify their own documents; verification survives only if nothing changed.
        unchanged = prev.get("status") == data["status"] and prev.get("expiry") == data["expiry"]
        data["verified"] = bool(prev.get("verified")) and unchanged
        new_docs[key] = data
    r.documents = new_docs
    r.legal_status = body.legal_status
    r.eac_national = body.eac_national
    r.registered_location = body.registered_location.strip()
    r.profession = body.profession.strip()
    r.is_shared = body.is_shared
    db.commit()
    db.refresh(r)
    return to_out(r)


@router.get("/shared/{slug}", response_model=PublicReadiness)
def shared_readiness(slug: str, db: Session = Depends(get_db)):
    """Public: what a candidate chose to share with employers (statuses only, never document numbers)."""
    r = db.scalar(select(Readiness).where(Readiness.share_slug == slug))
    if not r or not r.is_shared or not r.user.is_active:
        raise HTTPException(status_code=404, detail="This readiness profile is not shared or does not exist.")
    return PublicReadiness(
        full_name=r.user.full_name, profession=r.profession, registered_location=r.registered_location,
        legal_status=r.legal_status, eac_national=r.eac_national, documents=_docs(r),
        score=svc.score(r.documents or {}, r.legal_status), updated_at=r.updated_at,
    )
