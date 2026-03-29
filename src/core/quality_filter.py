"""Question Quality Filter — Schicht 3, Komponente 3.

Prueft CF-Kandidaten auf Relevanz, Redundanz und Natuerlichkeit.
Bei FAIL: Fallback auf Standard-Follow-up (Designentscheidung 3).
Erfuellt NF4 (Robustheit).
"""

import json
import logging

from src.core.prompts import (
    QUALITY_FILTER_SYSTEM_PROMPT,
    QUALITY_FILTER_USER_TEMPLATE,
    BASELINE_SYSTEM_PROMPT,
    BASELINE_USER_TEMPLATE,
)
from src.core.context_memory import ContextMemoryManager
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class FilterResult:
    def __init__(self, relevant: bool, redundant: bool, natural: bool):
        self.relevant = relevant
        self.redundant = redundant
        self.natural = natural

    @property
    def passed(self) -> bool:
        return self.relevant and not self.redundant and self.natural

    def to_dict(self) -> dict:
        return {
            "relevant": self.relevant,
            "redundant": self.redundant,
            "natural": self.natural,
            "passed": self.passed,
        }


class QualityFilter:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def evaluate(self, candidate: str, memory: ContextMemoryManager) -> FilterResult:
        user_prompt = QUALITY_FILTER_USER_TEMPLATE.format(
            candidate_question=candidate,
            last_statement=memory.get_last_statement(),
            asked_questions=memory.get_asked_questions(),
        )

        raw = self.llm.generate(
            system_prompt=QUALITY_FILTER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        logger.info("Quality filter raw output: %s", raw)

        try:
            data = json.loads(raw)
            return FilterResult(
                relevant=bool(data.get("relevanz", False)),
                redundant=bool(data.get("redundanz", True)),
                natural=bool(data.get("natuerlichkeit", False)),
            )
        except (json.JSONDecodeError, KeyError):
            logger.warning("Quality filter JSON parse failed, defaulting to FAIL")
            return FilterResult(relevant=False, redundant=True, natural=False)

    def generate_fallback(self, memory: ContextMemoryManager) -> str:
        """Standard-Follow-up als Fallback (= LLMREI-Baseline-Verhalten)."""
        user_prompt = BASELINE_USER_TEMPLATE.format(
            conversation_history=memory.get_conversation_history(),
            asked_questions=memory.get_asked_questions(),
            last_statement=memory.get_last_statement(),
        )

        return self.llm.generate(
            system_prompt=BASELINE_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
