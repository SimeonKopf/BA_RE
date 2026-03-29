"""JSON-Logger fuer die Batch-Evaluation.

Loggt jeden Turn vollstaendig: Turn-ID, Input, Output, Filter-Ergebnis,
ob CF oder Fallback, und Assumption-Flag. Erfuellt NF3 (maschinenlesbar).
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)


class EvaluationLogger:
    def __init__(self, output_dir: str, scenario_id: str, condition: str, seed: int):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.metadata = {
            "scenario_id": scenario_id,
            "condition": condition,
            "seed": seed,
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        self.turns: list[dict] = []

    def log_turn(self, turn_id: int, stakeholder_input: str,
                 interviewer_output: str, is_counterfactual: bool,
                 filter_result: dict | None) -> None:
        entry = {
            "turn_id": turn_id,
            "stakeholder_input": stakeholder_input,
            "interviewer_output": interviewer_output,
            "is_counterfactual": is_counterfactual,
            "filter_result": filter_result,
        }
        self.turns.append(entry)
        logger.debug("Logged turn %d", turn_id)

    def save(self) -> Path:
        self.metadata["finished_at"] = datetime.now(timezone.utc).isoformat()
        self.metadata["total_turns"] = len(self.turns)

        record = {
            "metadata": self.metadata,
            "turns": self.turns,
        }

        filename = (
            f"{self.metadata['scenario_id']}_"
            f"{self.metadata['condition']}_"
            f"seed{self.metadata['seed']}.json"
        )
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)

        logger.info("Evaluation log saved: %s", filepath)
        return filepath
