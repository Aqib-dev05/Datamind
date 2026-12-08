"""LCEL chains: prompt | model | parser.

`|` ka matlab hai: pehle ka output agle ka input. Bas yehi LangChain ka core idea hai.
Chains lazy bante hain (pehli call pe), taake bina API key ke bhi app import ho sake.
"""
from functools import lru_cache

from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import Runnable

from app.llm.client import get_llm
from app.llm.prompts import QUESTIONS_PROMPT, SUMMARY_PROMPT
from app.schemas import QuestionList


@lru_cache(maxsize=1)
def get_questions_chain() -> Runnable:
    """{"file_analysis": str} -> QuestionList (Pydantic object, regex/json.loads ki zaroorat nahi)."""
    llm = get_llm().with_structured_output(QuestionList)
    return QUESTIONS_PROMPT | llm


@lru_cache(maxsize=1)
def get_summary_chain() -> Runnable:
    """{"stats": str} -> str"""
    return SUMMARY_PROMPT | get_llm() | StrOutputParser()
