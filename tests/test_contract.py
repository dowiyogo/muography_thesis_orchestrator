from __future__ import annotations

import numpy as np
import pytest
from scipy import sparse

from orchestrator.contracts import (
    AcceptanceArtifact,
    DetectorGeometryArtifact,
    ErrorPropagationArtifact,
    ObservablesArtifact,
    ReconstructionArtifact,
    SystemMatrixArtifact,
    ToleranceBudgetArtifact,
)
from orchestrator.validators import validate


def test_detector_geometry_round_trip(tmp_path):
    artifact = DetectorGeometryArtifact(150.0, 3.0, 16, {"z": "up"}, "F_nominal")
    path = tmp_path / "geom.npz"
    artifact.to_npz(path)
    validate(path, "DetectorGeometryArtifact")
    loaded = DetectorGeometryArtifact.from_npz(path)
    assert loaded == artifact


def test_acceptance_round_trip(tmp_path):
    artifact = AcceptanceArtifact(np.ones((2, 2)), np.eye(2), {"pair_order": "row-major"})
    path = tmp_path / "acc.npz"
    artifact.to_npz(path)
    validate(path, "AcceptanceArtifact")
    loaded = AcceptanceArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.T, artifact.T)
    np.testing.assert_allclose(loaded.omega, artifact.omega)
    assert loaded.geometry == artifact.geometry


def test_tolerance_round_trip(tmp_path):
    artifact = ToleranceBudgetArtifact(np.ones(3), np.ones(3) * 2, {"D": [1, 2, 3]}, {"D": 0.5})
    path = tmp_path / "tol.npz"
    artifact.to_npz(path)
    validate(path, "ToleranceBudgetArtifact")
    loaded = ToleranceBudgetArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.sigma_Omega, artifact.sigma_Omega)
    np.testing.assert_allclose(loaded.sigma_T, artifact.sigma_T)
    assert loaded.decomposition == artifact.decomposition


def test_system_matrix_round_trip(tmp_path):
    F = sparse.csr_matrix([[1.0, 0.0], [0.5, 2.0]])
    artifact = SystemMatrixArtifact(F, {"n_voxels": [1, 1, 2]}, {"D_mm": 150})
    path = tmp_path / "F.npz"
    artifact.to_npz(path)
    validate(path, "SystemMatrixArtifact")
    loaded = SystemMatrixArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.F.toarray(), F.toarray())
    assert loaded.voxel_grid == artifact.voxel_grid


def test_observables_round_trip(tmp_path):
    artifact = ObservablesArtifact(np.arange(3.0), np.ones(3), np.ones(3) * 2, {"scenario": "smoke"})
    path = tmp_path / "obs.npz"
    artifact.to_npz(path)
    validate(path, "ObservablesArtifact")
    loaded = ObservablesArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.gamma_obs, artifact.gamma_obs)
    np.testing.assert_allclose(loaded.N_obs, artifact.N_obs)
    np.testing.assert_allclose(loaded.N_0, artifact.N_0)


def test_reconstruction_round_trip(tmp_path):
    artifact = ReconstructionArtifact(np.ones(4), np.zeros(4), 0.1, "homogeneous", {"solver": "FUENTES"})
    path = tmp_path / "reco.npz"
    artifact.to_npz(path)
    validate(path, "ReconstructionArtifact")
    loaded = ReconstructionArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.rho_hat, artifact.rho_hat)
    assert loaded.prior_used == artifact.prior_used


def test_error_propagation_round_trip(tmp_path):
    arr = np.ones(5)
    artifact = ErrorPropagationArtifact(arr, arr * 2, arr * 3, arr * 4, arr * 5, arr * 6, np.asarray(["D"] * 5), {"note": "linear"})
    path = tmp_path / "err.npz"
    artifact.to_npz(path)
    validate(path, "ErrorPropagationArtifact")
    loaded = ErrorPropagationArtifact.from_npz(path)
    np.testing.assert_allclose(loaded.total, artifact.total)
    np.testing.assert_array_equal(loaded.dominant_source, artifact.dominant_source)


def test_schema_violation_missing_key(tmp_path):
    path = tmp_path / "bad.npz"
    units = np.asarray('{"T": "dimensionless", "omega": "sr"}')
    np.savez(path, schema_name=np.asarray("AcceptanceArtifact"), schema_version=np.asarray(1), units_manifest=units, T=np.ones(2))
    with pytest.raises(ValueError, match="missing required key 'omega'"):
        validate(path, "AcceptanceArtifact")
