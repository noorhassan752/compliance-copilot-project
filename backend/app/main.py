"""
Hiring Compliance Copilot API - entry point.

Run locally:  uvicorn app.main:app --reload      Docs: http://127.0.0.1:8000/docs
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routes import admin, auth, cases, knowledge, readiness
from app.seed import run_seed

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("compliance-copilot")


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        run_seed(db)
    logger.info("Startup complete. AI enabled: %s", settings.ai_enabled)
    yield


app = FastAPI(
    title="Hiring Compliance Copilot API",
    description="Guides Kenyan employers and refugee candidates through work authorisation, tax, payroll and payment "
                "requirements (PLP-ILO Mini Hackathon, Track 2). General information, not legal advice.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_error(_: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Something went wrong on our side. Please try again."})


for r in (auth.router, readiness.router, cases.router, knowledge.router, admin.router):
    app.include_router(r)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Hiring Compliance Copilot API is running. Visit /docs for the API documentation."}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "version": app.version, "ai_enabled": settings.ai_enabled}
