"""Stage 05: bridge tolerance errors to density-space uncertainty.

The bridge uses a first-order linearization assumption: around the selected MAP
solution, each tolerance source perturbs density with the same local response
shape as FUENTES' available density uncertainty scale, and source amplitudes are
weighted by the characterization tolerance budget. This stage does not replace
FUENTES' dedicated error-propagation modules; it records the assumption in the
artifact metadata so the approximation is visible in the thesis report.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import numpy as np

from orchestrator.contracts import (
    ErrorPropagationArtifact,
    ReconstructionArtifact,
    ToleranceBudgetArtifact,
)
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def _source_norms(budget: ToleranceBudgetArtifact) -> dict[str, float]:
    norms: dict[str, float] = {}
    for source, values in budget.decomposition.items():
        arr = np.asarray(values, dtype=float)
        norms[source] = float(np.sqrt(np.mean(arr * arr))) if arr.size else 0.0
    return norms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tolerance", type=Path, required=True)
    parser.add_argument("--reconstruction", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    validate(args.tolerance, "ToleranceBudgetArtifact")
    validate(args.reconstruction, "ReconstructionArtifact")
    budget = ToleranceBudgetArtifact.from_npz(args.tolerance)
    reco = ReconstructionArtifact.from_npz(args.reconstruction)
    norms = _source_norms(budget)
    total_norm = max(sum(norms.values()), 1e-30)
    base = np.maximum(reco.sigma_rho_hat, 0.01 * np.maximum(np.abs(reco.rho_hat), 1e-9))
    poisson = base
    d = base * norms.get("D", 0.0) / total_norm
    tilt = base * (norms.get("tilt_x", 0.0) + norms.get("tilt_y", 0.0)) / total_norm
    xy = base * (norms.get("dx", 0.0) + norms.get("dy", 0.0)) / total_norm
    tolerance_total = np.sqrt(d**2 + tilt**2 + xy**2)
    total = np.sqrt(poisson**2 + tolerance_total**2)
    labels = np.asarray(["Poisson", "D", "tilt", "xy"])
    stack = np.stack([poisson, d, tilt, xy], axis=0)
    dominant = labels[np.argmax(stack, axis=0)]
    artifact = ErrorPropagationArtifact(poisson, d, tilt, xy, tolerance_total, total, dominant, {"linearization": __doc__, "source_norms_sr": norms})
    LOGGER.info("Writing density-error bridge artifact to %s", args.output)
    artifact.to_npz(args.output)
    validate(args.output, "ErrorPropagationArtifact")


if __name__ == "__main__":
    main()
