from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import yaml


def test_thesis_scenario_report_contains_tolerance_decomposition(tmp_path):
    cfg = yaml.safe_load(Path("configs/thesis_scenario.yaml").read_text(encoding="utf-8"))
    cfg["geometry"]["n_channels"] = 4
    cfg["voxel_grid"]["n_voxels"] = [20, 20, 15]
    cfg["scenario"]["max_tracks"] = 500
    cfg_path = tmp_path / "thesis_ci.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    out_root = tmp_path / "data"
    intermediate = out_root / "intermediate"
    results = out_root / "results"
    intermediate.mkdir(parents=True)
    results.mkdir(parents=True)
    commands = [
        [sys.executable, "-m", "orchestrator.stages.s01_detector_chars", "--config", str(cfg_path), "--paths", "configs/paths.yaml", "--output", str(intermediate / "s01.npz")],
        [sys.executable, "-m", "orchestrator.stages.s02_tolerance_budget", "--acceptance", str(intermediate / "s01.npz"), "--config", str(cfg_path), "--paths", "configs/paths.yaml", "--output", str(intermediate / "s02.npz")],
        [sys.executable, "-m", "orchestrator.stages.s03_forward_model", "--acceptance", str(intermediate / "s01.npz"), "--config", str(cfg_path), "--paths", "configs/paths.yaml", "--F-output", str(intermediate / "s03_F.npz"), "--observables-output", str(intermediate / "s03_obs.npz")],
        [sys.executable, "-m", "orchestrator.stages.s04_inversion", "--observables", str(intermediate / "s03_obs.npz"), "--F", str(intermediate / "s03_F.npz"), "--config", str(cfg_path), "--output", str(intermediate / "s04.npz")],
        [sys.executable, "-m", "orchestrator.stages.s05_error_to_density", "--tolerance", str(intermediate / "s02.npz"), "--reconstruction", str(intermediate / "s04.npz"), "--output", str(intermediate / "s05.npz")],
        [sys.executable, "-m", "orchestrator.stages.s06_final_report", "--acceptance", str(intermediate / "s01.npz"), "--tolerance", str(intermediate / "s02.npz"), "--F", str(intermediate / "s03_F.npz"), "--observables", str(intermediate / "s03_obs.npz"), "--reconstruction", str(intermediate / "s04.npz"), "--errors", str(intermediate / "s05.npz"), "--output", str(results / "REPORT.md")],
    ]
    for cmd in commands:
        subprocess.run(cmd, check=True)
    report = (results / "REPORT.md").read_text(encoding="utf-8")
    assert "Five-panel sigma_rho decomposition" in report
    assert "sigma_rho_decomposition_central_slice.png" in report
    assert "tolerance_total" in report
    rows = [line for line in report.splitlines() if line.startswith("| tolerance_total |")]
    assert rows
    pct = float(rows[0].split("|")[2].strip().rstrip("% "))
    assert pct >= 5.0
    assert (results / "sigma_rho_decomposition_central_slice.png").exists()
    assert (results / "dominant_noise_source_central_slice.png").exists()
    for png in results.glob("*.png"):
        assert png.stat().st_size < 2 * 1024 * 1024
    shutil.rmtree(out_root)
