from typing import Dict

from ..core.config import settings


def summarize_case(payload: Dict) -> str:
    if not settings.llm_summaries_enabled:
        return "LLM summaries disabled"
    return (
        "Summary: High-risk alert with elevated amount and device mismatch. "
        "Recommend step-up verification and account freeze review."
    )
