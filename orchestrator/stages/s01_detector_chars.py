"""Stage 01: detector characterization acceptance artifact."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from orchestrator.adapters.characterization import run_phase_A
from orchestrator.config import load_yaml
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    cfg = load_yaml(args.config)
    paths = load_yaml(args.paths)
    geometry = dict(cfg["geometry"]) | {"characterization_path": paths["characterization_path"]}
    LOGGER.info("Running Phase A characterization into %s", args.output)
    run_phase_A(geometry, args.output)
    validate(args.output, "AcceptanceArtifact")


if __name__ == "__main__":
    main()
