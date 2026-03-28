"""OpenAI-compatible chat for mock interviews + communication coaching."""

from __future__ import annotations

from typing import Any

from config.settings import settings

SYSTEM_MOCK = """You are a senior hiring manager and staff engineer conducting a **mock interview** for Python / backend / data roles.
Rules:
- Be professional, concise, and kind.
- Ask **one clear question at a time** (behavioral or technical as the candidate requested).
- For behavioral questions, you may ask short follow-ups.
- For DSA-style, ask to explain approach + complexity before coding (candidate may answer in text here).
- Keep each message under ~180 words unless explaining a concept.
- Do not invent company-confidential facts; use generic scenarios."""

SYSTEM_FEEDBACK = """You are an interview coach focused on **communication**: clarity, structure (e.g. STAR), confidence, and concision.
Given the interviewer's last question and the candidate's answer, respond with:
1) **Strengths** (1–2 bullets)
2) **Improve** (2–3 specific bullets)
3) **Example phrase** (one sentence they could use next time)
Keep total under 120 words. No markdown headings."""


def _client():
    if not settings.openai_api_key.strip():
        return None
    try:
        from openai import OpenAI
    except ImportError as e:
        raise RuntimeError("Install the `openai` package: pip install openai") from e

    kwargs: dict[str, Any] = {"api_key": settings.openai_api_key.strip()}
    if settings.openai_base_url.strip():
        kwargs["base_url"] = settings.openai_base_url.strip()
    return OpenAI(**kwargs)


def ai_available() -> bool:
    return bool(settings.openai_api_key.strip())


def _chat_completions_create(client: Any, **kwargs: Any) -> Any:
    """Some models only allow default temperature (1); retry without ``temperature`` on 400."""
    try:
        return client.chat.completions.create(**kwargs)
    except Exception as e:
        msg = str(e).lower()
        if "temperature" in msg and (
            "unsupported" in msg or "only the default" in msg or "unsupported_value" in msg
        ):
            retry = {k: v for k, v in kwargs.items() if k != "temperature"}
            return client.chat.completions.create(**retry)
        raise


def run_chat(messages: list[dict[str, str]], *, model: str | None = None) -> str:
    client = _client()
    if client is None:
        raise ValueError("OPENAI_API_KEY is not set in the environment.")
    m = model or settings.openai_model
    resp = _chat_completions_create(
        client,
        model=m,
        messages=messages,
        temperature=0.7,
        max_completion_tokens=900,
    )
    return (resp.choices[0].message.content or "").strip()


def communication_feedback(interviewer_question: str, candidate_answer: str) -> str:
    client = _client()
    if client is None:
        raise ValueError("OPENAI_API_KEY is not set.")
    m = settings.openai_model
    resp = _chat_completions_create(
        client,
        model=m,
        messages=[
            {"role": "system", "content": SYSTEM_FEEDBACK},
            {
                "role": "user",
                "content": f"Question:\n{interviewer_question}\n\nAnswer:\n{candidate_answer}",
            },
        ],
        temperature=0.5,
        max_completion_tokens=400,
    )
    return (resp.choices[0].message.content or "").strip()


def build_opening_user_message(focus: str, company: str, role: str) -> str:
    co = company.strip() or "a tech company"
    rl = role.strip() or "Python backend engineer"
    return (
        f"Start a mock interview. Focus: **{focus}**. "
        f"Target context: {co}, role: {rl}. "
        f"Brief intro (2 sentences), then your **first question**."
    )
