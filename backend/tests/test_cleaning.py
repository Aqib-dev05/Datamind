import pandas as pd

from app.services.cleaning_service import parse_date_smart, process_dataframe


def test_date_fallback_parser_works_on_this_pandas():
    # "Jan 5th 2024" kisi fixed format mein nahi hai: purana infer_datetime_format wala code yahan NaT deta tha
    assert parse_date_smart("Jan 5th 2024") == pd.Timestamp("2024-01-05")


def test_process_dataframe_basic_flow():
    df = pd.DataFrame({
        "name": ["ali", "ali", "sara"], "age": [25, 25, None],
        "joined": ["2024-01-05", "2024-01-05", "05/02/2024"],
    })
    questions = [{"id": "q1", "column": None}, {"id": "q2", "column": "age"},
                 {"id": "q3", "column": "joined"}, {"id": "q4", "column": "name"}]
    answers = {"q1": "remove_duplicates", "q2": "fill_median", "q3": "yyyy-mm-dd", "q4": "title_case"}
    out, stats = process_dataframe(df, answers, questions)
    assert len(out) == 2 and stats["duplicates_removed"] == 1
    assert out["age"].isna().sum() == 0
    assert list(out["joined"]) == ["2024-01-05", "2024-02-05"]
    assert list(out["name"]) == ["Ali", "Sara"]
