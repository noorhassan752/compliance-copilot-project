"""End-to-end API tests. Run with:  pytest -v"""
from app.services import ai_service

FACTS = {
    "legal_status": "recognised_refugee", "refugee_id": "valid", "class_m": "applied", "kra_pin": False,
    "nssf": False, "sha": True, "engagement": "permanent", "monthly_gross": 60000,
    "payment_method": "mobile_money", "candidate_has_mobile_money": True,
}


def _create_case(client, headers, **overrides):
    body = {"candidate_name": "Test Candidate", "role_title": "Technician", "facts": {**FACTS, **overrides}}
    r = client.post("/api/cases", headers=headers, json=body)
    assert r.status_code == 201, r.text
    return r.json()


# ------------------------------------------------------------------ auth & permissions
def test_health_and_public_endpoints(client):
    assert client.get("/health").json()["status"] == "ok"
    assert len(client.get("/api/articles").json()) == 16
    assert client.get("/api/articles/class-m-permit").json()["sources"]
    assert client.get("/api/articles/nope").status_code == 404
    r = client.post("/api/payroll/calculate", json={"gross": 100000})
    assert r.json()["paye"] == 19308.35 and r.json()["as_of"]


def test_register_roles_and_permissions(client, new_refugee, employer_headers):
    refugee_headers, _ = new_refugee
    assert client.post("/api/auth/register", json={"email": "x@test.dev", "password": "Passw0rd!", "full_name": "X", "role": "admin"}).status_code == 422
    assert client.get("/api/cases", headers=refugee_headers).status_code == 403
    assert client.get("/api/readiness/me", headers=employer_headers).status_code == 403
    assert client.get("/api/admin/stats", headers=employer_headers).status_code == 403
    assert client.get("/api/cases").status_code == 401
    assert client.post("/api/copilot/ask", json={"question": "hello there"}).status_code == 401


# ------------------------------------------------------------------ hiring cases
def test_case_lifecycle_status_changes(client, employer_headers):
    case = _create_case(client, employer_headers)
    assert case["status"] == "blocked"
    keys = [s["key"] for s in case["steps"]]
    assert keys[0] in ("class_m_pending", "written_contract") and "kra_pin" in keys
    assert case["payroll"]["net_pay"] > 0

    # Tick every before_start step -> conditional; then the rest -> ready
    for s in case["steps"]:
        if s["timing"] == "before_start":
            case = client.patch(f"/api/cases/{case['id']}/steps/{s['id']}", headers=employer_headers, json={"done": True}).json()
    assert case["status"] == "conditional"
    for s in case["steps"]:
        if s["timing"] == "before_first_payroll":
            case = client.patch(f"/api/cases/{case['id']}/steps/{s['id']}", headers=employer_headers,
                                json={"done": True, "note": "Done at DRS"}).json()
    assert case["status"] == "ready"
    assert any(s["note"] == "Done at DRS" for s in case["steps"])


def test_updating_facts_keeps_ticks_and_regenerates(client, employer_headers):
    case = _create_case(client, employer_headers)
    contract = next(s for s in case["steps"] if s["key"] == "written_contract")
    client.patch(f"/api/cases/{case['id']}/steps/{contract['id']}", headers=employer_headers, json={"done": True})

    facts = {**FACTS, "class_m": "valid", "class_m_expiry": "2030-01-01", "kra_pin": True, "nssf": True}
    updated = client.put(f"/api/cases/{case['id']}/facts", headers=employer_headers, json=facts).json()
    keys = {s["key"]: s for s in updated["steps"]}
    assert "class_m_pending" not in keys and "class_m_ok" in keys and "kra_pin" not in keys
    assert keys["written_contract"]["done"] is True
    assert updated["status"] == "ready"


def test_case_isolation_and_delete(client, employer_headers):
    case = _create_case(client, employer_headers)
    other = client.post("/api/auth/register", json={"email": "boss2@test.dev", "password": "Passw0rd!", "full_name": "Other Boss",
                                                    "role": "employer", "organization": "Other Co"}).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get(f"/api/cases/{case['id']}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/cases/{case['id']}", headers=employer_headers).status_code == 204
    assert client.get(f"/api/cases/{case['id']}", headers=employer_headers).status_code == 404


def test_case_validation(client, employer_headers):
    r = client.post("/api/cases", headers=employer_headers,
                    json={"candidate_name": "A", "role_title": "X", "facts": {"legal_status": "tourist"}})
    assert r.status_code == 422


def test_translate_needs_ai_then_works_with_ai(client, employer_headers, monkeypatch):
    case = _create_case(client, employer_headers)
    assert client.post(f"/api/cases/{case['id']}/translate", headers=employer_headers, json={"language": "sw"}).status_code == 503

    def fake_chat(messages, **kw):
        import json
        items = json.loads(messages[1]["content"])["items"]
        return json.dumps({"items": [{**i, "title": "SW " + i["title"]} for i in items]})
    monkeypatch.setattr(ai_service, "_chat", fake_chat)
    r = client.post(f"/api/cases/{case['id']}/translate", headers=employer_headers, json={"language": "sw"})
    assert r.status_code == 200 and r.json()[0]["title"].startswith("SW ")


# ------------------------------------------------------------------ candidate readiness
def test_readiness_flow_privacy_and_prefill(client, new_refugee, employer_headers, admin_headers):
    headers, user = new_refugee
    me = client.get("/api/readiness/me", headers=headers).json()
    assert me["score"] == 0 and me["next_steps"]

    body = {"legal_status": "recognised_refugee", "profession": "Accountant", "registered_location": "Kakuma",
            "is_shared": True, "documents": {
                "refugee_id": {"status": "have", "expiry": "2030-01-01", "verified": True},  # self-verify must be ignored
                "class_m": {"status": "applied"}, "kra_pin": {"status": "have"}}}
    me = client.put("/api/readiness/me", headers=headers, json=body).json()
    assert me["documents"]["refugee_id"]["verified"] is False
    assert me["score"] == 25 + 15 + 15  # ID + half of Class M + KRA PIN

    bad = client.put("/api/readiness/me", headers=headers, json={**body, "documents": {"passport_number": {"status": "have"}}})
    assert bad.status_code == 422

    public = client.get(f"/api/readiness/shared/{me['share_slug']}").json()
    assert public["full_name"] == "Test Refugee" and "email" not in public

    pre = client.get(f"/api/cases/prefill/{me['share_slug']}", headers=employer_headers).json()
    assert pre["facts"]["class_m"] == "applied" and pre["facts"]["kra_pin"] is True
    assert pre["facts"]["regulated_profession"] is False  # qualifications not tracked

    # Admin verifies the ID; a later unchanged save keeps it, a change resets it
    v = client.post(f"/api/admin/candidates/{user['id']}/verify", headers=admin_headers, json={"doc_key": "refugee_id", "verified": True})
    assert v.json()["documents"]["refugee_id"]["verified"] is True
    assert client.post(f"/api/admin/candidates/{user['id']}/verify", headers=admin_headers,
                       json={"doc_key": "sha", "verified": True}).status_code == 409
    me = client.put("/api/readiness/me", headers=headers, json=body).json()
    assert me["documents"]["refugee_id"]["verified"] is True
    body["documents"]["refugee_id"]["expiry"] = "2031-01-01"
    me = client.put("/api/readiness/me", headers=headers, json=body).json()
    assert me["documents"]["refugee_id"]["verified"] is False

    body["is_shared"] = False
    client.put("/api/readiness/me", headers=headers, json=body)
    assert client.get(f"/api/readiness/shared/{me['share_slug']}").status_code == 404


def test_asylum_seeker_score_capped(client, new_refugee):
    headers, _ = new_refugee
    docs = {k: {"status": "have"} for k in ["refugee_id", "class_m", "kra_pin", "sha", "nssf", "sim_mobile_money"]}
    me = client.put("/api/readiness/me", headers=headers, json={"legal_status": "asylum_seeker", "documents": docs}).json()
    assert me["score"] == 20 and me["next_steps"][0]["key"] == "status"


# ------------------------------------------------------------------ copilot
def test_copilot_retrieval_fallback_and_logging(client, employer_headers, admin_headers):
    r = client.post("/api/copilot/ask", headers=employer_headers, json={"question": "How do I get a Class M permit?"}).json()
    assert r["answered_by"] == "retrieval" and r["articles"][0]["slug"] == "class-m-permit"
    none = client.post("/api/copilot/ask", headers=employer_headers, json={"question": "best pizza recipe"}).json()
    assert none["articles"] == [] and "couldn't find" in none["answer"]
    q = client.get("/api/admin/questions", headers=admin_headers).json()
    assert q["recent"][0]["question"] == "best pizza recipe"


def test_copilot_with_ai_grounded_context(client, employer_headers, monkeypatch):
    captured = {}

    def fake_chat(messages, **kw):
        captured["system"] = messages[0]["content"]
        return "Apply on eFNS; it is free [class-m-permit]. General information, not legal advice."
    monkeypatch.setattr(ai_service, "_chat", fake_chat)
    r = client.post("/api/copilot/ask", headers=employer_headers,
                    json={"question": "Class M cost?", "language": "sw", "history": [{"role": "user", "content": "hi"}]}).json()
    assert r["answered_by"] == "ai" and "[class-m-permit]" in r["answer"]
    assert "[class-m-permit]" in captured["system"] and "Kiswahili" in captured["system"]


# ------------------------------------------------------------------ admin
def test_admin_stats_and_article_crud(client, admin_headers, employer_headers):
    s = client.get("/api/admin/stats", headers=admin_headers).json()
    assert s["cases_total"] >= 3 and s["articles"] == 16 and s["top_blockers"]

    art = {"slug": "test-article", "title": "A test article title", "category": "Support", "summary": "A short summary here.",
           "body": "Body text that is long enough to pass validation rules.", "last_reviewed": "2026-11-26",
           "sources": [{"title": "Example", "url": "https://example.org"}]}
    assert client.post("/api/admin/articles", headers=employer_headers, json=art).status_code == 403
    created = client.post("/api/admin/articles", headers=admin_headers, json=art)
    assert created.status_code == 201
    assert client.post("/api/admin/articles", headers=admin_headers, json=art).status_code == 409
    bad = client.post("/api/admin/articles", headers=admin_headers, json={**art, "slug": "x2", "sources": [{"title": "t", "url": "javascript:alert(1)"}]})
    assert bad.status_code == 422
    upd = client.put(f"/api/admin/articles/{created.json()['id']}", headers=admin_headers, json={**art, "is_published": False}).json()
    assert upd["is_published"] is False
    assert client.get("/api/articles/test-article").status_code == 404
    assert client.delete(f"/api/admin/articles/{created.json()['id']}", headers=admin_headers).status_code == 204
