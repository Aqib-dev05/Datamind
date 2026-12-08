"""Cleaning ke baad friendly summary: Gemini (LangChain chain), fail ho to template."""
import json
import logging
from typing import Any, Dict

from app.llm.chains import get_summary_chain

logger = logging.getLogger(__name__)


async def generate_summary(stats: Dict[str, Any]) -> str:
    try:
        chain = get_summary_chain()
        text = await chain.ainvoke({"stats": json.dumps(stats, default=str)})
        text = text.strip()
        if not text:
            raise ValueError("Gemini ne khali summary di")
        return text
    except Exception as e:
        logger.warning("Summary generation fail, template use ho raha hai: %s", e)
        return _fallback_summary(stats)


def _fallback_summary(stats: Dict[str, Any]) -> str:
    duplicates = stats.get("duplicates_removed", 0)
    missing = stats.get("missing_handled", {})
    cleaned = stats.get("columns_cleaned", [])
    return (
        f"Data cleaning complete! Started with {stats.get('original_rows')} rows, "
        f"ended with {stats.get('final_rows')} rows. "
        f"Removed {duplicates} duplicate row(s). "
        f"Handled missing values in {len(missing)} column(s). "
        f"{'Cleaned formatting in ' + str(len(cleaned)) + ' column(s). ' if cleaned else ''}"
        f"Your file is ready to download."
    )
