"""Batch-Runner — Modus 2: Automatisierte Evaluation.

Iteriert ueber Szenarien x Seeds x Conditions (Treatment vs. Baseline).
Fuehrt n=100 simulierte Interviews durch und loggt alle Turns als JSON.
Erfuellt AF7 (Batch-Evaluationsmodus).
"""

import json
import logging
from pathlib import Path

from src.agents.interview_agent import InterviewAgent
from src.agents.simulated_expert import SimulatedExpertAgent
from src.evaluation.baseline_agent import BaselineAgent
from src.evaluation.logger import EvaluationLogger
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


def load_scenarios(scenarios_dir: str) -> list[dict]:
    scenario_files = sorted(Path(scenarios_dir).glob("*.json"))
    scenarios = []
    for f in scenario_files:
        with open(f, "r", encoding="utf-8") as fh:
            scenarios.append(json.load(fh))
    logger.info("Loaded %d scenarios from %s", len(scenarios), scenarios_dir)
    return scenarios


def run_single_interview(
    interview_agent,
    expert: SimulatedExpertAgent,
    eval_logger: EvaluationLogger,
    max_turns: int,
    is_treatment: bool,
) -> None:
    """Fuehrt ein einzelnes simuliertes Interview durch."""
    # Eroeffnung
    opening = expert.get_opening_statement()
    turn_id = 0

    if is_treatment:
        result = interview_agent.process_statement(opening)
        question = result.question
        is_cf = result.is_counterfactual
        filter_dict = result.filter_result.to_dict() if result.filter_result else None
    else:
        question = interview_agent.process_statement(opening)
        is_cf = False
        filter_dict = None

    eval_logger.log_turn(
        turn_id=turn_id,
        stakeholder_input=opening,
        interviewer_output=question,
        is_counterfactual=is_cf,
        filter_result=filter_dict,
    )

    # Interview-Schleife
    for turn_id in range(1, max_turns):
        response = expert.respond(question)

        if is_treatment:
            result = interview_agent.process_statement(response)
            question = result.question
            is_cf = result.is_counterfactual
            filter_dict = result.filter_result.to_dict() if result.filter_result else None
        else:
            question = interview_agent.process_statement(response)
            is_cf = False
            filter_dict = None

        eval_logger.log_turn(
            turn_id=turn_id,
            stakeholder_input=response,
            interviewer_output=question,
            is_counterfactual=is_cf,
            filter_result=filter_dict,
        )


def run_batch_evaluation(config: dict) -> list[Path]:
    """Fuehrt die vollstaendige Batch-Evaluation durch.

    10 Szenarien x 5 Seeds x 2 Conditions = 100 simulierte Interviews.
    """
    eval_config = config["evaluation"]
    scenarios = load_scenarios(eval_config["scenarios_dir"])
    seeds = eval_config["seeds"]
    max_turns = eval_config["max_turns_per_interview"]
    output_dir = eval_config["output_dir"]

    result_files = []

    for scenario in scenarios:
        scenario_id = scenario["id"]
        for seed in seeds:
            for condition in ["treatment", "baseline"]:
                logger.info(
                    "Running: scenario=%s, seed=%d, condition=%s",
                    scenario_id, seed, condition,
                )

                # LLM-Clients mit aktuellem Seed
                if condition == "treatment":
                    cpm_client = LLMClient(
                        model=config["cpm"]["model"],
                        temperature=config["cpm"]["temperature"],
                        top_p=config["cpm"]["top_p"],
                        max_tokens=config["cpm"]["max_tokens"],
                        seed=seed,
                    )
                    agent = InterviewAgent(cpm_client)
                else:
                    baseline_client = LLMClient(
                        model=config["baseline"]["model"],
                        temperature=config["baseline"]["temperature"],
                        top_p=config["baseline"]["top_p"],
                        max_tokens=config["baseline"]["max_tokens"],
                        seed=seed,
                    )
                    agent = BaselineAgent(baseline_client)

                expert_client = LLMClient(
                    model=config["simulated_expert"]["model"],
                    temperature=config["simulated_expert"]["temperature"],
                    top_p=config["simulated_expert"]["top_p"],
                    max_tokens=config["simulated_expert"]["max_tokens"],
                    seed=seed,
                )
                expert = SimulatedExpertAgent(expert_client, scenario)

                eval_logger = EvaluationLogger(
                    output_dir=output_dir,
                    scenario_id=scenario_id,
                    condition=condition,
                    seed=seed,
                )

                run_single_interview(
                    interview_agent=agent,
                    expert=expert,
                    eval_logger=eval_logger,
                    max_turns=max_turns,
                    is_treatment=(condition == "treatment"),
                )

                filepath = eval_logger.save()
                result_files.append(filepath)

    logger.info("Batch evaluation complete: %d interviews", len(result_files))
    return result_files
