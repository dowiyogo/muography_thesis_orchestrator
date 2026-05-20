"""Stage 03: sparse F from characterization and observables from FUENTES."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from orchestrator.adapters.characterization import build_F_sparse
from orchestrator.adapters.fuentes import run_forward_simulation
from orchestrator.config import load_yaml
from orchestrator.validators import validate

LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--acceptance", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--F-output", type=Path, required=True)
    parser.add_argument("--observables-output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    validate(args.acceptance, "AcceptanceArtifact")
    cfg = load_yaml(args.config)
    paths = load_yaml(args.paths)
    geometry = dict(cfg["geometry"]) | {"characterization_path": paths["characterization_path"]}
    LOGGER.info("Building characterization sparse F into %s", args.F_output)
    voxel_grid = dict(cfg["voxel_grid"])
    if "voxel_size_m" in voxel_grid and "voxel_size_mm" not in voxel_grid:
        voxel_grid["voxel_size_mm"] = [1000.0 * float(voxel_grid["voxel_size_m"])] * 3
    if "origin_m" in voxel_grid and "origin_mm" not in voxel_grid:
        voxel_grid["origin_mm"] = [1000.0 * float(x) for x in voxel_grid["origin_m"]]
    if voxel_grid.get("origin") == "detector_top_center" and "origin_mm" not in voxel_grid:
        nx, ny, _nz = [int(x) for x in voxel_grid["n_voxels"]]
        dx, dy, _dz = [float(x) for x in voxel_grid["voxel_size_mm"]]
        voxel_grid["origin_mm"] = [-0.5 * nx * dx, -0.5 * ny * dy, 0.0]
    build_F_sparse(geometry, voxel_grid, args.F_output)
    validate(args.F_output, "SystemMatrixArtifact")
    scenario = dict(cfg["scenario"]) | dict(cfg.get("exposure", {})) | dict(cfg.get("inversion", {}))
    if "exposure_s" in cfg:
        scenario["exposure_scale"] = float(cfg["exposure_s"]) / 86400.0
    scenario.update({"fuentes_path": paths["fuentes_path"], "fuentes_venv": paths.get("fuentes_venv"), "station_separation_mm": cfg["geometry"]["D_mm"]})
    LOGGER.info("Running FUENTES forward/inversion smoke products into %s", args.observables_output)
    run_forward_simulation(str(cfg["geometry"].get("variant_label", "F_nominal")), scenario, args.observables_output)
    validate(args.observables_output, "ObservablesArtifact")


if __name__ == "__main__":
    main()
