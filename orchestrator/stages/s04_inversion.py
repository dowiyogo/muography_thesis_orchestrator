"""Stage 04: translate FUENTES inversion output to reconstruction artifact."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from orchestrator.adapters.fuentes import run_inversion
from orchestrator.config import load_yaml
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--observables", type=Path, required=True)
    parser.add_argument("--F", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    validate(args.observables, "ObservablesArtifact")
    validate(args.F, "SystemMatrixArtifact")
    cfg = load_yaml(args.config)
    inv = cfg.get("inversion", {})
    LOGGER.info("Translating FUENTES inversion into %s", args.output)
    run_inversion(args.observables, args.F, inv.get("prior_path"), inv.get("lambda", inv.get("lambda_strategy")), args.output)
    validate(args.output, "ReconstructionArtifact")


if __name__ == "__main__":
    main()
