"""
Central configuration. Every setting comes from an environment variable so
secrets never live in the code. Locally: backend/.env. On Render: Environment tab.
"""
import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


def _normalise_db_url(url: str) -> str:
    """Supabase/Render give 'postgres://' or 'postgresql://'; SQLAlchemy needs the psycopg driver name."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Settings:
    def __init__(self) -> None:
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.database_url = _normalise_db_url(os.getenv("DATABASE_URL", "sqlite:///./copilot.db"))

        self.jwt_secret = os.getenv("JWT_SECRET", "dev-only-insecure-secret-change-me")
        self.jwt_algorithm = "HS256"
        self.jwt_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
        self.allowed_origins = [
            o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()
        ]

        # AI (Groq, OpenAI-compatible). Empty key = rule-based / retrieval-only mode.
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.groq_model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.groq_api_url = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")
        self.ai_timeout_seconds = float(os.getenv("AI_TIMEOUT_SECONDS", "30"))
        self.max_questions_per_user_per_day = int(os.getenv("MAX_QUESTIONS_PER_DAY", "40"))

        # Demo data + admin
        self.seed_demo_data = os.getenv("SEED_DEMO_DATA", "true").lower() == "true"
        self.demo_password = os.getenv("DEMO_PASSWORD", "Demo@2026")
        self.admin_email = os.getenv("ADMIN_EMAIL", "")
        self.admin_password = os.getenv("ADMIN_PASSWORD", "")

    @property
    def ai_enabled(self) -> bool:
        return bool(self.groq_api_key)

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

if settings.is_production and settings.jwt_secret.startswith("dev-only"):
    raise RuntimeError("JWT_SECRET must be set to a long random value in production.")
