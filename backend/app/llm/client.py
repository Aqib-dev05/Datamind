"""Gemini model (LangChain). Key aur model dono .env se: GEMINI_API_KEY, LC_MODEL."""
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GEMINI_API_KEY, LC_MODEL, LLM_MAX_RETRIES, LLM_TIMEOUT_SECONDS


class LLMNotConfiguredError(RuntimeError):
    """GEMINI_API_KEY ya LC_MODEL .env mein nahi mila."""


def get_llm() -> ChatGoogleGenerativeAI:
    missing = [name for name, val in (("GEMINI_API_KEY", GEMINI_API_KEY), ("LC_MODEL", LC_MODEL)) if not val]
    if missing:
        raise LLMNotConfiguredError(f"backend/.env mein set kar: {', '.join(missing)}")
    return ChatGoogleGenerativeAI(
        model=LC_MODEL,
        api_key=GEMINI_API_KEY,
        max_retries=LLM_MAX_RETRIES,
        timeout=LLM_TIMEOUT_SECONDS,
    )
