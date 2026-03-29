"""Interview-Agent — Schicht 2.

Orchestriert den Dialog: empfaengt Stakeholder-Aussagen, ruft das CPM auf,
gibt CF-Probe oder Standard-Follow-up aus.
Wird sowohl von Modus 1 (Chat-UI) als auch Modus 2 (Batch) genutzt.
"""

import logging
from dataclasses import dataclass

from src.core.context_memory import ContextMemoryManager
from src.core.counterfactual_generator import CounterfactualGenerator
from src.core.quality_filter import QualityFilter, FilterResult
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


@dataclass
class TurnResult:
    question: str
    is_counterfactual: bool
    filter_result: FilterResult | None


class InterviewAgent:
    def __init__(self, llm_client: LLMClient):
        self.memory = ContextMemoryManager()
        self.cf_generator = CounterfactualGenerator(llm_client)
        self.quality_filter = QualityFilter(llm_client)

    def process_statement(self, statement: str) -> TurnResult:
        """Verarbeitet eine Stakeholder-Aussage und gibt die naechste Frage zurueck.

        Ablauf (siehe Sequenzdiagramm Kapitel 4):
        1. Context Memory updaten
        2. CF-Kandidat generieren
        3. Quality Filter pruefen
        4. Bei PASS: CF-Probe ausgeben. Bei FAIL: Standard-Follow-up.
        """
        self.memory.add_stakeholder_statement(statement)

        # Schritt 2: CF-Kandidat generieren
        candidate = self.cf_generator.generate(self.memory)

        if candidate is None:
            # Generator hat FALLBACK signalisiert
            logger.info("Turn %d: Generator FALLBACK", self.memory.turn_count)
            fallback = self.quality_filter.generate_fallback(self.memory)
            self.memory.add_interviewer_question(fallback)
            return TurnResult(
                question=fallback,
                is_counterfactual=False,
                filter_result=None,
            )

        # Schritt 3: Quality Filter
        filter_result = self.quality_filter.evaluate(candidate, self.memory)

        if filter_result.passed:
            logger.info("Turn %d: CF-Probe PASS", self.memory.turn_count)
            self.memory.add_interviewer_question(candidate)
            return TurnResult(
                question=candidate,
                is_counterfactual=True,
                filter_result=filter_result,
            )
        else:
            logger.info(
                "Turn %d: CF-Probe FAIL (%s), using fallback",
                self.memory.turn_count,
                filter_result.to_dict(),
            )
            fallback = self.quality_filter.generate_fallback(self.memory)
            self.memory.add_interviewer_question(fallback)
            return TurnResult(
                question=fallback,
                is_counterfactual=False,
                filter_result=filter_result,
            )

    def get_opening_question(self) -> str:
        return (
            "Vielen Dank, dass Sie sich Zeit fuer dieses Interview nehmen. "
            "Koennten Sie mir bitte beschreiben, welches System oder welchen "
            "Prozess wir heute besprechen moechten?"
        )

    def reset(self) -> None:
        self.memory.reset()
