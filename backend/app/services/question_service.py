"""Cleaning questions: pehle Gemini (LangChain chain), fail ho to rule-based fallback."""
import json
import logging
from typing import Any, Dict, List

from app.llm.chains import get_questions_chain

logger = logging.getLogger(__name__)

MAX_QUESTIONS = 12


async def generate_questions(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Gemini se questions lo. Kuch bhi galat ho (key nahi, quota, bad output) to fallback."""
    try:
        chain = get_questions_chain()
        result = await chain.ainvoke({"file_analysis": json.dumps(analysis, indent=2, default=str)})
        # result ek QuestionList (Pydantic) hai. Dict mein badal ke frontend ko do.
        questions = [q.model_dump() for q in result.questions][:MAX_QUESTIONS]
        if not questions:
            raise ValueError("Gemini ne 0 questions diye")
        return questions
    except Exception as e:
        logger.warning("Question generation fail, fallback use ho raha hai: %s", e)
        return get_fallback_questions(analysis)


# ── Fallback Questions ───────────────────────────────────────────────────────
def get_fallback_questions(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    questions = []
    q_num = 1
 
    # Duplicates
    if analysis["duplicate_rows"] > 0:
        questions.append({
            "id": f"q{q_num}", "question": f"Found {analysis['duplicate_rows']} duplicate rows. What should we do?",
            "type": "radio", "column": None,
            "options": [
                {"id": "o1", "label": "Remove all duplicates", "value": "remove_duplicates"},
                {"id": "o2", "label": "Keep duplicates as-is", "value": "keep"},
            ]
        })
        q_num += 1
 
    # Missing values — per column
    for col in analysis["columns"]:
        if col["missing_count"] > 0:
            if col["type_category"] == "numeric":
                options = [
                    {"id": "o1", "label": "Fill with mean", "value": "fill_mean"},
                    {"id": "o2", "label": "Fill with median", "value": "fill_median"},
                    {"id": "o3", "label": "Fill with 0", "value": "fill_zero"},
                    {"id": "o4", "label": "Remove rows with missing values", "value": "drop_rows"},
                ]
            else:
                options = [
                    {"id": "o1", "label": "Fill with 'Unknown'", "value": "fill_unknown"},
                    {"id": "o2", "label": "Fill with most frequent value", "value": "fill_mode"},
                    {"id": "o3", "label": "Remove rows with missing values", "value": "drop_rows"},
                    {"id": "o4", "label": "Keep as-is", "value": "keep"},
                ]
            questions.append({
                "id": f"q{q_num}",
                "question": f"Column '{col['name']}' has {col['missing_count']} missing values. How to handle?",
                "type": "radio", "column": col["name"], "options": options
            })
            q_num += 1
 
    # Outliers — per numeric column
    for col in analysis["columns"]:
        if col.get("outlier_count", 0) > 0:
            questions.append({
                "id": f"q{q_num}",
                "question": f"Column '{col['name']}' has {col['outlier_count']} outlier(s). How to handle?",
                "type": "radio", "column": col["name"],
                "options": [
                    {"id": "o1", "label": "Cap outliers to IQR bounds", "value": "cap_outliers"},
                    {"id": "o2", "label": "Remove rows with outliers", "value": "remove_outliers"},
                    {"id": "o3", "label": "Keep outliers as-is", "value": "keep"},
                ]
            })
            q_num += 1
 
    # Date format — per date column
    for col in analysis["columns"]:
        if col["type_category"] == "date":
            questions.append({
                "id": f"q{q_num}",
                "question": f"Column '{col['name']}' has mixed date formats. Standardize to?",
                "type": "radio", "column": col["name"],
                "options": [
                    {"id": "o1", "label": "YYYY-MM-DD (e.g., 2024-01-15)", "value": "yyyy-mm-dd"},
                    {"id": "o2", "label": "DD/MM/YYYY (e.g., 15/01/2024)", "value": "dd/mm/yyyy"},
                    {"id": "o3", "label": "Keep existing formats", "value": "keep"},
                ]
            })
            q_num += 1
 
    # Text casing — per text column separately
    for col in analysis["columns"]:
        if col["type_category"] == "text":
            questions.append({
                "id": f"q{q_num}",
                "question": f"Column '{col['name']}' has inconsistent casing (e.g., {', '.join(col['sample_values'][:2])}). Standardize to?",
                "type": "radio", "column": col["name"],
                "options": [
                    {"id": "o1", "label": "Title Case (e.g., Ahmed Khan)", "value": "title_case"},
                    {"id": "o2", "label": "UPPER CASE", "value": "upper_case"},
                    {"id": "o3", "label": "lower case", "value": "lower_case"},
                    {"id": "o4", "label": "Keep existing casing", "value": "keep"},
                ]
            })
            q_num += 1
 
    return questions
