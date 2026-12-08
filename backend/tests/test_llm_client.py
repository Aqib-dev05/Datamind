"""LangChain wiring tests. Koi network nahi lagta."""
import pytest
from langchain_google_genai import ChatGoogleGenerativeAI

from app.llm import client
from app.schemas import QuestionList


def test_missing_env_raises_clear_error(monkeypatch):
    monkeypatch.setattr(client, "GEMINI_API_KEY", "")
    monkeypatch.setattr(client, "LC_MODEL", "")
    with pytest.raises(client.LLMNotConfiguredError) as e:
        client.get_llm()
    assert "GEMINI_API_KEY" in str(e.value) and "LC_MODEL" in str(e.value)


def test_model_name_comes_from_env(monkeypatch):
    monkeypatch.setattr(client, "GEMINI_API_KEY", "dummy")
    monkeypatch.setattr(client, "LC_MODEL", "my-test-model")
    llm = client.get_llm()
    assert llm.model.endswith("my-test-model")


def test_structured_output_builds_without_network(monkeypatch):
    """Pydantic schema (Literal/Optional) asli ChatGoogleGenerativeAI ke saath bina error ke bante hain."""
    monkeypatch.setattr(client, "GEMINI_API_KEY", "dummy")
    monkeypatch.setattr(client, "LC_MODEL", "gemini-3.5-flash-lite")
    assert isinstance(client.get_llm(), ChatGoogleGenerativeAI)
    assert client.get_llm().with_structured_output(QuestionList) is not None
