"""End-to-end API test (LLM ke bina: key nahi => rule-based fallback chalta hai)."""
import pytest

from app.config import GEMINI_API_KEY, LC_MODEL


@pytest.fixture(autouse=True)
def no_llm(monkeypatch):
    """Test mein asli Gemini call nahi: chains error de, to services fallback pe jati hain."""
    def boom():
        raise RuntimeError("LLM disabled in tests")
    monkeypatch.setattr("app.services.question_service.get_questions_chain", boom)
    monkeypatch.setattr("app.services.summary_service.get_summary_chain", boom)


def test_full_flow(client, csv_file):
    up = client.post("/upload", files=csv_file).json()
    fid = up["file_id"]
    assert up["rows"] == 5 and up["duplicate_rows"] == 1

    qs = client.get(f"/questions/{fid}").json()["questions"]
    assert qs, "fallback questions aaye"

    # har question ka pehla option chun lo
    answers = {q["id"]: q["options"][0]["value"] for q in qs}
    res = client.post("/process", json={"file_id": fid, "answers": answers, "output_format": "csv"}).json()
    assert res["success"] and res["summary"]

    dl = client.get(res["download_url"])
    assert dl.status_code == 200 and dl.headers["content-type"].startswith("text/csv")


def test_xlsx_output(client, csv_file):
    fid = client.post("/upload", files=csv_file).json()["file_id"]
    res = client.post("/process", json={"file_id": fid, "answers": {}, "output_format": "xlsx"}).json()
    assert client.get(res["download_url"]).status_code == 200


def test_invalid_extension_rejected(client):
    r = client.post("/upload", files={"file": ("x.txt", b"hi", "text/plain")})
    assert r.status_code == 400


def test_path_traversal_blocked(client):
    r = client.post("/process", json={"file_id": "../../etc/passwd", "answers": {}, "output_format": "csv"})
    assert r.status_code == 404
    assert client.get("/download/not-a-uuid/csv").status_code == 404
    assert client.post("/process", json={"file_id": "x", "answers": {}, "output_format": "exe"}).status_code == 422


@pytest.mark.skipif(not (GEMINI_API_KEY and LC_MODEL), reason="Live Gemini test: .env mein GEMINI_API_KEY + LC_MODEL ho tab chalega")
async def test_live_gemini_questions(monkeypatch):
    """OPTIONAL: asli Gemini call. `pytest -k live -s` se chala."""
    monkeypatch.undo()  # upar wala no_llm patch hata do
    from app.llm.chains import get_questions_chain
    from app.schemas import QuestionList
    import json
    analysis = {"total_rows": 5, "total_columns": 1, "duplicate_rows": 1, "total_missing": 0,
                "columns": [{"name": "city", "type_category": "text", "missing_count": 0,
                             "sample_values": ["Lahore", "karachi"]}]}
    out = await get_questions_chain().ainvoke({"file_analysis": json.dumps(analysis)})
    assert isinstance(out, QuestionList) and out.questions
