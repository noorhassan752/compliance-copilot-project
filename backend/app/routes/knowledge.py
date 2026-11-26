"""Knowledge base (public read, admin write), AI copilot, payroll calculator."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import ROLE_ADMIN, CopilotLog, KBArticle, User
from app.schemas import ArticleIn, ArticleOut, CopilotRequest, CopilotResponse, CopilotSource, PayrollRequest
from app.security import get_current_user, require_roles
from app.services import ai_service, payroll
from app.services.retrieval import KBIndex

router = APIRouter(prefix="/api", tags=["Knowledge base, copilot & payroll"])
admin_only = require_roles(ROLE_ADMIN)


def _article_dict(a: KBArticle) -> dict:
    return {"slug": a.slug, "title": a.title, "category": a.category, "summary": a.summary, "body": a.body,
            "sources": a.sources, "last_reviewed": a.last_reviewed}


# ---------------------------------------------------------------- articles
@router.get("/articles", response_model=list[ArticleOut])
def list_articles(
    q: str | None = Query(default=None, max_length=200),
    category: str | None = Query(default=None, max_length=40),
    db: Session = Depends(get_db),
):
    articles = list(db.scalars(select(KBArticle).where(KBArticle.is_published.is_(True)).order_by(KBArticle.category, KBArticle.title)))
    if category:
        articles = [a for a in articles if a.category.lower() == category.lower()]
    if q and q.strip():
        ranked = KBIndex([_article_dict(a) for a in articles]).search(q, top_k=20, min_score=0.3)
        by_slug = {a.slug: a for a in articles}
        articles = [by_slug[r[0]["slug"]] for r in ranked]
    return articles


@router.get("/articles/{slug}", response_model=ArticleOut)
def get_article(slug: str, db: Session = Depends(get_db)):
    a = db.scalar(select(KBArticle).where(KBArticle.slug == slug, KBArticle.is_published.is_(True)))
    if not a:
        raise HTTPException(status_code=404, detail="Article not found.")
    return a


@router.get("/admin/articles", response_model=list[ArticleOut])
def admin_list_articles(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    return list(db.scalars(select(KBArticle).order_by(KBArticle.category, KBArticle.title)))


@router.post("/admin/articles", response_model=ArticleOut, status_code=201)
def create_article(body: ArticleIn, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    if db.scalar(select(KBArticle.id).where(KBArticle.slug == body.slug)):
        raise HTTPException(status_code=409, detail="An article with this slug already exists.")
    a = KBArticle(**body.model_dump(mode="python", exclude={"sources"}), sources=[s.model_dump() for s in body.sources])
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


@router.put("/admin/articles/{article_id}", response_model=ArticleOut)
def update_article(article_id: int, body: ArticleIn, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    a = db.get(KBArticle, article_id)
    if not a:
        raise HTTPException(status_code=404, detail="Article not found.")
    clash = db.scalar(select(KBArticle.id).where(KBArticle.slug == body.slug, KBArticle.id != article_id))
    if clash:
        raise HTTPException(status_code=409, detail="Another article already uses this slug.")
    for field, value in body.model_dump(mode="python", exclude={"sources"}).items():
        setattr(a, field, value)
    a.sources = [s.model_dump() for s in body.sources]
    db.commit()
    db.refresh(a)
    return a


@router.delete("/admin/articles/{article_id}", status_code=204)
def delete_article(article_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    a = db.get(KBArticle, article_id)
    if not a:
        raise HTTPException(status_code=404, detail="Article not found.")
    db.delete(a)
    db.commit()
    return Response(status_code=204)


# ---------------------------------------------------------------- copilot
FALLBACK_INTRO = {
    "en": "The AI assistant is offline, so here are the most relevant verified articles:",
    "sw": "Msaidizi wa AI haupatikani kwa sasa. Hizi ni makala zinazohusiana zaidi (kwa Kiingereza):",
    "so": "Kaaliyaha AI hadda ma shaqeynayo. Kuwani waa maqaallada ugu habboon (Ingiriisi):",
    "ar": "المساعد الذكي غير متاح حاليًا. إليك أكثر المقالات صلة (باللغة الإنجليزية):",
    "fr": "L'assistant IA est indisponible. Voici les articles vérifiés les plus pertinents (en anglais) :",
}
NO_MATCH = {
    "en": "I couldn't find verified information about that in the knowledge base. Please contact the Department of Refugee Services, "
          "the Directorate of Immigration Services, KRA, NSSF or SHA directly, or a free legal aid organisation.",
}


@router.post("/copilot/ask", response_model=CopilotResponse)
def ask_copilot(body: CopilotRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    since = datetime.now(timezone.utc) - timedelta(days=1)
    asked_today = db.scalar(select(func.count(CopilotLog.id)).where(CopilotLog.user_id == user.id, CopilotLog.created_at >= since))
    if asked_today >= settings.max_questions_per_user_per_day:
        raise HTTPException(status_code=429, detail="Daily question limit reached. Please try again tomorrow.")

    articles = [_article_dict(a) for a in db.scalars(select(KBArticle).where(KBArticle.is_published.is_(True)))]
    # Include the last user turn so follow-ups like "how long does it take?" still find the right article.
    last_user = next((t.content for t in reversed(body.history) if t.role == "user"), "")
    hits = KBIndex(articles).search(f"{body.question} {last_user}", top_k=3)
    top = [h[0] for h in hits]

    answer = ai_service.copilot_answer(body.question, top, body.language, [t.model_dump() for t in body.history]) if top else None
    answered_by = "ai"
    if answer is None:
        answered_by = "retrieval"
        if top:
            lines = [FALLBACK_INTRO.get(body.language, FALLBACK_INTRO["en"])]
            lines += [f"- {a['title']}: {a['summary']} [{a['slug']}]" for a in top]
            lines.append("General information, not legal advice.")
            answer = "\n".join(lines)
        else:
            answer = NO_MATCH["en"]

    db.add(CopilotLog(user_id=user.id, question=body.question.strip()[:1000], language=body.language,
                      answered_by=answered_by, article_slugs=[a["slug"] for a in top]))
    db.commit()
    return CopilotResponse(
        answer=answer, answered_by=answered_by, language=body.language,
        articles=[CopilotSource(slug=a["slug"], title=a["title"], last_reviewed=a["last_reviewed"], sources=a["sources"]) for a in top],
    )


# ---------------------------------------------------------------- payroll (public)
@router.post("/payroll/calculate", response_model=dict)
def calculate_payroll(body: PayrollRequest):
    return {**payroll.calculate(body.gross).as_dict(), "as_of": payroll.RATES["as_of"], "sources": payroll.SOURCES}
