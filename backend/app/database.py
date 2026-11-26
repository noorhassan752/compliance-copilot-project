"""
Database connection.

SQLAlchemy lets the same Python code talk to SQLite (local development) and
PostgreSQL on Supabase (production). Only DATABASE_URL changes.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

connect_args = {}
engine_kwargs = {"pool_pre_ping": True}  # re-checks connections that went stale

if settings.database_url.startswith("sqlite"):
    # SQLite needs this when FastAPI uses it from several threads.
    connect_args["check_same_thread"] = False
else:
    # Keep the pool small: Supabase's free tier limits concurrent connections.
    engine_kwargs.update(pool_size=5, max_overflow=5, pool_recycle=300)

engine = create_engine(settings.database_url, connect_args=connect_args, **engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: opens a session per request and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
