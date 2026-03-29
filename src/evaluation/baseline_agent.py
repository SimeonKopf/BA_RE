"""LLMREI-Baseline Agent fuer die Evaluation.

Implementiert die Baseline-Condition: Least-to-Most Prompting mit
Standard-Follow-up-Fragen (kein Counterfactual Probing).
"""

import logging

from src.core.context_memory import ContextMemoryManager
from src.core.prompts import BASELINE_SYSTEM_PROMPT, BASELINE_USER_TEMPLATE
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class BaselineAgent:
    def __init__(self, llm_client: LLMClient):
        self.memory = ContextMemoryManager()
        self.llm = llm_client

    def process_statement(self, statement: str) -> str:
        self.memory.add_stakeholder_statement(statement)

        user_prompt = BASELINE_USER_TEMPLATE.format(
            conversation_history=self.memory.get_conversation_history(),
            asked_questions=self.memory.get_asked_questions(),
            last_statement=statement,
        )

        question = self.llm.generate(
            system_prompt=BASELINE_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        self.memory.add_interviewer_question(question)
        logger.info("Baseline question: %s", question[:100])
        return question

    def get_opening_question(self) -> str:
        return (
            "Vielen Dank, dass Sie sich Zeit fuer dieses Interview nehmen. "
            "Koennten Sie mir bitte beschreiben, welches System oder welchen "
            "Prozess wir heute besprechen moechten?"
        )

    def reset(self) -> None:
        self.memory.reset()
