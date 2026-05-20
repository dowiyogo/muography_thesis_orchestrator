"""Strict NPZ data contracts for the thesis orchestrator.

Every artifact stores ``schema_name``, ``schema_version``, ``units_manifest``,
and only NumPy arrays or JSON-encoded metadata. Length conventions are explicit:
detector geometry uses mm, system-matrix entries use cm, opacity uses g/cm^2,
density uses g/cm^3, and solid angles use sr. Pixel-pair vectors are flattened
in row-major order as ``pair_id = top_pixel * n_pixels + bottom_pixel`` unless
the artifact stores a 2-D ``(n_pixels, n_pixels)`` array.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
from numpy.typing import NDArray
from scipy import sparse

SCHEMA_VERSION = 1
JsonDict = dict[str, Any]


def _json_array(value: Any) -> NDArray[np.bytes_]:
    return np.asarray(json.dumps(value, sort_keys=True), dtype=np.bytes_)


def _read_json(data: np.lib.npyio.NpzFile, key: str) -> JsonDict:
    raw = data[key]
    text = raw.item().decode() if isinstance(raw.item(), bytes) else str(raw.item())
    return json.loads(text)


def _base(schema_name: str, units_manifest: JsonDict) -> dict[str, Any]:
    return {
        "schema_name": np.asarray(schema_name),
        "schema_version": np.asarray(SCHEMA_VERSION, dtype=np.int64),
        "units_manifest": _json_array(units_manifest),
    }


def _save(path: str | Path, payload: dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **payload)


@dataclass(frozen=True)
class DetectorGeometryArtifact:
    """Detector geometry artifact.

    NPZ keys: ``D_mm`` (scalar, module separation in mm), ``d_mm`` (scalar,
    effective pixel pitch/width in mm), ``n_pixels`` (scalar per station),
    ``frame_conventions`` (JSON: coordinate handedness and pixel ordering),
    ``variant_label`` (string), plus base schema keys. Units manifest maps
    ``D_mm`` and ``d_mm`` to ``mm`` and ``n_pixels`` to ``count``.
    """

    D_mm: float
    d_mm: float
    n_pixels: int
    frame_conventions: JsonDict
    variant_label: str
    schema_name: ClassVar[str] = "DetectorGeometryArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"D_mm": "mm", "d_mm": "mm", "n_pixels": "count"}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "D_mm": np.asarray(self.D_mm, dtype=float),
            "d_mm": np.asarray(self.d_mm, dtype=float),
            "n_pixels": np.asarray(self.n_pixels, dtype=np.int64),
            "frame_conventions": _json_array(self.frame_conventions),
            "variant_label": np.asarray(self.variant_label),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "DetectorGeometryArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(float(data["D_mm"]), float(data["d_mm"]), int(data["n_pixels"]), _read_json(data, "frame_conventions"), str(data["variant_label"]))


@dataclass(frozen=True)
class AcceptanceArtifact:
    """Acceptance artifact.

    NPZ keys: ``T`` (dimensionless per pair, shape ``(n_pixels,n_pixels)`` or
    flat pairs), ``omega`` (solid angle per pair in sr, same shape), ``geometry``
    (JSON geometry summary), plus base keys. ``T`` is whatever dimensionless
    transmission/acceptance the upstream characterization adapter emits; this
    orchestrator does not reinterpret it.
    """

    T: NDArray[np.float64]
    omega: NDArray[np.float64]
    geometry: JsonDict
    schema_name: ClassVar[str] = "AcceptanceArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"T": "dimensionless", "omega": "sr"}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "T": np.asarray(self.T, dtype=float),
            "omega": np.asarray(self.omega, dtype=float),
            "geometry": _json_array(self.geometry),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "AcceptanceArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(np.asarray(data["T"], dtype=float), np.asarray(data["omega"], dtype=float), _read_json(data, "geometry"))


@dataclass(frozen=True)
class ToleranceBudgetArtifact:
    """Tolerance budget artifact.

    NPZ keys: ``sigma_Omega`` (sr per pair), ``sigma_T`` (dimensionless per
    pair), ``decomposition`` (JSON mapping source name to arrays serialized as
    lists, each contribution has the same pair shape), ``sigma_inputs`` (JSON
    one-sigma engineering inputs), plus base keys.
    """

    sigma_Omega: NDArray[np.float64]
    sigma_T: NDArray[np.float64]
    decomposition: JsonDict
    sigma_inputs: JsonDict
    schema_name: ClassVar[str] = "ToleranceBudgetArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"sigma_Omega": "sr", "sigma_T": "dimensionless", "decomposition": "sr"}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "sigma_Omega": np.asarray(self.sigma_Omega, dtype=float),
            "sigma_T": np.asarray(self.sigma_T, dtype=float),
            "decomposition": _json_array(self.decomposition),
            "sigma_inputs": _json_array(self.sigma_inputs),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "ToleranceBudgetArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(np.asarray(data["sigma_Omega"], dtype=float), np.asarray(data["sigma_T"], dtype=float), _read_json(data, "decomposition"), _read_json(data, "sigma_inputs"))


@dataclass(frozen=True)
class SystemMatrixArtifact:
    """System matrix artifact.

    NPZ keys: ``F_data``, ``F_indices``, ``F_indptr``, ``F_shape`` encode a
    ``scipy.sparse.csr_matrix``. Entries are path lengths in cm. ``voxel_grid``
    is JSON with origin/voxel_size in mm and ``n_voxels`` counts. ``geometry``
    is JSON detector metadata. No dense matrix is stored.
    """

    F: sparse.csr_matrix
    voxel_grid: JsonDict
    geometry: JsonDict
    schema_name: ClassVar[str] = "SystemMatrixArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"F": "cm", "voxel_grid.origin": "mm", "voxel_grid.voxel_size": "mm"}

    def to_npz(self, path: str | Path) -> None:
        F = self.F.tocsr()
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "F_data": F.data.astype(float),
            "F_indices": F.indices.astype(np.int64),
            "F_indptr": F.indptr.astype(np.int64),
            "F_shape": np.asarray(F.shape, dtype=np.int64),
            "voxel_grid": _json_array(self.voxel_grid),
            "geometry": _json_array(self.geometry),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "SystemMatrixArtifact":
        with np.load(path, allow_pickle=False) as data:
            shape = tuple(int(x) for x in data["F_shape"])
            F = sparse.csr_matrix((data["F_data"], data["F_indices"], data["F_indptr"]), shape=shape)
            return cls(F, _read_json(data, "voxel_grid"), _read_json(data, "geometry"))


@dataclass(frozen=True)
class ObservablesArtifact:
    """Forward observables artifact.

    NPZ keys: ``gamma_obs`` (opacity in g/cm^2), ``N_obs`` and ``N_0`` (counts),
    ``metadata`` (JSON with exposure, scenario, and source files), plus base
    keys. Arrays are one-dimensional over track or pixel-pair rows.
    """

    gamma_obs: NDArray[np.float64]
    N_obs: NDArray[np.float64]
    N_0: NDArray[np.float64]
    metadata: JsonDict
    schema_name: ClassVar[str] = "ObservablesArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"gamma_obs": "g/cm^2", "N_obs": "count", "N_0": "count"}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "gamma_obs": np.asarray(self.gamma_obs, dtype=float),
            "N_obs": np.asarray(self.N_obs, dtype=float),
            "N_0": np.asarray(self.N_0, dtype=float),
            "metadata": _json_array(self.metadata),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "ObservablesArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(np.asarray(data["gamma_obs"], dtype=float), np.asarray(data["N_obs"], dtype=float), np.asarray(data["N_0"], dtype=float), _read_json(data, "metadata"))


@dataclass(frozen=True)
class ReconstructionArtifact:
    """Density reconstruction artifact.

    NPZ keys: ``rho_hat`` and ``sigma_rho_hat`` in g/cm^3, scalar
    ``lambda_used``, string/JSON ``prior_used``, ``metadata`` (JSON), plus base
    keys. ``sigma_rho_hat`` may be zeros if upstream did not emit posterior
    uncertainties.
    """

    rho_hat: NDArray[np.float64]
    sigma_rho_hat: NDArray[np.float64]
    lambda_used: float
    prior_used: str
    metadata: JsonDict
    schema_name: ClassVar[str] = "ReconstructionArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {"rho_hat": "g/cm^3", "sigma_rho_hat": "g/cm^3", "lambda_used": "dimensionless"}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "rho_hat": np.asarray(self.rho_hat, dtype=float),
            "sigma_rho_hat": np.asarray(self.sigma_rho_hat, dtype=float),
            "lambda_used": np.asarray(self.lambda_used, dtype=float),
            "prior_used": np.asarray(self.prior_used),
            "metadata": _json_array(self.metadata),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "ReconstructionArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(np.asarray(data["rho_hat"], dtype=float), np.asarray(data["sigma_rho_hat"], dtype=float), float(data["lambda_used"]), str(data["prior_used"]), _read_json(data, "metadata"))


@dataclass(frozen=True)
class ErrorPropagationArtifact:
    """Density-error propagation artifact.

    NPZ keys: ``sigma_rho_from_Poisson``, ``sigma_rho_from_D``,
    ``sigma_rho_from_tilt``, ``sigma_rho_from_xy``,
    ``sigma_rho_tolerance_total``, and ``total``. Every array has voxel shape
    or flat voxel shape and units g/cm^3. ``dominant_source`` is a string array
    naming the largest contribution per voxel.
    """

    sigma_rho_from_Poisson: NDArray[np.float64]
    sigma_rho_from_D: NDArray[np.float64]
    sigma_rho_from_tilt: NDArray[np.float64]
    sigma_rho_from_xy: NDArray[np.float64]
    sigma_rho_tolerance_total: NDArray[np.float64]
    total: NDArray[np.float64]
    dominant_source: NDArray[np.str_]
    metadata: JsonDict
    schema_name: ClassVar[str] = "ErrorPropagationArtifact"

    @property
    def units_manifest(self) -> JsonDict:
        return {key: "g/cm^3" for key in ("sigma_rho_from_Poisson", "sigma_rho_from_D", "sigma_rho_from_tilt", "sigma_rho_from_xy", "sigma_rho_tolerance_total", "total")}

    def to_npz(self, path: str | Path) -> None:
        _save(path, _base(self.schema_name, self.units_manifest) | {
            "sigma_rho_from_Poisson": np.asarray(self.sigma_rho_from_Poisson, dtype=float),
            "sigma_rho_from_D": np.asarray(self.sigma_rho_from_D, dtype=float),
            "sigma_rho_from_tilt": np.asarray(self.sigma_rho_from_tilt, dtype=float),
            "sigma_rho_from_xy": np.asarray(self.sigma_rho_from_xy, dtype=float),
            "sigma_rho_tolerance_total": np.asarray(self.sigma_rho_tolerance_total, dtype=float),
            "total": np.asarray(self.total, dtype=float),
            "dominant_source": np.asarray(self.dominant_source, dtype=str),
            "metadata": _json_array(self.metadata),
        })

    @classmethod
    def from_npz(cls, path: str | Path) -> "ErrorPropagationArtifact":
        with np.load(path, allow_pickle=False) as data:
            return cls(*(np.asarray(data[key], dtype=float) for key in ("sigma_rho_from_Poisson", "sigma_rho_from_D", "sigma_rho_from_tilt", "sigma_rho_from_xy", "sigma_rho_tolerance_total", "total")), np.asarray(data["dominant_source"], dtype=str), _read_json(data, "metadata"))


ARTIFACTS = {cls.schema_name: cls for cls in (DetectorGeometryArtifact, AcceptanceArtifact, ToleranceBudgetArtifact, SystemMatrixArtifact, ObservablesArtifact, ReconstructionArtifact, ErrorPropagationArtifact)}
