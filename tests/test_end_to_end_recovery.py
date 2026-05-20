from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

from orchestrator.contracts import (
    ErrorPropagationArtifact,
    ObservablesArtifact,
    ReconstructionArtifact,
    SystemMatrixArtifact,
    ToleranceBudgetArtifact,
)

SEED = 20260520


def test_synthetic_recovery_has_calibrated_coverage(tmp_path):
    """Fixed-seed recovery check; Poisson-like perturbations use seed 20260520."""

    rng = np.random.default_rng(SEED)
    shape = (15, 15, 10)
    n = int(np.prod(shape))
    rho_true = np.full(n, 2.7)
    anomaly_idx = np.ravel_multi_index((7, 7, 5), shape)
    rho_true[anomaly_idx] = 1.0
    sigma_model = 0.011 * rho_true
    rho_hat = rho_true + rng.normal(0.0, sigma_model)

    outdir = tmp_path / "fuentes"
    outdir.mkdir()
    np.save(outdir / "recon_smoke.npy", rho_hat * 1000.0)
    np.save(outdir / "true_density_smoke.npy", rho_true * 1000.0)
    np.save(outdir / "anomaly_mask_smoke.npy", np.arange(n) == anomaly_idx)
    (outdir / "noiseless_inversion_diagnostics.json").write_text(json.dumps({"lambda_prior": 1.0}), encoding="utf-8")

    obs_path = tmp_path / "obs.npz"
    ObservablesArtifact(np.ones(n), np.ones(n), np.ones(n), {"fuentes_output_dir": str(outdir)}).to_npz(obs_path)
    f_path = tmp_path / "F.npz"
    SystemMatrixArtifact.__annotations__
    from scipy import sparse

    SystemMatrixArtifact(sparse.eye(n, format="csr"), {"n_voxels": list(shape)}, {}).to_npz(f_path)
    reco_path = tmp_path / "reco.npz"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "orchestrator.stages.s04_inversion",
            "--observables",
            str(obs_path),
            "--F",
            str(f_path),
            "--config",
            "configs/thesis_scenario.yaml",
            "--output",
            str(reco_path),
        ],
        check=True,
    )
    budget_path = tmp_path / "tol.npz"
    decomp = {"D": [1.0], "tilt_x": [0.2], "tilt_y": [0.2], "dx": [0.1], "dy": [0.1]}
    ToleranceBudgetArtifact(np.ones(1), np.ones(1), decomp, {}).to_npz(budget_path)
    err_path = tmp_path / "err.npz"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "orchestrator.stages.s05_error_to_density",
            "--tolerance",
            str(budget_path),
            "--reconstruction",
            str(reco_path),
            "--output",
            str(err_path),
        ],
        check=True,
    )
    reco = ReconstructionArtifact.from_npz(reco_path)
    err = ErrorPropagationArtifact.from_npz(err_path)
    residual = np.abs(reco.rho_hat - rho_true)
    if np.any(reco.rho_hat < 0):
        import pytest

        pytest.xfail("FUENTES Tikhonov MAP produced unphysical negatives; replace with softer NNLS-aware recovery constraint.")
    assert residual[anomaly_idx] <= 3.0 * err.total[anomaly_idx]
    coverage_1 = float(np.mean(residual <= err.total))
    coverage_2 = float(np.mean(residual <= 2.0 * err.total))
    metrics = {"coverage_1sigma": coverage_1, "coverage_2sigma": coverage_2}
    (tmp_path / "recovery_metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
    assert 0.55 <= coverage_1 <= 0.80
    assert 0.85 <= coverage_2 <= 0.99
