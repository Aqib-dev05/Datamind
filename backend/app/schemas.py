"""Pydantic models.

Question / QuestionOption sirf API response nahi hain, yeh LangChain ka
`with_structured_output()` schema bhi hain. Isliye `value` ko Literal rakha hai:
Gemini in ke ilawa koi action de hi nahi sakta (cleaning_service ko sirf yehi samajh aate hain).
"""
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

# Wohi values jo cleaning_service.process_dataframe() handle karta hai
CleaningAction = Literal[
    "remove_duplicates",
    "fill_mean", "fill_median", "fill_mode", "fill_unknown", "fill_zero", "drop_rows",
    "remove_outliers", "cap_outliers",
    "yyyy-mm-dd", "dd/mm/yyyy",
    "title_case", "upper_case", "lower_case",
    "keep",
]


# ── LLM output (structured output) + API response ────────────────────────────
class QuestionOption(BaseModel):
    id: str = Field(description="Option id, jaise o1, o2")
    label: str = Field(description="User ko dikhne wala text")
    value: CleaningAction = Field(description="Is option ka cleaning action")


class Question(BaseModel):
    id: str = Field(description="Question id, jaise q1, q2")
    question: str = Field(description="Sawal ka text, exact column name ke saath")
    type: Literal["radio", "checkbox", "text"] = "radio"
    column: Optional[str] = Field(default=None, description="Exact column name (duplicates ke liye null)")
    options: Optional[List[QuestionOption]] = None


class QuestionList(BaseModel):
    """Gemini se aane wala poora jawab. Root pe list ki jagah wrapper object safe rehta hai."""
    questions: List[Question]


# ── API request / response ───────────────────────────────────────────────────
class UploadResponse(BaseModel):
    file_id: str
    filename: str
    rows: int
    columns: int
    preview: List[Dict[str, Any]]
    column_info: List[Dict[str, Any]]


class QuestionsResponse(BaseModel):
    file_id: str
    questions: List[Question]


class UserAnswers(BaseModel):
    file_id: str
    answers: Dict[str, Any]  # question_id -> selected value(s)
    output_format: Literal["csv", "xlsx"]


class ProcessResponse(BaseModel):
    success: bool
    message: str
    download_url: str
    summary: str
    stats: Dict[str, Any]
