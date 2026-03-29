"""Batch-Evaluation Einstiegspunkt (Modus 2).

Startet die automatisierte Evaluation:
10 Szenarien x 5 Seeds x 2 Conditions = 100 simulierte Interviews.

Usage:
    python run_evaluation.py
    python run_evaluation.py --config path/to/config.yaml
"""

import argparse
import logging
import sys

from src.utils.config_loader import load_config
from src.evaluation.batch_runner import run_batch_evaluation

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("evaluation.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="CPS Batch-Evaluation: Treatment vs. Baseline"
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Pfad zur config.yaml (Standard: ./config.yaml)",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    logger.info("Konfiguration geladen. Starte Batch-Evaluation...")
    logger.info(
        "Szenarien-Verzeichnis: %s", config["evaluation"]["scenarios_dir"]
    )
    logger.info("Seeds: %s", config["evaluation"]["seeds"])
    logger.info("Max Turns pro Interview: %d", config["evaluation"]["max_turns_per_interview"])

    result_files = run_batch_evaluation(config)

    logger.info("=" * 60)
    logger.info("Evaluation abgeschlossen.")
    logger.info("Anzahl Interviews: %d", len(result_files))
    logger.info("Ergebnisse in: %s", config["evaluation"]["output_dir"])
    for f in result_files:
        logger.info("  %s", f)


if __name__ == "__main__":
    main()
