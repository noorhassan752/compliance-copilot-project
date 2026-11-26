"""
AI service (Groq free tier, OpenAI-compatible API).

Safety rules for legal content:
  * The copilot answers ONLY from retrieved knowledge-base articles and must cite them.
  * If the articles don't cover the question, it says so and points to the right office.
  * It never invents laws, fees or deadlines, and reminds users it is not legal advice.
  * Every function returns None on failure so callers can fall back gracefully.
"""
import json
import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

LANGUAGES = {"en": "English", "sw": "Kiswahili", "so": "Somali", "ar": "Arabic", "fr": "French"}


def _chat(messages: list[dict], temperature: float = 0.2, json_mode: bool = False) -> str | None:
    if not settings.ai_enabled:
        return None
    payload = {"model": settings.groq_model, "temperature": temperature, "messages": messages}
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    try:
        r = httpx.post(settings.groq_api_url, headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                       json=payload, timeout=settings.ai_timeout_seconds)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as exc:
        logger.warning("AI request failed with HTTP %s", exc.response.status_code)
    except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
        logger.warning("AI request failed: %s", exc.__class__.__name__)
    return None


COPILOT_PROMPT = """You are the Hiring Compliance Copilot for Kenya. You help employers hire refugees lawfully and help refugees understand
work, tax and payment requirements.

STRICT RULES
1. Use ONLY the facts in the CONTEXT articles below. Do not use outside knowledge about laws, fees, rates or deadlines.
2. Cite the articles you used with their tag, e.g. [class-m-permit]. Every factual sentence needs a citation.
3. If the CONTEXT does not answer the question, say clearly that you don't have verified information on that, and suggest the
   right office (Department of Refugee Services, Directorate of Immigration Services, KRA, NSSF, SHA) or a legal aid organisation.
4. Be practical: give short numbered steps when the user asks "how". Keep answers under 220 words.
5. Never ask for or repeat ID/document numbers. Never advise anyone to work without the required permit or to evade tax.
6. Reply in {language}. Keep official names (e.g. "Class M", "KRA PIN", "eCitizen") in their original form.
7. End with one short line saying this is general information, not legal advice (in {language}).

CONTEXT
{context}"""


def copilot_answer(question: str, articles: list[dict], language: str, history: list[dict] | None = None) -> str | None:
    context = "\n\n".join(
        f"[{a['slug']}] {a['title']} (last reviewed {a['last_reviewed']})\n{a['body']}" for a in articles
    ) or "(no relevant articles found)"
    messages = [{"role": "system", "content": COPILOT_PROMPT.format(language=LANGUAGES.get(language, "English"), context=context)}]
    for turn in (history or [])[-4:]:  # short memory for follow-up questions
        if turn.get("role") in ("user", "assistant") and isinstance(turn.get("content"), str):
            messages.append({"role": turn["role"], "content": turn["content"][:1500]})
    messages.append({"role": "user", "content": question})
    answer = _chat(messages)
    return answer.strip() if answer else None


TRANSLATE_PROMPT = """Translate the JSON values into {language} for a refugee job candidate or employer in Kenya.
Keep official names unchanged (Class M, KRA PIN, NSSF, SHA, SHIF, eCitizen, eFNS, iTax, DRS, UNHCR, KSh amounts, dates).
Use simple, clear language. Return JSON with exactly the same keys: {{"items": [{{"key": str, "title": str, "detail": str}}]}}"""


def translate_steps(steps: list[dict], language: str) -> list[dict] | None:
    if language not in LANGUAGES or language == "en":
        return None
    payload = {"items": [{"key": s["key"], "title": s["title"], "detail": s["detail"]} for s in steps]}
    raw = _chat(
        [{"role": "system", "content": TRANSLATE_PROMPT.format(language=LANGUAGES[language])},
         {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
        temperature=0.1, json_mode=True,
    )
    try:
        items = json.loads(raw)["items"] if raw else None
    except (json.JSONDecodeError, KeyError, TypeError):
        return None
    if not isinstance(items, list):
        return None
    wanted = {s["key"] for s in steps}
    clean = [
        {"key": str(i["key"]), "title": str(i["title"])[:300], "detail": str(i["detail"])[:3000]}
        for i in items if isinstance(i, dict) and i.get("key") in wanted and i.get("title") and i.get("detail")
    ]
    return clean if len(clean) == len(steps) else None
