"""Counterfactual Generator — Schicht 3, Komponente 2.

Kombiniert Annahmen-Detektion und Fragen-Generierung in einem Schritt
(Designentscheidung 2: Single-Prompt statt Detector + Generator).
Erfuellt AF1 (CF-Frage generieren) und AF4 (dialogische Formulierung).
"""

import logging

from src.core.prompts import CPM_SYSTEM_PROMPT, CPM_USER_TEMPLATE
from src.core.context_memory import ContextMemoryManager
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)

FALLBACK_TOKEN = "FALLBACK"


class CounterfactualGenerator:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def generate(self, memory: ContextMemoryManager) -> str | None:
        """Generiert einen CF-Fragen-Kandidaten.

        Returns:
            Die CF-Frage als String, oder None wenn das LLM FALLBACK ausgibt.
        """
        user_prompt = CPM_USER_TEMPLATE.format(
            conversation_history=memory.get_conversation_history(),
            asked_questions=memory.get_asked_questions(),
            last_statement=memory.get_last_statement(),
        )

        response = self.llm.generate(
            system_prompt=CPM_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        logger.info("CF-Generator raw output: %s", response)

        if FALLBACK_TOKEN in response.upper():
            logger.info("CF-Generator signaled FALLBACK")
            return None

        return response
