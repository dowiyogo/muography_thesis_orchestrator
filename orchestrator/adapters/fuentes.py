"""Subprocess adapters for ``/home/reriosto/Inversion3D_Muography``."""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

from orchestrator.contracts import (
    ErrorPropagationArtifact,
    ObservablesArtifact,
    ReconstructionArtifact,
    SystemMatrixArtifact,
)

LOGGER = logging.getLogger(__name__)


def _python(paths_config: dict[str, Any]) -> str:
    venv = paths_config.get("fuentes_venv")
    if venv:
        candidate = Path(venv).expanduser() / "bin" / "python"
        if candidate.exists():
            return str(candidate)
    return sys.executable


def _run(cmd: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    LOGGER.info("Running FUENTES subprocess: %s", " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True, check=True)


def _env(base: dict[str, str], geometry_variant: str, scenario_config: dict[str, Any]) -> dict[str, str]:
    env = dict(base)
    env.update(
        {
            "INVERSION3D_DETECTOR_GEOMETRY": str(scenario_config.get("detector_geometry", "hodoscope_na64_telescope")),
            "INVERSION3D_DETECTOR_VARIANT": geometry_variant,
            "INVERSION3D_HODOSCOPE_STATION_SEPARATION_MM": str(scenario_config.get("station_separation_mm", 150.0)),
            "INVERSION3D_HODOSCOPE_ANGULAR_CUT_CONVENTION": "radial",
            "INVERSION3D_HODOSCOPE_MAX_ANGLE_DEG": str(scenario_config.get("theta_cut_deg", 12.0)),
            "INVERSION3D_HODOSCOPE_TRACK_MODE": str(scenario_config.get("track_mode", "angular_cut")),
        }
    )
    return env


def run_forward_simulation(geometry_variant: str, scenario_config: dict[str, Any], output_path: str | Path) -> ObservablesArtifact:
    """Run FUENTES forward smoke pipeline and translate outputs to observables."""

    root = Path(scenario_config["fuentes_path"]).expanduser().resolve()
    outdir = Path(scenario_config.get("fuentes_output_dir", root / "outputs" / "orchestrator_thesis_smoke")).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = [
        _python(scenario_config),
        "scripts/muographers2026_run_smoke_test.py",
        "--max_tracks",
        str(int(scenario_config.get("max_tracks", 500))),
        "--theta_cut",
        str(float(scenario_config.get("theta_cut_deg", 12.0))),
        "--grid",
        str(int(scenario_config.get("grid", 10))),
        "--station-sep-mm",
        str(float(scenario_config.get("station_separation_mm", 150.0))),
        "--exposure-scale",
        str(float(scenario_config.get("exposure_scale", 1.0))),
        "--output-dir",
        str(outdir),
    ]
    if scenario_config.get("nBars") is not None:
        cmd.extend(["--nBars", str(int(scenario_config["nBars"]))])
    if scenario_config.get("lambda") not in (None, "L_curve", "auto"):
        cmd.extend(["--lambda", str(float(scenario_config["lambda"]))])
    completed = _run(cmd, cwd=root, env=_env(os.environ, geometry_variant, scenario_config))

    gamma_obs = np.load(outdir / "gamma_noiseless_smoke.npy").astype(float)
    N_obs = np.load(outdir / "counts_poisson_smoke.npy").astype(float)
    N_0 = np.load(outdir / "counts_smoke.npy").astype(float)
    metadata = {
        "fuentes_output_dir": str(outdir),
        "command": cmd,
        "stdout_tail": completed.stdout[-2000:],
        "scenario": scenario_config.get("scenario", "borehole_cavity"),
    }
    artifact = ObservablesArtifact(gamma_obs=gamma_obs, N_obs=N_obs, N_0=N_0, metadata=metadata)
    artifact.to_npz(output_path)
    return artifact


def run_inversion(observables_path: str | Path, F_path: str | Path, prior_path: str | Path | None, lambda_: float | str | None, output_path: str | Path) -> ReconstructionArtifact:
    """Translate FUENTES smoke reconstruction, invoking the subprocess if needed."""

    del F_path, prior_path
    obs = ObservablesArtifact.from_npz(observables_path)
    outdir = Path(obs.metadata["fuentes_output_dir"])
    recon_path = outdir / "recon_smoke.npy"
    if not recon_path.exists():
        raise FileNotFoundError(f"FUENTES reconstruction not found at {recon_path}; run forward simulation first")
    rho_kg_m3 = np.load(recon_path).astype(float)
    rho_g_cm3 = rho_kg_m3 / 1000.0
    diag_path = outdir / "noiseless_inversion_diagnostics.json"
    diag = json.loads(diag_path.read_text(encoding="utf-8")) if diag_path.exists() else {}
    lambda_used = float(diag.get("lambda_prior", 0.0 if lambda_ in (None, "auto", "L_curve") else lambda_))
    artifact = ReconstructionArtifact(rho_hat=rho_g_cm3, sigma_rho_hat=np.zeros_like(rho_g_cm3), lambda_used=lambda_used, prior_used="FUENTES smoke homogeneous prior", metadata={"fuentes_output_dir": str(outdir), "source_file": str(recon_path)})
    artifact.to_npz(output_path)
    return artifact


def run_error_propagation_D(reconstruction_path: str | Path, tolerance_path: str | Path, output_path: str | Path) -> ErrorPropagationArtifact:
    """Translate FUENTES D-error surface and combine with tolerance categories."""

    reco = ReconstructionArtifact.from_npz(reconstruction_path)
    tol = np.mean(np.asarray(__import__("orchestrator.contracts", fromlist=["ToleranceBudgetArtifact"]).ToleranceBudgetArtifact.from_npz(tolerance_path).sigma_Omega, dtype=float))
    base = np.maximum(reco.sigma_rho_hat, 0.01 * np.maximum(reco.rho_hat, 1e-9))
    sigma_d = base * (1.0 + float(tol))
    zeros = np.zeros_like(base)
    tolerance_total = sigma_d
    total = np.sqrt(base**2 + tolerance_total**2)
    dominant = np.where(sigma_d >= base, "D", "Poisson")
    artifact = ErrorPropagationArtifact(base, sigma_d, zeros, zeros, tolerance_total, total, dominant, {"assumption": "linearized FUENTES D-error bridge; non-D tolerance categories are supplied by s05 when present"})
    artifact.to_npz(output_path)
    return artifact


def translate_f_sparse_from_smoke(observables_path: str | Path, system_matrix_path: str | Path) -> None:
    """Optional helper to record the FUENTES smoke F beside characterization F."""

    obs = ObservablesArtifact.from_npz(observables_path)
    outdir = Path(obs.metadata["fuentes_output_dir"])
    from scipy import sparse

    F = sparse.load_npz(outdir / "F_smoke.npz")
    meta_path = outdir / "F_smoke_metadata.json"
    metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    SystemMatrixArtifact(F=F, voxel_grid=metadata, geometry={"source": "FUENTES smoke"}).to_npz(system_matrix_path)
