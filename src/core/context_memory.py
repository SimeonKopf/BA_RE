"""Context Memory Manager — Schicht 3, Komponente 1.

Verwaltet den Konversationskontext: bisherige Aussagen, gestellte Fragen,
und extrahierte Fakten. Erfuellt AF2 (Kontext beruecksichtigen) und
AF3 (keine redundanten Fragen).
"""

from dataclasses import dataclass, field


@dataclass
class Turn:
    turn_id: int
    role: str  # "stakeholder" oder "interviewer"
    content: str


class ContextMemoryManager:
    def __init__(self):
        self.turns: list[Turn] = []
        self.asked_questions: list[str] = []
        self._turn_counter = 0

    def add_stakeholder_statement(self, statement: str) -> None:
        self._turn_counter += 1
        self.turns.append(Turn(
            turn_id=self._turn_counter,
            role="stakeholder",
            content=statement,
        ))

    def add_interviewer_question(self, question: str) -> None:
        self._turn_counter += 1
        self.turns.append(Turn(
            turn_id=self._turn_counter,
            role="interviewer",
            content=question,
        ))
        self.asked_questions.append(question)

    def get_last_statement(self) -> str:
        for turn in reversed(self.turns):
            if turn.role == "stakeholder":
                return turn.content
        return ""

    def get_conversation_history(self) -> str:
        lines = []
        for turn in self.turns:
            prefix = "Stakeholder" if turn.role == "stakeholder" else "Interviewer"
            lines.append(f"{prefix}: {turn.content}")
        return "\n".join(lines)

    def get_asked_questions(self) -> str:
        if not self.asked_questions:
            return "(keine)"
        return "\n".join(f"- {q}" for q in self.asked_questions)

    def reset(self) -> None:
        self.turns.clear()
        self.asked_questions.clear()
        self._turn_counter = 0

    @property
    def turn_count(self) -> int:
        return self._turn_counter
