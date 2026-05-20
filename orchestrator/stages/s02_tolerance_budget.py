"""Stage 02: tolerance propagation artifact from characterization."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from orchestrator.adapters.characterization import run_phase_B
from orchestrator.config import load_yaml
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--acceptance", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    validate(args.acceptance, "AcceptanceArtifact")
    cfg = load_yaml(args.config)
    paths = load_yaml(args.paths)
    geometry = dict(cfg["geometry"]) | {"characterization_path": paths["characterization_path"]}
    LOGGER.info("Running Phase B tolerance budget into %s", args.output)
    sigmas = dict(cfg.get("tolerance_sigmas", {}))
    if not sigmas:
        raw = dict(cfg.get("tolerances_1sigma", {}))
        sigmas = {
            "D": float(raw.get("sigma_D_mm", 0.0)),
            "tilt_x": 1e-3 * float(raw.get("sigma_tilt_x_mrad", 0.0)),
            "tilt_y": 1e-3 * float(raw.get("sigma_tilt_y_mrad", 0.0)),
            "dx": float(raw.get("sigma_dx_mm", 0.0)),
            "dy": float(raw.get("sigma_dy_mm", 0.0)),
        }
    run_phase_B(geometry, sigmas, args.output)
    validate(args.output, "ToleranceBudgetArtifact")


if __name__ == "__main__":
    main()
