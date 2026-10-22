"""Audit Hod2019 efficiency definitions without inventing missing evidence."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import matplotlib
import yaml
from openpyxl import load_workbook

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ALTERNATIVE_EFFICIENCIES = (
    ("epsilon_trigger", "hod2019 hit / total triggers", "trigger_total"),
    ("epsilon_given_hod2018", "hod2019 hit / valid Hod2018 events", "hod2018_valid"),
    ("epsilon_given_track", "hod2019 hit / reconstructed tracks", "track_reconstructed"),
    ("epsilon_given_geometric_crossing", "hod2019 hit / tracks crossing Hod2019 active area", "geometric_crossing_hod2019"),
    ("epsilon_charge_threshold", "Hod2019 signal with Q > threshold / Hod2019 signals", "hod2019_signal"),
    ("epsilon_channel_expected", "observed expected channel / tracks pointing to a known expected channel", "expected_channel"),
)


@dataclass(frozen=True)
class EfficiencyRow:
    metric: str
    formula: str
    numerator: int | None
    denominator: int | None
    value: float | None
    maturity: str
    note: str


def _bool(value: Any) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _optional_int(value: Any) -> int | None:
    text = str(value).strip()
    try:
        return int(text) if text else None
    except ValueError:
        return None


def _optional_float(value: Any) -> float | None:
    text = str(value).strip()
    try:
        return float(text) if text else None
    except ValueError:
        return None


def load_response_config(path: str | Path) -> dict[str, Any]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    config = data.get("hod2019_response")
    if not isinstance(config, dict):
        raise ValueError(f"{path}: missing hod2019_response mapping")
    return config


def read_hodoscope_mapping(path: str | Path) -> list[dict[str, Any]]:
    """Read the literal Hod2018/Hod2019 channel order from the operator XLSX."""

    workbook = load_workbook(Path(path), data_only=True, read_only=True)
    rows = list(workbook.active.iter_rows(values_only=True))
    result: list[dict[str, Any]] = []
    detector = ""
    for row in rows:
        cells = ["" if value is None else str(value).strip() for value in row]
        joined = " ".join(cells).lower()
        if "hod 2018" in joined:
            detector = "hod2018"
            continue
        if "hod 2019" in joined:
            detector = "hod2019"
            continue
        if detector and cells and cells[0] in {"X", "Y"}:
            axis = cells[0]
            for position_index, value in enumerate(cells[1:17]):
                if not value.lower().startswith("ch"):
                    raise ValueError(f"{path}: expected channel label in {detector} {axis} position {position_index}, got {value!r}")
                result.append(
                    {
                        "detector": detector,
                        "axis": axis,
                        "position_index": position_index,
                        "electronic_channel": int(value[2:].strip()),
                        "source": str(path),
                    }
                )
    expected = {("hod2018", "X"), ("hod2018", "Y"), ("hod2019", "X"), ("hod2019", "Y")}
    found = {(row["detector"], row["axis"]) for row in result}
    if found != expected or len(result) != 64:
        raise ValueError(f"{path}: incomplete hodoscope channel map: found {len(result)} rows for {sorted(found)}")
    return result


def load_experimental_events(path: str | Path | None) -> list[dict[str, Any]] | None:
    """Load optional event-level audit input without modifying raw sources."""

    if path is None or not Path(path).exists():
        return None
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _hit(row: dict[str, Any], threshold: float) -> bool:
    if str(row.get("hod2019_hit", "")).strip():
        return _bool(row["hod2019_hit"])
    try:
        return float(row.get("hod2019_q_adcns", "nan")) > threshold
    except ValueError:
        return False


def calculate_alternative_efficiencies(events: list[dict[str, Any]] | None, threshold: float) -> list[EfficiencyRow]:
    """Calculate alternative definitions only when event-level evidence exists."""

    if events is None:
        return [
            EfficiencyRow(metric, formula, None, None, None, "EXPERIMENTAL_UNAVAILABLE", f"Requires event-level Hod2019 input column `{denominator}`.")
            for metric, formula, denominator in ALTERNATIVE_EFFICIENCIES
        ]

    hits = [_hit(row, threshold) for row in events]
    rows: list[EfficiencyRow] = []
    for metric, formula, denominator_name in ALTERNATIVE_EFFICIENCIES:
        if metric == "epsilon_charge_threshold":
            selected = [_bool(row.get("hod2019_signal", "")) for row in events]
            numerator = sum(signal and hit for signal, hit in zip(selected, hits))
        elif metric == "epsilon_channel_expected":
            selected = [str(row.get("expected_channel", "")).strip() != "" for row in events]
            numerator = sum(
                selected[index]
                and _optional_int(row.get("expected_channel", "")) == _optional_int(row.get("observed_channel", ""))
                for index, row in enumerate(events)
            )
        else:
            selected = [_bool(row.get(denominator_name, "")) for row in events]
            numerator = sum(selected[index] and hits[index] for index in range(len(events)))
        denominator = sum(selected)
        value = numerator / denominator if denominator else None
        rows.append(
            EfficiencyRow(
                metric,
                formula,
                numerator,
                denominator,
                value,
                "EXPERIMENTAL_CALCULATED" if denominator else "EXPERIMENTAL_UNAVAILABLE",
                "" if denominator else f"No selected events for `{denominator_name}`.",
            )
        )
    return rows


def audit_meiga_simulation(path: str | Path | None) -> tuple[list[EfficiencyRow], list[dict[str, Any]]]:
    """Extract simulation-only crossing/hit factors from serialized Meiga hits."""

    if path is None or not Path(path).exists():
        return [], []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    raw_events = data.get("Output", {})
    if not isinstance(raw_events, dict):
        return [], []
    events = [
        event
        for event in raw_events.values()
        if isinstance(event, dict) and isinstance(event.get("HodoscopeNA64Mini"), dict)
    ]
    if not events:
        return [], []
    fields = (
        ("lower_x_hit", "Meiga events with LOWER_X active-bar hit / generated events"),
        ("lower_y_hit", "Meiga events with LOWER_Y active-bar hit / generated events"),
        ("upper_x_hit", "Meiga events with UPPER_X active-bar hit / generated events"),
        ("upper_y_hit", "Meiga events with UPPER_Y active-bar hit / generated events"),
        ("lower_xy_coincidence", "Meiga LOWER_XY coincidence / generated events"),
        ("upper_xy_coincidence", "Meiga UPPER_XY coincidence / generated events"),
        ("four_plane_coincidence", "Meiga four-plane coincidence / generated events"),
    )
    rows = []
    occupancy = Counter()
    for event in events:
        for hit in event.get("HodoscopeNA64Mini", {}).get("active_hits", []):
            channel = hit.get("global_channel")
            if isinstance(channel, int):
                occupancy[channel] += 1
    for field, formula in fields:
        numerator = sum(bool(event.get("HodoscopeNA64Mini", {}).get(field)) for event in events)
        rows.append(
            EfficiencyRow(
                f"simulation_{field}",
                formula,
                numerator,
                len(events),
                numerator / len(events) if events else None,
                "SIMULATION_ONLY",
                "Meiga NA64-mini active-bar threshold is 0.1 MeV; this is not an experimental Hod2019 efficiency.",
            )
        )
    occupancy_rows = [{"global_channel": channel, "occupancy": occupancy[channel], "maturity": "SIMULATION_ONLY"} for channel in range(64)]
    return rows, occupancy_rows


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.unlink(missing_ok=True)
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _plot_channel_mapping(path: Path, mapping: list[dict[str, Any]]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 5.8), sharex=True, constrained_layout=True)
    for ax, axis in zip(axes, ("X", "Y")):
        rows = [row for row in mapping if row["detector"] == "hod2019" and row["axis"] == axis]
        ax.plot([row["position_index"] for row in rows], [row["electronic_channel"] for row in rows], marker="o")
        for row in rows:
            ax.annotate(f"Ch{row['electronic_channel']}", (row["position_index"], row["electronic_channel"]), fontsize=7, xytext=(0, 5), textcoords="offset points", ha="center")
        ax.set_ylabel(f"Hod2019 {axis}\nelectronic channel")
        ax.grid(alpha=0.3)
    axes[-1].set_xlabel("Physical position index, increasing coordinate")
    fig.suptitle("Literal Hod2019 channel map from operator XLSX")
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _plot_simulated_occupancy(path: Path, occupancy: list[dict[str, Any]]) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 4.5), constrained_layout=True)
    ax.bar([row["global_channel"] for row in occupancy], [row["occupancy"] for row in occupancy])
    ax.set_xlabel("Meiga global active-bar channel")
    ax.set_ylabel("Occupancy")
    ax.set_title("SIMULATION_ONLY: Meiga NA64-mini active-bar occupancy")
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _has_columns(events: list[dict[str, Any]] | None, *columns: str) -> bool:
    return bool(events) and all(column in events[0] for column in columns)


def _plot_occupancy(path: Path, rows: list[dict[str, Any]], title: str) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 4.5), constrained_layout=True)
    ax.bar([row["channel"] for row in rows], [row["occupancy"] for row in rows])
    ax.set_xlabel("Electronic channel")
    ax.set_ylabel("Occupancy")
    ax.set_title(title)
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _experimental_diagnostics(output: Path, figures: Path, events: list[dict[str, Any]] | None) -> list[dict[str, str]]:
    for path in (
        output / "experimental_hod2019_occupancy.csv",
        output / "experimental_hod2018_occupancy_same_events.csv",
        output / "experimental_expected_vs_observed_channel_matrix.csv",
        output / "experimental_efficiency_by_expected_channel.csv",
        output / "experimental_Q_by_channel.csv",
        output / "experimental_missing_signal_for_expected_crossing.csv",
        figures / "experimental_hod2019_occupancy.png",
        figures / "experimental_hod2018_occupancy_same_events.png",
        figures / "experimental_projected_tracks_on_hod2019.png",
        figures / "experimental_expected_vs_observed_channel_matrix.png",
        figures / "experimental_efficiency_by_expected_channel.png",
        figures / "experimental_Q_by_channel.png",
    ):
        path.unlink(missing_ok=True)
    diagnostics: list[dict[str, str]] = []

    def status(name: str, produced: bool, required_input: str) -> None:
        diagnostics.append({"diagnostic": name, "status": "PRODUCED" if produced else "UNAVAILABLE", "required_input": required_input})

    has_hod2019_channel = _has_columns(events, "observed_channel")
    if has_hod2019_channel:
        occupancy = Counter(channel for row in events or [] if (channel := _optional_int(row.get("observed_channel"))) is not None)
        rows = [{"channel": channel, "occupancy": occupancy[channel]} for channel in sorted(occupancy)]
        _write_csv(output / "experimental_hod2019_occupancy.csv", rows)
        if rows:
            _plot_occupancy(figures / "experimental_hod2019_occupancy.png", rows, "EXPERIMENTAL: Hod2019 observed-channel occupancy")
        has_hod2019_channel = bool(rows)
    status("experimental_hod2019_occupancy", has_hod2019_channel, "Hod2019 event-level `observed_channel`")

    has_hod2018_channel = _has_columns(events, "hod2018_observed_channel")
    if has_hod2018_channel:
        occupancy = Counter(channel for row in events or [] if (channel := _optional_int(row.get("hod2018_observed_channel"))) is not None)
        rows = [{"channel": channel, "occupancy": occupancy[channel]} for channel in sorted(occupancy)]
        _write_csv(output / "experimental_hod2018_occupancy_same_events.csv", rows)
        if rows:
            _plot_occupancy(figures / "experimental_hod2018_occupancy_same_events.png", rows, "EXPERIMENTAL: Hod2018 occupancy for Hod2019 audit events")
        has_hod2018_channel = bool(rows)
    status("experimental_hod2018_occupancy_same_events", has_hod2018_channel, "Hod2018 event-level `hod2018_observed_channel`")

    has_projection = _has_columns(events, "projected_x_mm", "projected_y_mm")
    if has_projection:
        projections = [
            (x, y)
            for row in events or []
            if (x := _optional_float(row.get("projected_x_mm"))) is not None and (y := _optional_float(row.get("projected_y_mm"))) is not None
        ]
        has_projection = bool(projections)
        if projections:
            fig, ax = plt.subplots(figsize=(6.0, 5.2), constrained_layout=True)
            ax.scatter([x for x, _ in projections], [y for _, y in projections], s=8, alpha=0.55)
            ax.set_xlabel("Projected X [mm]")
            ax.set_ylabel("Projected Y [mm]")
            ax.set_title("EXPERIMENTAL: projected tracks on Hod2019")
            fig.savefig(figures / "experimental_projected_tracks_on_hod2019.png", dpi=180)
            plt.close(fig)
    status("projected_tracks_on_hod2019", has_projection, "track projections `projected_x_mm`, `projected_y_mm` and measured Hod2019 placement")

    has_expected_observed = _has_columns(events, "expected_channel", "observed_channel")
    if has_expected_observed:
        pairs = [
            (expected, observed)
            for row in events or []
            if (expected := _optional_int(row.get("expected_channel"))) is not None
            and (observed := _optional_int(row.get("observed_channel"))) is not None
        ]
        channels = sorted({channel for pair in pairs for channel in pair})
        has_expected_observed = bool(channels)
        if channels:
            indices = {channel: index for index, channel in enumerate(channels)}
            matrix = [[0 for _ in channels] for _ in channels]
            for expected, observed in pairs:
                matrix[indices[expected]][indices[observed]] += 1
            matrix_rows = [
                {"expected_channel": expected, "observed_channel": observed, "count": matrix[indices[expected]][indices[observed]]}
                for expected in channels
                for observed in channels
            ]
            _write_csv(output / "experimental_expected_vs_observed_channel_matrix.csv", matrix_rows)
            fig, ax = plt.subplots(figsize=(7.0, 6.0), constrained_layout=True)
            image = ax.imshow(matrix, origin="lower", aspect="auto")
            ax.set_xticks(range(len(channels)))
            ax.set_xticklabels(channels, rotation=90)
            ax.set_yticks(range(len(channels)))
            ax.set_yticklabels(channels)
            ax.set_xlabel("Observed channel")
            ax.set_ylabel("Expected channel")
            ax.set_title("EXPERIMENTAL: expected vs observed Hod2019 channel")
            fig.colorbar(image, ax=ax, label="Events")
            fig.savefig(figures / "experimental_expected_vs_observed_channel_matrix.png", dpi=180)
            plt.close(fig)

            expected_counts = Counter(_optional_int(row.get("expected_channel")) for row in events or [])
            matched_counts = Counter(expected for expected, observed in pairs if expected == observed)
            efficiency_rows = [
                {
                    "expected_channel": channel,
                    "tracks_pointing_to_channel": expected_counts[channel],
                    "observed_expected_channel": matched_counts[channel],
                    "efficiency": matched_counts[channel] / expected_counts[channel],
                }
                for channel in sorted(channel for channel in expected_counts if channel is not None and expected_counts[channel])
            ]
            _write_csv(output / "experimental_efficiency_by_expected_channel.csv", efficiency_rows)
            fig, ax = plt.subplots(figsize=(9.0, 4.5), constrained_layout=True)
            ax.bar([row["expected_channel"] for row in efficiency_rows], [row["efficiency"] for row in efficiency_rows])
            ax.set_xlabel("Expected electronic channel")
            ax.set_ylabel("Observed expected channel / projected tracks")
            ax.set_title("EXPERIMENTAL: Hod2019 efficiency by expected channel")
            fig.savefig(figures / "experimental_efficiency_by_expected_channel.png", dpi=180)
            plt.close(fig)
    status("expected_vs_observed_channel_matrix", has_expected_observed, "event-level `expected_channel` and `observed_channel`")
    status("experimental_efficiency_by_channel", has_expected_observed, "event-level `expected_channel` and `observed_channel`")

    has_q_by_channel = _has_columns(events, "observed_channel", "hod2019_q_adcns")
    if has_q_by_channel:
        q_groups: dict[int, list[float]] = {}
        for row in events or []:
            channel = _optional_int(row.get("observed_channel"))
            charge = _optional_float(row.get("hod2019_q_adcns"))
            if channel is not None and charge is not None:
                q_groups.setdefault(channel, []).append(charge)
        has_q_by_channel = bool(q_groups)
        if q_groups:
            rows = [
                {"channel": channel, "count": len(values), "mean_Q_ADCns": sum(values) / len(values), "min_Q_ADCns": min(values), "max_Q_ADCns": max(values)}
                for channel, values in sorted(q_groups.items())
            ]
            _write_csv(output / "experimental_Q_by_channel.csv", rows)
            fig, ax = plt.subplots(figsize=(9.0, 4.5), constrained_layout=True)
            ax.boxplot([q_groups[channel] for channel in sorted(q_groups)], labels=sorted(q_groups), showfliers=False)
            ax.set_xlabel("Observed electronic channel")
            ax.set_ylabel("Q [ADC ns]")
            ax.set_title("EXPERIMENTAL: Hod2019 charge by observed channel")
            fig.savefig(figures / "experimental_Q_by_channel.png", dpi=180)
            plt.close(fig)
    status("experimental_Q_by_channel", has_q_by_channel, "event-level `observed_channel` and `hod2019_q_adcns`")

    has_missing_signal = _has_columns(events, "geometric_crossing_hod2019", "expected_channel", "hod2019_signal")
    if has_missing_signal:
        selected = [row for row in events or [] if _bool(row.get("geometric_crossing_hod2019")) and _optional_int(row.get("expected_channel")) is not None]
        has_missing_signal = bool(selected)
        if selected:
            missing = sum(not _bool(row.get("hod2019_signal")) for row in selected)
            _write_csv(
                output / "experimental_missing_signal_for_expected_crossing.csv",
                [{"expected_crossings": len(selected), "missing_signal": missing, "missing_signal_fraction": missing / len(selected)}],
            )
    status("missing_signal_for_expected_crossing", has_missing_signal, "event-level `geometric_crossing_hod2019`, `expected_channel`, and `hod2019_signal`")
    return diagnostics


def _response_diagnostic(path: str | Path | None, condition: str) -> dict[str, Any] | None:
    if path is None or not Path(path).exists():
        return None
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data.get("conditions", {}).get(condition)


def _fmt(value: float | None) -> str:
    return "unavailable" if value is None else f"{value:.4%}"


def _write_report(
    path: Path,
    *,
    config: dict[str, Any],
    mapping_path: Path,
    experimental_events: Path | None,
    meiga_json: Path | None,
    experimental_rows: list[EfficiencyRow],
    simulation_rows: list[EfficiencyRow],
    diagnostics: list[dict[str, str]],
    response: dict[str, Any] | None,
) -> None:
    reported = config["experimental_constraints"]["hod2019X"]["v8"]["efficiency_Q_natural_threshold"]
    threshold = config["experimental_constraints"]["hod2019X"]["v8"]["natural_threshold_Q_ADCns"]["value"]
    best = (response or {}).get("best_MPV_and_SNR_sweep_point", {})
    electronic_efficiency = best.get("electronic_efficiency")
    inferred = best.get("inferred_active_fraction_for_experimental_efficiency")
    lines = [
        "# Hod2019 efficiency-definition audit",
        "",
        "## Executive answer",
        "",
        f"The locally available Hod2019X v8 summary reports `{reported['value']:.4%}` at `Q_thr = {threshold:g} ADC ns`, but the event-level script and TTree used to compute that number are not present. Its exact numerator, denominator, cuts, X/Y coincidence rule, expected-bar matching rule, and offline selections therefore remain unverified.",
        "",
        (
            f"The separate phenomenological response sweep gives `{electronic_efficiency:.4%}` signal-conditioned electronic efficiency at an MPV/SNR-compatible point. The corresponding unresolved non-electronic factor is `{inferred:.4%}`. This is diagnostic only: it must not be assigned to geometry, optics, channel activity, trigger definition, or reconstruction until event-level data are audited."
            if electronic_efficiency is not None and inferred is not None
            else "The phenomenological response summary was not available for comparison."
        ),
        "",
        "## Experimental efficiency definitions",
        "",
        "| Metric | Formula | Numerator | Denominator | Value | Maturity | Note |",
        "| --- | --- | ---: | ---: | ---: | --- | --- |",
        f"| reported_efficiency_Q_natural_threshold | source summary value; denominator not serialized | unavailable | unavailable | {reported['value']:.4%} | EXPERIMENTAL_REPORTED | Source `{reported['source']}` is not present locally. |",
    ]
    for row in experimental_rows:
        lines.append(f"| {row.metric} | {row.formula} | {row.numerator if row.numerator is not None else 'unavailable'} | {row.denominator if row.denominator is not None else 'unavailable'} | {_fmt(row.value)} | {row.maturity} | {row.note} |")
    lines.extend(
        [
            "",
            "## Available related code",
            "",
            "The only locally available experimental efficiency implementation is `/home/reriosto/na64-hod2018/code/efficiency.C`. It is a Hod2018/HOD2 beam-test macro, not the missing Hod2019 charge-analysis script. Its formula is:",
            "",
            "```text",
            "n(S2_amp > 700 ADC && any HOD2X_p3 > 50 ADC && any HOD2Y_p3 > 50 ADC)",
            "----------------------------------------------------------------------",
            "                         n(S2_amp > 700 ADC)",
            "```",
            "",
            "It uses port 3 raw pulse height, requires X AND Y, and does not require an expected channel or reconstructed track. This definition must not be assumed for Hod2019.",
            "",
            "## Channel mapping audit",
            "",
            f"The operator workbook `{mapping_path}` was read literally. Hod2019 is not direct or reverse ordered:",
            "",
            "- X physical positions 0..15 -> channels `53,61,54,62,55,63,52,60,51,59,50,58,49,57,48,56`.",
            "- Y physical positions 0..15 -> channels `37,45,38,46,39,47,36,44,35,43,34,42,33,41,32,40`.",
            "",
            "Any analysis that infers Hod2019 channel order through a generic direct/reverse rule can search the wrong channel and create an apparent efficiency loss. Event-level validation is required before attributing the loss to optics.",
            "",
            "## Geometry audit",
            "",
            "Experimental Hod2018/Hod2019 relative positions, detector separation, overlap area, physical bar dimensions, plane selection, and track projection constants were not found in the available local sources. Geometry must not be changed until those records are recovered.",
            "",
            "Meiga provides a separate NA64-mini simulation geometry with two XY modules, 16 channels per axis, 75 mm bars, 3 mm width, 1 mm active thickness, and 98.4 mm center separation. Its serialized active-hit factors are useful simulation diagnostics only:",
            "",
            "| Metric | Formula | Numerator | Denominator | Value | Maturity |",
            "| --- | --- | ---: | ---: | ---: | --- |",
        ]
    )
    for row in simulation_rows:
        lines.append(f"| {row.metric} | {row.formula} | {row.numerator} | {row.denominator} | {_fmt(row.value)} | {row.maturity} |")
    lines.extend(
        [
            "",
            "## Factorized efficiency model",
            "",
            "```text",
            "efficiency_total_sim = efficiency_geometric",
            "                     x efficiency_active_bar",
            "                     x efficiency_optical",
            "                     x efficiency_MPPC_electronic",
            "                     x efficiency_charge_threshold",
            "                     x efficiency_reconstruction",
            "```",
            "",
            "| Factor | Local status | Interpretation |",
            "| --- | --- | --- |",
            "| geometric acceptance | EXPERIMENTAL_UNAVAILABLE | Requires measured relative placement and projected tracks. |",
            "| active-bar crossing | EXPERIMENTAL_UNAVAILABLE | Meiga can report a simulation-only active-hit proxy. |",
            "| optical collection | EFFECTIVE_NUISANCE | Not separable from coupling/PDE with current inputs. |",
            f"| MPPC/electronics and Q threshold | RESPONSE_SIMULATION | MPV/SNR-compatible point gives `{_fmt(electronic_efficiency)}` conditioned on signal. |",
            "| reconstruction/offline selection | EXPERIMENTAL_UNAVAILABLE | Missing Hod2019 event-level analysis and cuts. |",
            f"| unresolved non-electronic combined factor | DIAGNOSTIC_ONLY | `{_fmt(inferred)}`; do not assign causality yet. |",
            "",
            "## Requested diagnostic maps",
            "",
            "- Produced: `figures/hod2019_literal_channel_map.png` from the operator workbook.",
            (
                "- Produced: `figures/meiga_simulated_active_bar_occupancy.png` from simulation-only Geant4 JSON."
                if simulation_rows
                else "- Unavailable: serialized Meiga `HodoscopeNA64Mini` events were not found."
            ),
            *[
                f"- {row['status'].title()}: `{row['diagnostic']}`; required input: {row['required_input']}."
                for row in diagnostics
            ],
            "",
            "## Answers",
            "",
            "A. The low Hod2019 v8 efficiency is not explained by the Q threshold in the current response model: the signal-conditioned electronic efficiency is near unity at an MPV/SNR-compatible point.",
            "",
            "B. Acceptance geometry and the experimental denominator remain plausible explanations, but cannot be tested without projected tracks and the original efficiency script/TTree.",
            "",
            "C. Channel mapping is a concrete high-priority risk. The literal Hod2019 map is interleaved and cannot be inferred from a generic rule.",
            "",
            "D. A real optical loss must not be claimed yet. Per-channel occupancy and Q distributions from experimental Hod2019 events are required.",
            "",
            "E. The reported 2.1% must currently be treated as a global reported selection efficiency with an unverified denominator, not as an intrinsic detector efficiency.",
            "",
            "## Inputs and commands",
            "",
            f"- Mapping workbook: `{mapping_path}`.",
            f"- Hod2019 event-level CSV: `{experimental_events if experimental_events else 'not available'}`.",
            f"- Meiga simulation JSON: `{meiga_json if meiga_json else 'not available'}`.",
            "",
            "```bash",
            "make hod2019-efficiency-audit",
            "```",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_audit(
    *,
    config_path: str | Path,
    mapping_xlsx: str | Path,
    output_dir: str | Path,
    experimental_events_csv: str | Path | None = None,
    meiga_json: str | Path | None = None,
    response_summary: str | Path | None = None,
) -> dict[str, Any]:
    config = load_response_config(config_path)
    output = Path(output_dir)
    figures = output / "figures"
    output.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    mapping_path = Path(mapping_xlsx)
    event_path = Path(experimental_events_csv) if experimental_events_csv else None
    meiga_path = Path(meiga_json) if meiga_json else None
    mapping = read_hodoscope_mapping(mapping_path)
    events = load_experimental_events(event_path)
    threshold = float(config["experimental_constraints"]["hod2019X"]["v8"]["natural_threshold_Q_ADCns"]["value"])
    experimental_rows = calculate_alternative_efficiencies(events, threshold)
    simulation_rows, occupancy = audit_meiga_simulation(meiga_path)
    response = _response_diagnostic(response_summary, "v8")
    _write_csv(output / "hod2019_literal_channel_map.csv", mapping)
    _write_csv(output / "experimental_alternative_efficiencies.csv", [asdict(row) for row in experimental_rows])
    _write_csv(output / "meiga_simulation_efficiency_factors.csv", [asdict(row) for row in simulation_rows])
    _write_csv(output / "meiga_simulated_active_bar_occupancy.csv", occupancy)
    _plot_channel_mapping(figures / "hod2019_literal_channel_map.png", mapping)
    if occupancy:
        _plot_simulated_occupancy(figures / "meiga_simulated_active_bar_occupancy.png", occupancy)
    else:
        (figures / "meiga_simulated_active_bar_occupancy.png").unlink(missing_ok=True)
    diagnostics = _experimental_diagnostics(output, figures, events)
    _write_csv(output / "experimental_diagnostic_status.csv", diagnostics)
    _write_csv(output / "unavailable_diagnostics.csv", [row for row in diagnostics if row["status"] == "UNAVAILABLE"])
    _write_report(
        output / "REPORT.md",
        config=config,
        mapping_path=mapping_path,
        experimental_events=event_path,
        meiga_json=meiga_path,
        experimental_rows=experimental_rows,
        simulation_rows=simulation_rows,
        diagnostics=diagnostics,
        response=response,
    )
    summary = {
        "experimental_event_level_input_available": events is not None,
        "mapping_xlsx": str(mapping_path),
        "meiga_serialized_simulation_events_available": bool(simulation_rows),
        "reported_hod2019_v8_efficiency": config["experimental_constraints"]["hod2019X"]["v8"]["efficiency_Q_natural_threshold"]["value"],
        "alternative_efficiencies": [asdict(row) for row in experimental_rows],
        "simulation_only_efficiencies": [asdict(row) for row in simulation_rows],
    }
    (output / "hod2019_efficiency_audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/hod2019_response.yaml"))
    parser.add_argument("--mapping-xlsx", type=Path, required=True)
    parser.add_argument("--experimental-events-csv", type=Path)
    parser.add_argument("--meiga-json", type=Path)
    parser.add_argument("--response-summary", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = run_audit(
        config_path=args.config,
        mapping_xlsx=args.mapping_xlsx,
        experimental_events_csv=args.experimental_events_csv,
        meiga_json=args.meiga_json,
        response_summary=args.response_summary,
        output_dir=args.output_dir,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
