import os
import sys
import tempfile
from pathlib import Path

# Point the app at a throwaway SQLite DB and disable AI BEFORE importing it.
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", f"sqlite:///{_tmp}/test.db")
os.environ["GROQ_API_KEY"] = ""
os.environ["ENVIRONMENT"] = "test"
os.environ["ADMIN_EMAIL"] = "admin@test.dev"
os.environ["ADMIN_PASSWORD"] = "AdminPass123"
os.environ["SEED_DEMO_DATA"] = "true"
os.environ["DEMO_PASSWORD"] = "Demo@2026"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # "with" runs the startup (table creation + seed)
        yield c


def login(client, email, password):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def admin_headers(client):
    return login(client, "admin@test.dev", "AdminPass123")


@pytest.fixture
def employer_headers(client):
    return login(client, "employer@copilot.demo", "Demo@2026")


_counter = {"n": 0}


@pytest.fixture
def new_refugee(client):
    """Registers a brand-new refugee candidate and returns (headers, user)."""
    _counter["n"] += 1
    r = client.post("/api/auth/register", json={
        "email": f"refugee{_counter['n']}@test.dev", "password": "Passw0rd!",
        "full_name": "Test Refugee", "role": "refugee",
    })
    assert r.status_code == 201, r.text
    body = r.json()
    return {"Authorization": f"Bearer {body['access_token']}"}, body["user"]
