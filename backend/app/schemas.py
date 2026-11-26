"""Request/response validation (Pydantic). Invalid input gets an automatic, readable 422 error."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

Lang = Literal["en", "sw", "so", "ar", "fr"]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------- auth
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=2, max_length=120)
    role: Literal["employer", "refugee"] = "employer"
    organization: str | None = Field(default=None, max_length=160)
    preferred_language: Lang = "en"

    @field_validator("password")
    @classmethod
    def strength(cls, v: str) -> str:
        if not any(c.isdigit() for c in v) or not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v

    @field_validator("full_name")
    @classmethod
    def strip(cls, v: str) -> str:
        return v.strip()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserOut(ORMModel):
    id: int
    email: str
    full_name: str
    role: str
    organization: str | None = None
    preferred_language: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------------------------------------------------------------- readiness (refugee)
DOC_KEYS = ["refugee_id", "class_m", "kra_pin", "nssf", "sha", "sim_mobile_money", "bank_account", "qualifications"]
DocStatus = Literal["have", "applied", "none", "expired", "not_needed"]


class DocumentState(BaseModel):
    status: DocStatus = "none"
    expiry: date | None = None
    verified: bool = False


class ReadinessUpdate(BaseModel):
    legal_status: Literal["recognised_refugee", "asylum_seeker"] = "recognised_refugee"
    eac_national: bool = False
    registered_location: str = Field(default="", max_length=120)
    profession: str = Field(default="", max_length=120)
    is_shared: bool = False
    documents: dict[str, DocumentState] = Field(default_factory=dict)

    @field_validator("documents")
    @classmethod
    def known_keys(cls, v: dict) -> dict:
        unknown = set(v) - set(DOC_KEYS)
        if unknown:
            raise ValueError(f"Unknown document(s): {', '.join(sorted(unknown))}")
        return v


class ReadinessOut(BaseModel):
    share_slug: str
    is_shared: bool
    legal_status: str
    eac_national: bool
    registered_location: str
    profession: str
    documents: dict[str, DocumentState]
    score: int
    next_steps: list[dict]
    updated_at: datetime | None = None


class PublicReadiness(BaseModel):
    full_name: str
    profession: str
    registered_location: str
    legal_status: str
    eac_national: bool
    documents: dict[str, DocumentState]
    score: int
    updated_at: datetime | None = None


# ---------------------------------------------------------------- hiring cases
class CaseFacts(BaseModel):
    legal_status: Literal["recognised_refugee", "asylum_seeker", "unsure"]
    eac_national: bool = False
    refugee_id: Literal["valid", "expired", "none"] = "valid"
    class_m: Literal["valid", "applied", "none", "expired"] = "none"
    class_m_expiry: date | None = None
    kra_pin: bool = False
    nssf: bool = False
    sha: bool = False
    engagement: Literal["permanent", "fixed_term", "short_term", "consultant"] = "permanent"
    job_outside_registered_area: bool = False
    regulated_profession: bool = False
    monthly_gross: float = Field(default=0, ge=0, le=10_000_000)
    payment_method: Literal["mobile_money", "bank", "cash"] = "mobile_money"
    candidate_has_mobile_money: bool = False
    candidate_has_bank: bool = False

    @model_validator(mode="after")
    def check_expiry(self):
        if self.class_m != "valid":
            self.class_m_expiry = None
        return self


class CaseCreate(BaseModel):
    candidate_name: str = Field(min_length=2, max_length=120)
    role_title: str = Field(min_length=2, max_length=160)
    linked_slug: str | None = Field(default=None, max_length=64)
    facts: CaseFacts


class StepOut(ORMModel):
    id: int
    key: str
    title: str
    detail: str
    category: str
    owner: str
    timing: str
    legal_basis: str
    sources: list
    kb_slug: str | None
    done: bool
    done_at: datetime | None
    note: str


class StepUpdate(BaseModel):
    done: bool | None = None
    note: str | None = Field(default=None, max_length=1000)


class CaseSummary(ORMModel):
    id: int
    candidate_name: str
    role_title: str
    status: str
    created_at: datetime
    updated_at: datetime | None
    steps_total: int = 0
    steps_done: int = 0
    blockers: int = 0


class CaseOut(ORMModel):
    id: int
    candidate_name: str
    role_title: str
    linked_slug: str | None
    facts: dict
    status: str
    status_label: str
    created_at: datetime
    updated_at: datetime | None
    steps: list[StepOut]
    payroll: dict | None


class TranslateRequest(BaseModel):
    language: Lang


# ---------------------------------------------------------------- payroll
class PayrollRequest(BaseModel):
    gross: float = Field(ge=0, le=10_000_000)


# ---------------------------------------------------------------- knowledge base & copilot
class SourceLink(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    url: str = Field(pattern=r"^https?://", max_length=500)


class ArticleIn(BaseModel):
    slug: str = Field(min_length=3, max_length=80, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=5, max_length=200)
    category: str = Field(min_length=2, max_length=40)
    summary: str = Field(min_length=10, max_length=400)
    body: str = Field(min_length=30, max_length=20000)
    sources: list[SourceLink] = Field(min_length=1, max_length=10)
    last_reviewed: date
    is_published: bool = True


class ArticleOut(ORMModel):
    id: int
    slug: str
    title: str
    category: str
    summary: str
    body: str
    sources: list
    last_reviewed: date
    is_published: bool
    updated_at: datetime | None = None


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class CopilotRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    language: Lang = "en"
    history: list[ChatTurn] = Field(default_factory=list, max_length=10)


class CopilotSource(BaseModel):
    slug: str
    title: str
    last_reviewed: date
    sources: list


class CopilotResponse(BaseModel):
    answer: str
    answered_by: Literal["ai", "retrieval"]
    articles: list[CopilotSource]
    language: str


# ---------------------------------------------------------------- admin
class AdminStats(BaseModel):
    employers: int
    candidates: int
    cases_total: int
    cases_by_status: dict[str, int]
    top_blockers: list[dict]
    readiness_shared: int
    articles: int
    questions_total: int
    questions_7d: int
    ai_enabled: bool


class AdminCandidate(BaseModel):
    user_id: int
    full_name: str
    email: str
    profession: str
    legal_status: str
    score: int
    documents: dict[str, DocumentState]
    is_shared: bool
    updated_at: datetime | None


class VerifyRequest(BaseModel):
    doc_key: str
    verified: bool

    @field_validator("doc_key")
    @classmethod
    def known(cls, v: str) -> str:
        if v not in DOC_KEYS:
            raise ValueError("Unknown document.")
        return v
