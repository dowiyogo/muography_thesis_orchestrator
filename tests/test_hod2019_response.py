from __future__ import annotations

import math
from pathlib import Path

import yaml

from orchestrator.hod2019_response import load_config, run_analysis, simulate_response

CONFIG = Path("configs/hod2019_response.yaml")


def test_detected_photoelectrons_are_not_raw_scintillation_photons():
    config = load_config(CONFIG)
    _metrics, arrays = simulate_response(config, "v8", n_events=4000, seed=7)
    photons = arrays["scintillation_photons"]
    photoelectrons = arrays["photoelectrons_detected"]
    assert photoelectrons.mean() < 0.04 * photons.mean()
    assert photoelectrons.mean() > 0.01 * photons.mean()


def test_efficiency_is_emergent_and_active_fraction_is_diagnostic():
    config = load_config(CONFIG)
    metrics, _arrays = simulate_response(config, "v8", n_events=8000, seed=8)
    measured = config["experimental_constraints"]["hod2019X"]["v8"]["efficiency_Q_natural_threshold"]["value"]
    assert metrics.electronic_efficiency > measured
    assert metrics.trigger_level_efficiency > measured
    assert 0.0 < metrics.inferred_active_fraction_for_experimental_efficiency < 0.2


def test_short_analysis_writes_report_figures_and_sweep(tmp_path):
    raw = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    config = raw["hod2019_response"]
    config["n_events"] = 1500
    config["scan_n_events"] = 600
    config["scan"]["epsilon_effective"] = [0.02, 0.025]
    config["scan"]["gain_Q_ADCns_per_pe"]["v8"] = [14.85, 16.5]
    config["scan"]["pedestal_sigma_Q_ADCns"]["v8"] = [83.0]
    config["scan"]["threshold_Q_ADCns"]["v8"] = [2346.0]
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    summary = run_analysis(path, tmp_path / "output", "v8")
    assert summary["n_scan_points"] == 4
    assert math.isfinite(summary["nominal"]["MPV_Q_ADCns"])
    assert (tmp_path / "output" / "hod2019_response_report_v8.md").exists()
    assert (tmp_path / "output" / "hod2019_response_scan_v8.csv").exists()
    assert (tmp_path / "output" / "figures" / "hod2019_charge_response_v8.png").exists()
