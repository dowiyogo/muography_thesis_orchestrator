"""Stage 06: assemble the consolidated thesis markdown report."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from orchestrator.contracts import (
    AcceptanceArtifact,
    ErrorPropagationArtifact,
    ObservablesArtifact,
    ReconstructionArtifact,
    SystemMatrixArtifact,
    ToleranceBudgetArtifact,
)
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def _rel(path: Path, base: Path) -> str:
    try:
        return str(path.relative_to(base.parent))
    except ValueError:
        return str(path)


def _infer_shape(size: int, metadata: dict[str, object]) -> tuple[int, int, int]:
    for key in ("grid_shape", "n_voxels"):
        value = metadata.get(key)
        if isinstance(value, list) and len(value) == 3 and int(np.prod(value)) == size:
            return tuple(int(x) for x in value)
    side = round(size ** (1.0 / 3.0))
    if side**3 == size:
        return (side, side, side)
    return (size, 1, 1)


def _anomaly_index(obs: ObservablesArtifact, size: int) -> int:
    outdir = Path(obs.metadata.get("fuentes_output_dir", ""))
    mask_path = outdir / "anomaly_mask_smoke.npy"
    if mask_path.exists():
        mask = np.load(mask_path).reshape(-1)
        hits = np.flatnonzero(mask)
        if hits.size:
            return int(hits[0])
    return size // 2


def _slice(arr: np.ndarray, shape: tuple[int, int, int], anomaly_idx: int) -> np.ndarray:
    volume = np.asarray(arr).reshape(shape)
    ix, _iy, _iz = np.unravel_index(anomaly_idx, shape)
    return volume[ix, :, :].T


def _save_sigma_panels(err: ErrorPropagationArtifact, shape: tuple[int, int, int], anomaly_idx: int, outdir: Path) -> Path:
    panels = [
        ("Poisson", err.sigma_rho_from_Poisson),
        ("D", err.sigma_rho_from_D),
        ("tilt", err.sigma_rho_from_tilt),
        ("xy", err.sigma_rho_from_xy),
        ("total", err.total),
    ]
    fig, axes = plt.subplots(1, 5, figsize=(15, 3.2), constrained_layout=True)
    vmax = max(float(np.nanmax(values)) for _name, values in panels) or 1.0
    for ax, (name, values) in zip(axes, panels):
        im = ax.imshow(_slice(values, shape, anomaly_idx), origin="lower", cmap="viridis", vmin=0.0, vmax=vmax)
        ax.set_title(f"sigma_rho_{name}")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.75, label="g/cm^3")
    path = outdir / "sigma_rho_decomposition_central_slice.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def _save_dominant_map(err: ErrorPropagationArtifact, shape: tuple[int, int, int], anomaly_idx: int, outdir: Path) -> Path:
    labels = ["Poisson", "D", "tilt", "xy"]
    data = err.dominant_source.reshape(shape)
    ix, _iy, _iz = np.unravel_index(anomaly_idx, shape)
    numeric = np.zeros(data[ix].T.shape, dtype=int)
    for idx, label in enumerate(labels):
        numeric[data[ix].T == label] = idx
    fig, ax = plt.subplots(figsize=(5, 4), constrained_layout=True)
    cmap = plt.get_cmap("tab10", len(labels))
    im = ax.imshow(numeric, origin="lower", cmap=cmap, vmin=-0.5, vmax=len(labels) - 0.5)
    ax.set_title("Dominant noise source")
    ax.set_xticks([])
    ax.set_yticks([])
    cbar = fig.colorbar(im, ax=ax, ticks=range(len(labels)))
    cbar.ax.set_yticklabels(labels)
    path = outdir / "dominant_noise_source_central_slice.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def _variance_table(err: ErrorPropagationArtifact, anomaly_idx: int) -> dict[str, float]:
    variances = {
        "Poisson": float(err.sigma_rho_from_Poisson[anomaly_idx] ** 2),
        "sigma_D": float(err.sigma_rho_from_D[anomaly_idx] ** 2),
        "sigma_tilt": float(err.sigma_rho_from_tilt[anomaly_idx] ** 2),
        "sigma_xy": float(err.sigma_rho_from_xy[anomaly_idx] ** 2),
    }
    total = max(sum(variances.values()), 1e-30)
    return {key: 100.0 * value / total for key, value in variances.items()}


def _load_recovery_metrics(outdir: Path) -> dict[str, float] | None:
    path = outdir / "recovery_metrics.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--acceptance", type=Path, required=True)
    parser.add_argument("--tolerance", type=Path, required=True)
    parser.add_argument("--F", type=Path, required=True)
    parser.add_argument("--observables", type=Path, required=True)
    parser.add_argument("--reconstruction", type=Path, required=True)
    parser.add_argument("--errors", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    for path, schema in ((args.acceptance, "AcceptanceArtifact"), (args.tolerance, "ToleranceBudgetArtifact"), (args.F, "SystemMatrixArtifact"), (args.observables, "ObservablesArtifact"), (args.reconstruction, "ReconstructionArtifact"), (args.errors, "ErrorPropagationArtifact")):
        validate(path, schema)
    acc = AcceptanceArtifact.from_npz(args.acceptance)
    tol = ToleranceBudgetArtifact.from_npz(args.tolerance)
    F = SystemMatrixArtifact.from_npz(args.F)
    obs = ObservablesArtifact.from_npz(args.observables)
    reco = ReconstructionArtifact.from_npz(args.reconstruction)
    err = ErrorPropagationArtifact.from_npz(args.errors)
    out = args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    fig = Path(obs.metadata.get("fuentes_output_dir", "")) / "true_vs_reco_smoke.png"
    shape = _infer_shape(err.total.size, reco.metadata | obs.metadata)
    anomaly_idx = _anomaly_index(obs, err.total.size)
    sigma_fig = _save_sigma_panels(err, shape, anomaly_idx, out.parent)
    dominant_fig = _save_dominant_map(err, shape, anomaly_idx, out.parent)
    variance_pct = _variance_table(err, anomaly_idx)
    recovery = _load_recovery_metrics(out.parent)
    dominant, count = np.unique(err.dominant_source, return_counts=True)
    dominant_table = dict(zip(dominant.tolist(), count.tolist()))
    dominant_source = max(dominant_table, key=dominant_table.get) if dominant_table else "unknown"
    lines = [
        "# Consolidated Muography Thesis Report",
        "",
        "This report assembles detector characterization, tolerance propagation, forward modeling, FUENTES inversion, and density-space error propagation without modifying either upstream pipeline.",
        "",
        "## Artifact Summary",
        "",
        "| Product | Source | Shape / size | Units |",
        "| --- | --- | --- | --- |",
        f"| Acceptance T | characterization Phase A | {acc.T.shape} | dimensionless |",
        f"| Solid angle omega | characterization Phase A | {acc.omega.shape} | sr |",
        f"| Tolerance sigma_Omega | characterization Phase B | {tol.sigma_Omega.shape} | sr |",
        f"| Sparse F | characterization Phase C-1 DDA | {F.F.shape}, nnz={F.F.nnz} | cm |",
        f"| Observed opacity | FUENTES forward smoke pipeline | {obs.gamma_obs.shape} | g/cm^2 |",
        f"| Reconstructed density | FUENTES inversion | {reco.rho_hat.shape} | g/cm^3 |",
        f"| Density uncertainty | bridge stage | {err.total.shape} | g/cm^3 |",
        "",
        "## Default Scenario Error Comment",
        "",
        f"In the default scenario, the dominant sigma_rho contribution is `{dominant_source}` for {dominant_table.get(dominant_source, 0)} voxels. Mean contributions are Poisson={np.mean(err.sigma_rho_from_Poisson):.4g}, D={np.mean(err.sigma_rho_from_D):.4g}, tilt={np.mean(err.sigma_rho_from_tilt):.4g}, xy={np.mean(err.sigma_rho_from_xy):.4g} g/cm^3; under the stage-05 linearization this means `{dominant_source}` sets the practical uncertainty floor.",
        "",
        "## Sigma_Rho Decomposition",
        "",
        f"![Five-panel sigma_rho decomposition]({_rel(sigma_fig, out)})",
        "",
        f"![Dominant noise source map]({_rel(dominant_fig, out)})",
        "",
        "At the anomaly voxel, the variance decomposition is:",
        "",
        "| Component | Percent of total variance |",
        "| --- | ---: |",
        *(f"| {key} | {value:.2f}% |" for key, value in variance_pct.items()),
        f"| tolerance_total | {sum(value for key, value in variance_pct.items() if key != 'Poisson'):.2f}% |",
        "",
        "## Recovery Coverage",
        "",
        (
            f"Mean coverage: {recovery.get('coverage_1sigma', float('nan')):.3f} at 1 sigma; worst-case coverage: {recovery.get('coverage_2sigma', float('nan')):.3f} at 2 sigma."
            if recovery
            else "Recovery metrics were not present for this run."
        ),
        "",
        "## Embedded Figures",
        "",
    ]
    lines.append(f"![FUENTES true vs reconstructed density]({_rel(fig, out)})" if fig.exists() else "_FUENTES figure not found for this run._")
    lines.extend(["", "## Maintenance Surface", "", "- characterization `DetectorGeometry`, `forward.trajectories.fast_pair_kinematics`, `solid_angle.omega_analytical`, `tolerances.error_budget.jacobian_matrix`, `forward.voxel_grid.VoxelGrid`, and `forward.system_matrix.build_F` signatures remain compatible.", "- FUENTES `scripts/muographers2026_run_smoke_test.py` keeps its CLI options and output filenames.", "- FUENTES smoke densities remain kg/m^3 so the adapter converts to g/cm^3.", "- FUENTES output metadata JSON files keep `lambda_prior` and `fuentes_output_dir` semantics."])
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    LOGGER.info("Wrote %s", out)


if __name__ == "__main__":
    main()
