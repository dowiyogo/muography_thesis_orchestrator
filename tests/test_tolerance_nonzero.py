from __future__ import annotations

import subprocess
import sys

import numpy as np

from orchestrator.contracts import (
    ErrorPropagationArtifact,
    ReconstructionArtifact,
    ToleranceBudgetArtifact,
)


def _write_reconstruction(path):
    rho = np.linspace(2.1, 2.9, 32)
    ReconstructionArtifact(rho, np.zeros_like(rho), 1.0, "synthetic", {}).to_npz(path)


def _write_budget(path, scale: float):
    shape = (4, 4)
    decomposition = {
        "D": (np.ones(shape) * 2.0e-6 * scale).tolist(),
        "tilt_x": (np.ones(shape) * 1.0e-6 * scale).tolist(),
        "tilt_y": (np.ones(shape) * 1.0e-6 * scale).tolist(),
        "dx": (np.ones(shape) * 5.0e-7 * scale).tolist(),
        "dy": (np.ones(shape) * 5.0e-7 * scale).tolist(),
    }
    sigma = np.sqrt(sum(np.asarray(v) ** 2 for v in decomposition.values()))
    ToleranceBudgetArtifact(sigma, sigma.copy(), decomposition, {"scale": scale}).to_npz(path)


def _run_s05(tolerance, reconstruction, output):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "orchestrator.stages.s05_error_to_density",
            "--tolerance",
            str(tolerance),
            "--reconstruction",
            str(reconstruction),
            "--output",
            str(output),
        ],
        check=True,
    )


def test_tolerance_total_is_nonzero_for_nominal_tolerances(tmp_path):
    reco = tmp_path / "reco.npz"
    tol = tmp_path / "tol.npz"
    out = tmp_path / "err.npz"
    _write_reconstruction(reco)
    _write_budget(tol, scale=1.0)
    _run_s05(tol, reco, out)
    err = ErrorPropagationArtifact.from_npz(out)
    assert float(np.mean(err.sigma_rho_tolerance_total)) > 1e-6


def test_tolerance_total_is_zero_when_all_tolerances_are_zero(tmp_path):
    reco = tmp_path / "reco.npz"
    tol = tmp_path / "tol.npz"
    out = tmp_path / "err.npz"
    _write_reconstruction(reco)
    _write_budget(tol, scale=0.0)
    _run_s05(tol, reco, out)
    err = ErrorPropagationArtifact.from_npz(out)
    assert np.all(err.sigma_rho_tolerance_total < 1e-12)
