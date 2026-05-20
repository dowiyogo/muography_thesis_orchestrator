"""Thin adapters around ``/mnt/d/hodo/meiga/characterization``."""

from __future__ import annotations

import importlib
import logging
import sys
from pathlib import Path
from typing import Any

import numpy as np

from orchestrator.contracts import (
    AcceptanceArtifact,
    SystemMatrixArtifact,
    ToleranceBudgetArtifact,
)

LOGGER = logging.getLogger(__name__)


def _import_characterization(path: str | Path) -> None:
    root = Path(path).expanduser().resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))


def _geom(config: dict[str, Any], char_path: str | Path) -> Any:
    _import_characterization(char_path)
    geometry = importlib.import_module("characterization.geometry")
    geom_cfg = dict(config)
    return geometry.DetectorGeometry(
        D=float(geom_cfg.get("D_mm", geom_cfg.get("D", 150.0))),
        bar_width=float(geom_cfg.get("d_mm", geom_cfg.get("bar_width", 3.0))),
        n_channels=int(geom_cfg.get("n_channels", 16)),
        bar_length=float(geom_cfg.get("bar_length_mm", 75.0)),
        bar_thickness=float(geom_cfg.get("bar_thickness_mm", 1.0)),
        pixel_pitch=float(geom_cfg.get("pixel_pitch_mm", 2.0)),
        sub_plane_offset=float(geom_cfg.get("sub_plane_offset_mm", 2.0)),
    )


def _geometry_metadata(geom: Any, variant_label: str) -> dict[str, Any]:
    return {
        "D_mm": float(geom.D),
        "d_mm": float(geom.bar_width),
        "n_channels": int(geom.n_channels),
        "n_pixels": int(geom.n_pixels),
        "variant_label": variant_label,
        "pair_order": "top_pixel * n_pixels + bottom_pixel",
        "frame": "characterization detector world frame, mm",
    }


def run_phase_A(geometry_config: dict[str, Any], output_path: str | Path) -> AcceptanceArtifact:
    """Import characterization and emit per-pair acceptance/solid angle."""

    char_path = geometry_config["characterization_path"]
    geom = _geom(geometry_config, char_path)
    variant = str(geometry_config.get("variant_label", "F_nominal"))
    _import_characterization(char_path)
    trajectories = importlib.import_module("characterization.forward.trajectories")
    solid_angle = importlib.import_module("characterization.solid_angle")

    if geom.n_pixels <= int(geometry_config.get("analytical_pair_limit", 64)):
        omega = np.zeros((geom.n_pixels, geom.n_pixels), dtype=float)
        for top in range(geom.n_pixels):
            for bot in range(geom.n_pixels):
                omega[top, bot] = solid_angle.omega_analytical(top, bot, geom)
    else:
        LOGGER.info("Using characterization.forward.trajectories.fast_pair_kinematics for %s pairs", geom.n_pixels * geom.n_pixels)
        *_, omega_flat = trajectories.fast_pair_kinematics(geom)
        omega = np.asarray(omega_flat, dtype=float).reshape(geom.n_pixels, geom.n_pixels)

    artifact = AcceptanceArtifact(T=omega.copy(), omega=omega, geometry=_geometry_metadata(geom, variant) | {"T_definition": "omega divided by 1 sr reference"})
    artifact.to_npz(output_path)
    return artifact


def run_phase_B(geometry_config: dict[str, Any], sigma_dict: dict[str, float], output_path: str | Path) -> ToleranceBudgetArtifact:
    """Import characterization tolerance propagation and emit budget artifact."""

    char_path = geometry_config["characterization_path"]
    geom = _geom(geometry_config, char_path)
    _import_characterization(char_path)
    error_budget = importlib.import_module("characterization.tolerances.error_budget")
    fields = tuple(sigma_dict.keys())
    jac = error_budget.jacobian_matrix(geom, fields)
    contributions = {field: (jac[field] * float(sigma_dict[field])).tolist() for field in fields}
    variance = np.zeros((geom.n_pixels, geom.n_pixels), dtype=float)
    for field in fields:
        variance += np.asarray(contributions[field], dtype=float) ** 2
    sigma_omega = np.sqrt(variance)
    artifact = ToleranceBudgetArtifact(sigma_Omega=sigma_omega, sigma_T=sigma_omega.copy(), decomposition=contributions, sigma_inputs=dict(sigma_dict))
    artifact.to_npz(output_path)
    return artifact


def build_F_sparse(geometry_config: dict[str, Any], voxel_grid: dict[str, Any], output_path: str | Path) -> SystemMatrixArtifact:
    """Build the sparse F matrix by calling characterization's DDA implementation."""

    char_path = geometry_config["characterization_path"]
    geom = _geom(geometry_config, char_path)
    _import_characterization(char_path)
    grid_mod = importlib.import_module("characterization.forward.voxel_grid")
    system_matrix = importlib.import_module("characterization.forward.system_matrix")
    grid = grid_mod.VoxelGrid(
        origin=tuple(float(x) for x in voxel_grid["origin_mm"]),
        voxel_size=tuple(float(x) for x in voxel_grid["voxel_size_mm"]),
        n_voxels=tuple(int(x) for x in voxel_grid["n_voxels"]),
    )
    F = system_matrix.build_F(
        geom,
        grid,
        oversample_n=int(voxel_grid.get("oversample_n", 1)),
        use_batched=bool(voxel_grid.get("use_batched", True)),
    )
    artifact = SystemMatrixArtifact(F=F, voxel_grid=dict(voxel_grid), geometry=_geometry_metadata(geom, str(geometry_config.get("variant_label", "F_nominal"))))
    artifact.to_npz(output_path)
    return artifact
