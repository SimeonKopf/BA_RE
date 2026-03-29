"""Simulated Expert Agent — Schicht 2, nur Modus 2 (Batch-Evaluation).

LLM-basierter simulierter Stakeholder mit kontrolliertem Profil:
- Explizite Requirements werden aktiv genannt
- Implizite Annahmen werden NUR bei CF-Fragen preisgegeben

Etabliert durch MT-Bench, G-Eval, DialogEval (Designentscheidung 2).
"""

import logging

from src.core.prompts import (
    SIMULATED_EXPERT_SYSTEM_TEMPLATE,
    SIMULATED_EXPERT_USER_TEMPLATE,
)
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class SimulatedExpertAgent:
    def __init__(self, llm_client: LLMClient, scenario: dict):
        self.llm = llm_client
        self.scenario = scenario
        self.system_prompt = SIMULATED_EXPERT_SYSTEM_TEMPLATE.format(
            role=scenario["role"],
            scenario_description=scenario["description"],
            explicit_requirements=self._format_list(scenario["explicit_requirements"]),
            implicit_assumptions=self._format_list(scenario["implicit_assumptions"]),
        )
        self.conversation_history: list[str] = []

    def respond(self, question: str) -> str:
        self.conversation_history.append(f"Interviewer: {question}")

        user_prompt = SIMULATED_EXPERT_USER_TEMPLATE.format(
            conversation_history="\n".join(self.conversation_history),
            current_question=question,
        )

        response = self.llm.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
        )

        self.conversation_history.append(f"Stakeholder: {response}")
        logger.info("Simulated Expert response: %s", response[:100])
        return response

    def get_opening_statement(self) -> str:
        return self.scenario["opening_statement"]

    @staticmethod
    def _format_list(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)
