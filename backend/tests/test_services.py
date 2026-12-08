import pytest
from langchain_core.runnables import RunnableLambda

from app.schemas import Question, QuestionList, QuestionOption
from app.services import question_service, summary_service

ANALYSIS = {
    "total_rows": 5, "total_columns": 1, "duplicate_rows": 1, "total_missing": 0,
    "columns": [{"name": "city", "type_category": "text", "missing_count": 0,
                 "sample_values": ["Lahore", "karachi"]}],
}


async def test_generate_questions_uses_chain(monkeypatch):
    fake = RunnableLambda(lambda _: QuestionList(questions=[
        Question(id="q1", question="Dups?", column=None,
                 options=[QuestionOption(id="o1", label="Remove", value="remove_duplicates")])
    ]))
    monkeypatch.setattr(question_service, "get_questions_chain", lambda: fake)
    qs = await question_service.generate_questions(ANALYSIS)
    assert qs[0]["id"] == "q1" and qs[0]["options"][0]["value"] == "remove_duplicates"


async def test_generate_questions_falls_back_on_error(monkeypatch):
    def boom():
        raise RuntimeError("no key")
    monkeypatch.setattr(question_service, "get_questions_chain", boom)
    qs = await question_service.generate_questions(ANALYSIS)
    assert any("duplicate" in q["question"].lower() for q in qs)


async def test_generate_questions_falls_back_on_empty(monkeypatch):
    monkeypatch.setattr(question_service, "get_questions_chain",
                        lambda: RunnableLambda(lambda _: QuestionList(questions=[])))
    qs = await question_service.generate_questions(ANALYSIS)
    assert qs  # fallback ne questions diye


async def test_summary_uses_chain_and_falls_back(monkeypatch):
    monkeypatch.setattr(summary_service, "get_summary_chain",
                        lambda: RunnableLambda(lambda _: "  All clean!  "))
    assert await summary_service.generate_summary({"original_rows": 5}) == "All clean!"

    def boom():
        raise RuntimeError("quota")
    monkeypatch.setattr(summary_service, "get_summary_chain", boom)
    text = await summary_service.generate_summary({"original_rows": 5, "final_rows": 4})
    assert "Started with 5 rows" in text


def test_literal_blocks_invented_actions():
    with pytest.raises(Exception):
        QuestionOption(id="o1", label="x", value="drop_database")
