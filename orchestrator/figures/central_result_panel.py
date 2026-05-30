"""Build the central-result presentation panel from existing artifacts.

The stacked-bar percentages are computed from the density-space error artifact
at the anomaly voxel. The right panel marks that voxel on the central
``sigma_rho_total`` slice. No physics model is evaluated here.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from orchestrator.contracts import (
    ErrorPropagationArtifact,
    ObservablesArtifact,
    ReconstructionArtifact,
)


def _infer_shape(size: int, metadata: dict[str, object]) -> tuple[int, int, int]:
    for key in ("grid_shape", "n_voxels"):
        value = metadata.get(key)
        if isinstance(value, list) and len(value) == 3 and int(np.prod(value)) == size:
            return tuple(int(x) for x in value)
    side = round(size ** (1.0 / 3.0))
    if side**3 == size:
        return (side, side, side)
    return (size, 1, 1)


def _anomaly_index(obs: ObservablesArtifact | None, size: int) -> int:
    if obs is not None:
        outdir = Path(obs.metadata.get("fuentes_output_dir", ""))
        mask_path = outdir / "anomaly_mask_smoke.npy"
        if mask_path.exists():
            mask = np.load(mask_path).reshape(-1)
            hits = np.flatnonzero(mask)
            if hits.size:
                return int(hits[0])
    return size // 2


def _variance_percentages(err: ErrorPropagationArtifact, anomaly_idx: int) -> dict[str, float]:
    variances = {
        "Poisson": float(err.sigma_rho_from_Poisson[anomaly_idx] ** 2),
        "sigma_D": float(err.sigma_rho_from_D[anomaly_idx] ** 2),
        "sigma_tilt": float(err.sigma_rho_from_tilt[anomaly_idx] ** 2),
        "sigma_xy": float(err.sigma_rho_from_xy[anomaly_idx] ** 2),
    }
    total = max(sum(variances.values()), 1.0e-30)
    return {key: 100.0 * value / total for key, value in variances.items()}


def build_panel(
    errors: Path,
    output: Path,
    observables: Path | None = None,
    reconstruction: Path | None = None,
) -> None:
    err = ErrorPropagationArtifact.from_npz(errors)
    obs = ObservablesArtifact.from_npz(observables) if observables else None
    reco = ReconstructionArtifact.from_npz(reconstruction) if reconstruction else None
    metadata = dict(reco.metadata) if reco else {}
    if obs:
        metadata |= obs.metadata
    shape = _infer_shape(err.total.size, metadata)
    anomaly_idx = _anomaly_index(obs, err.total.size)
    percentages = _variance_percentages(err, anomaly_idx)
    labels = ["Poisson", "sigma_D", "sigma_tilt", "sigma_xy"]
    colors = {
        "Poisson": "#0072B2",
        "sigma_D": "#D55E00",
        "sigma_tilt": "#009E73",
        "sigma_xy": "#CC79A7",
    }

    fig, (ax_bar, ax_map) = plt.subplots(
        1, 2, figsize=(9.2, 3.9), gridspec_kw={"width_ratios": [1.25, 1.0]}
    )
    left = 0.0
    for label in labels:
        value = percentages[label]
        ax_bar.barh(
            [0],
            [value],
            left=left,
            height=0.42,
            color=colors[label],
            label=f"{label}: {value:.2f}%",
        )
        if value >= 5.0:
            ax_bar.text(
                left + 0.5 * value,
                0,
                f"{value:.1f}%",
                ha="center",
                va="center",
                color="white",
                fontsize=9,
                fontweight="bold",
            )
        left += value
    ax_bar.set_xlim(0.0, 100.0)
    ax_bar.set_yticks([])
    ax_bar.set_xlabel("Percent of total variance [%]")
    ax_bar.set_title("Variance budget at the anomaly voxel, 30-day exposure")
    ax_bar.legend(loc="lower center", bbox_to_anchor=(0.5, -0.42), ncol=2, fontsize=8)
    ax_bar.grid(axis="x", alpha=0.25)

    volume = np.asarray(err.total, dtype=float).reshape(shape)
    ix, iy, iz = np.unravel_index(anomaly_idx, shape)
    image = ax_map.imshow(volume[ix].T, origin="lower", cmap="cividis")
    ax_map.scatter([iy], [iz], marker="x", s=90, color="white", linewidths=2.0)
    ax_map.scatter([iy], [iz], marker="x", s=55, color="black", linewidths=1.0)
    ax_map.set_title("anomaly voxel location")
    ax_map.set_xlabel("voxel y index")
    ax_map.set_ylabel("voxel z index")
    cbar = fig.colorbar(image, ax=ax_map, shrink=0.82)
    cbar.set_label(r"$\sigma(\hat{\rho})_{\rm total}$ [g/cm$^3$]")

    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--errors", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--observables", type=Path)
    parser.add_argument("--reconstruction", type=Path)
    args = parser.parse_args()
    build_panel(args.errors, args.output, args.observables, args.reconstruction)


if __name__ == "__main__":
    main()
