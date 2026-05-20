"""Schema validation for orchestrator NPZ artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from orchestrator.contracts import SCHEMA_VERSION

SCHEMAS: dict[str, dict[str, Any]] = {
    "DetectorGeometryArtifact": {"required": {"D_mm": "f", "d_mm": "f", "n_pixels": "i", "frame_conventions": "SU", "variant_label": "SU"}, "units": {"D_mm": "mm", "d_mm": "mm", "n_pixels": "count"}},
    "AcceptanceArtifact": {"required": {"T": "f", "omega": "f", "geometry": "SU"}, "units": {"T": "dimensionless", "omega": "sr"}, "same_shape": ("T", "omega")},
    "ToleranceBudgetArtifact": {"required": {"sigma_Omega": "f", "sigma_T": "f", "decomposition": "SU", "sigma_inputs": "SU"}, "units": {"sigma_Omega": "sr", "sigma_T": "dimensionless", "decomposition": "sr"}, "same_shape": ("sigma_Omega", "sigma_T")},
    "SystemMatrixArtifact": {"required": {"F_data": "f", "F_indices": "iu", "F_indptr": "iu", "F_shape": "iu", "voxel_grid": "SU", "geometry": "SU"}, "units": {"F": "cm", "voxel_grid.origin": "mm", "voxel_grid.voxel_size": "mm"}},
    "ObservablesArtifact": {"required": {"gamma_obs": "f", "N_obs": "f", "N_0": "f", "metadata": "SU"}, "units": {"gamma_obs": "g/cm^2", "N_obs": "count", "N_0": "count"}, "same_shape": ("gamma_obs", "N_obs", "N_0")},
    "ReconstructionArtifact": {"required": {"rho_hat": "f", "sigma_rho_hat": "f", "lambda_used": "f", "prior_used": "SU", "metadata": "SU"}, "units": {"rho_hat": "g/cm^3", "sigma_rho_hat": "g/cm^3", "lambda_used": "dimensionless"}, "same_shape": ("rho_hat", "sigma_rho_hat")},
    "ErrorPropagationArtifact": {"required": {"sigma_rho_from_Poisson": "f", "sigma_rho_from_D": "f", "sigma_rho_from_tilt": "f", "sigma_rho_from_xy": "f", "sigma_rho_tolerance_total": "f", "total": "f", "dominant_source": "SU", "metadata": "SU"}, "units": {"sigma_rho_from_Poisson": "g/cm^3", "sigma_rho_from_D": "g/cm^3", "sigma_rho_from_tilt": "g/cm^3", "sigma_rho_from_xy": "g/cm^3", "sigma_rho_tolerance_total": "g/cm^3", "total": "g/cm^3"}, "same_shape": ("sigma_rho_from_Poisson", "sigma_rho_from_D", "sigma_rho_from_tilt", "sigma_rho_from_xy", "sigma_rho_tolerance_total", "total", "dominant_source")},
}


def _json_scalar(data: np.lib.npyio.NpzFile, key: str) -> dict[str, Any]:
    item = data[key].item()
    return json.loads(item.decode() if isinstance(item, bytes) else str(item))


def validate(artifact_path: str | Path, expected_schema: str) -> None:
    """Validate an artifact file and raise ``ValueError`` with a clear reason."""

    path = Path(artifact_path)
    if expected_schema not in SCHEMAS:
        raise ValueError(f"Unknown expected schema {expected_schema!r}")
    if not path.exists():
        raise ValueError(f"{path}: artifact does not exist")
    spec = SCHEMAS[expected_schema]
    with np.load(path, allow_pickle=False) as data:
        for key in ("schema_name", "schema_version", "units_manifest"):
            if key not in data.files:
                raise ValueError(f"{path}: missing required key {key!r}")
        actual = str(data["schema_name"])
        if actual != expected_schema:
            raise ValueError(f"{path}: schema_name {actual!r} != {expected_schema!r}")
        if int(data["schema_version"]) != SCHEMA_VERSION:
            raise ValueError(f"{path}: unsupported schema_version {int(data['schema_version'])}")
        units = _json_scalar(data, "units_manifest")
        for key, expected_unit in spec["units"].items():
            if units.get(key) != expected_unit:
                raise ValueError(f"{path}: units_manifest[{key!r}]={units.get(key)!r}, expected {expected_unit!r}")
        for key, kinds in spec["required"].items():
            if key not in data.files:
                raise ValueError(f"{path}: missing required key {key!r}")
            if data[key].dtype.kind not in kinds:
                raise ValueError(f"{path}: key {key!r} dtype {data[key].dtype} has kind {data[key].dtype.kind!r}, expected one of {kinds!r}")
        shape_keys = spec.get("same_shape", ())
        if shape_keys:
            first = data[shape_keys[0]].shape
            for key in shape_keys[1:]:
                if data[key].shape != first:
                    raise ValueError(f"{path}: key {key!r} shape {data[key].shape} != {shape_keys[0]!r} shape {first}")
        if expected_schema == "SystemMatrixArtifact":
            shape = tuple(int(x) for x in data["F_shape"])
            if len(shape) != 2 or min(shape) < 0:
                raise ValueError(f"{path}: F_shape must be two non-negative dimensions")
            if data["F_indptr"].size != shape[0] + 1:
                raise ValueError(f"{path}: F_indptr length must equal n_rows + 1")
