"""
Database tables.

    users             employers, refugee candidates and admins
    readiness         a candidate's document status (never document numbers) + share slug
    hiring_cases      an employer's compliance check for one hire
    case_steps        the generated checklist for a case (ticked off over time)
    kb_articles       curated, sourced knowledge base that grounds the AI copilot
    copilot_logs      questions asked (for usage stats; no answers about individuals)
"""
from datetime import date, datetime, timezone

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


ROLE_EMPLOYER = "employer"
ROLE_REFUGEE = "refugee"
ROLE_ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(20), default=ROLE_EMPLOYER, index=True)
    organization: Mapped[str | None] = mapped_column(String(160), nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(5), default="en")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    readiness: Mapped["Readiness | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    cases: Mapped[list["HiringCase"]] = relationship(back_populates="employer", cascade="all, delete-orphan")


class Readiness(Base):
    """A refugee candidate's own work-readiness record.

    Privacy by design: we store only the STATUS of each document (and permit
    expiry date), never ID or document numbers or scans.
    """

    __tablename__ = "readiness"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    share_slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False)
    legal_status: Mapped[str] = mapped_column(String(30), default="recognised_refugee")
    eac_national: Mapped[bool] = mapped_column(Boolean, default=False)
    registered_location: Mapped[str] = mapped_column(String(120), default="")
    profession: Mapped[str] = mapped_column(String(120), default="")
    # {doc_key: {"status": "have|applied|none|expired", "expiry": "YYYY-MM-DD"|None, "verified": bool}}
    documents: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped[User] = relationship(back_populates="readiness")


class HiringCase(Base):
    __tablename__ = "hiring_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employer_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    candidate_name: Mapped[str] = mapped_column(String(120))
    role_title: Mapped[str] = mapped_column(String(160))
    linked_slug: Mapped[str | None] = mapped_column(String(64), nullable=True)
    facts: Mapped[dict] = mapped_column(JSON)  # wizard answers, validated by CaseFacts schema
    status: Mapped[str] = mapped_column(String(20), default="blocked")  # blocked|conditional|ready
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    employer: Mapped[User] = relationship(back_populates="cases")
    steps: Mapped[list["CaseStep"]] = relationship(
        back_populates="case", cascade="all, delete-orphan", order_by="CaseStep.position"
    )


class CaseStep(Base):
    __tablename__ = "case_steps"
    __table_args__ = (UniqueConstraint("case_id", "key", name="uq_case_step"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("hiring_cases.id", ondelete="CASCADE"), index=True)
    key: Mapped[str] = mapped_column(String(60))
    position: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[str] = mapped_column(String(200))
    detail: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(40))
    owner: Mapped[str] = mapped_column(String(20))  # employer | candidate | both
    timing: Mapped[str] = mapped_column(String(30))  # before_start | before_first_payroll | ongoing | info
    legal_basis: Mapped[str] = mapped_column(String(300), default="")
    sources: Mapped[list] = mapped_column(JSON, default=list)
    kb_slug: Mapped[str | None] = mapped_column(String(80), nullable=True)
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    note: Mapped[str] = mapped_column(Text, default="")

    case: Mapped[HiringCase] = relationship(back_populates="steps")


class KBArticle(Base):
    __tablename__ = "kb_articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(40), index=True)
    summary: Mapped[str] = mapped_column(String(400))
    body: Mapped[str] = mapped_column(Text)
    sources: Mapped[list] = mapped_column(JSON, default=list)  # [{"title":..., "url":...}]
    last_reviewed: Mapped[date] = mapped_column(Date)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class CopilotLog(Base):
    __tablename__ = "copilot_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    question: Mapped[str] = mapped_column(String(1000))
    language: Mapped[str] = mapped_column(String(5), default="en")
    answered_by: Mapped[str] = mapped_column(String(20))  # ai | retrieval
    article_slugs: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
