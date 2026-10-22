from __future__ import annotations

import csv
import json

from openpyxl import Workbook

from orchestrator.hod2019_efficiency_audit import (
    _experimental_diagnostics,
    audit_meiga_simulation,
    calculate_alternative_efficiencies,
    read_hodoscope_mapping,
)


def _write_mapping(path):
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["", "Hod 2018", "(coordenada aumentando)"])
    sheet.append(["X", *[f"Ch{index}" for index in range(16)]])
    sheet.append(["Y", *[f"Ch{index}" for index in range(16, 32)]])
    sheet.append([])
    sheet.append(["", "Hod 2019", "(coordenada aumentando)"])
    sheet.append(["X", *[f"Ch{index}" for index in (53, 61, 54, 62, 55, 63, 52, 60, 51, 59, 50, 58, 49, 57, 48, 56)]])
    sheet.append(["Y", *[f"Ch{index}" for index in (37, 45, 38, 46, 39, 47, 36, 44, 35, 43, 34, 42, 33, 41, 32, 40)]])
    workbook.save(path)


def test_literal_hod2019_mapping_is_not_reinterpreted(tmp_path):
    path = tmp_path / "mapping.xlsx"
    _write_mapping(path)
    rows = read_hodoscope_mapping(path)
    hod2019_x = [row["electronic_channel"] for row in rows if row["detector"] == "hod2019" and row["axis"] == "X"]
    assert hod2019_x == [53, 61, 54, 62, 55, 63, 52, 60, 51, 59, 50, 58, 49, 57, 48, 56]


def test_missing_events_are_reported_as_unavailable():
    rows = calculate_alternative_efficiencies(None, threshold=2346.0)
    assert len(rows) == 6
    assert all(row.value is None for row in rows)
    assert all(row.maturity == "EXPERIMENTAL_UNAVAILABLE" for row in rows)


def test_meiga_config_without_serialized_events_is_ignored(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"Output": {"OutputFile": "./output.json"}}), encoding="utf-8")
    assert audit_meiga_simulation(path) == ([], [])


def test_alternative_efficiencies_are_calculated_from_explicit_denominators(tmp_path):
    path = tmp_path / "events.csv"
    fieldnames = [
        "trigger_total",
        "hod2018_valid",
        "track_reconstructed",
        "geometric_crossing_hod2019",
        "hod2019_signal",
        "hod2019_q_adcns",
        "expected_channel",
        "observed_channel",
    ]
    events = [
        dict(zip(fieldnames, ["1", "1", "1", "1", "1", "3000", "53", "53"])),
        dict(zip(fieldnames, ["1", "1", "1", "1", "1", "1000", "61", "62"])),
        dict(zip(fieldnames, ["1", "0", "0", "0", "0", "0", "", ""])),
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events)
    from orchestrator.hod2019_efficiency_audit import load_experimental_events

    rows = {row.metric: row for row in calculate_alternative_efficiencies(load_experimental_events(path), threshold=2346.0)}
    assert rows["epsilon_trigger"].value == 1 / 3
    assert rows["epsilon_given_hod2018"].value == 1 / 2
    assert rows["epsilon_charge_threshold"].value == 1 / 2
    assert rows["epsilon_channel_expected"].value == 1 / 2


def test_optional_experimental_diagnostics_are_produced_only_from_available_columns(tmp_path):
    output = tmp_path / "output"
    figures = output / "figures"
    output.mkdir()
    figures.mkdir()
    events = [
        {"observed_channel": "53", "expected_channel": "53", "hod2019_q_adcns": "3000"},
        {"observed_channel": "62", "expected_channel": "61", "hod2019_q_adcns": "1000"},
    ]
    statuses = {row["diagnostic"]: row["status"] for row in _experimental_diagnostics(output, figures, events)}
    assert statuses["experimental_hod2019_occupancy"] == "PRODUCED"
    assert statuses["expected_vs_observed_channel_matrix"] == "PRODUCED"
    assert statuses["experimental_Q_by_channel"] == "PRODUCED"
    assert statuses["projected_tracks_on_hod2019"] == "UNAVAILABLE"
    assert (output / "experimental_efficiency_by_expected_channel.csv").exists()
    assert (figures / "experimental_expected_vs_observed_channel_matrix.png").exists()
