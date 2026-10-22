"""Phenomenological Hod2019 MPPC and integrated-charge response model.

The repository does not contain Hod2019 Geant4 optical transport. This module
therefore starts from a documented Landau-like deposited-energy proxy and keeps
the response layers explicit:

deposited energy -> scintillation photons -> effective optical/PDE binomial ->
MPPC photoelectrons -> integrated ADC charge + pedestal -> threshold decision.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import yaml
from scipy.stats import moyal

matplotlib.use("Agg")
import matplotlib.pyplot as plt


@dataclass(frozen=True)
class ResponseMetrics:
    condition: str
    epsilon_effective: float
    gain_Q_ADCns_per_pe: float
    pedestal_sigma_Q_ADCns: float
    threshold_Q_ADCns: float
    MPV_Q_ADCns: float
    SNR_Q: float
    electronic_efficiency: float
    trigger_level_efficiency: float
    pedestal_false_trigger_probability: float
    inferred_active_fraction_for_experimental_efficiency: float
    response_scale_score: float = math.nan
    score: float = math.nan
    compatible_MPV_and_SNR: bool = False
    compatible_all_constraints: bool = False


def load_config(path: str | Path) -> dict[str, Any]:
    """Load the Hod2019 response configuration."""

    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    config = data.get("hod2019_response")
    if not isinstance(config, dict):
        raise ValueError(f"{path}: missing hod2019_response mapping")
    return config


def _constraint(config: dict[str, Any], condition: str, name: str) -> float:
    return float(config["experimental_constraints"]["hod2019X"][condition][name]["value"])


def _condition_value(mapping: dict[str, Any], condition: str) -> float:
    return float(mapping[condition])


def integration_window_ns(config: dict[str, Any]) -> float:
    electronics = config["electronics"]
    return float(electronics["integration_window_samples"]) * float(electronics["sample_dt_ns"])


def _signal_photoelectrons(
    config: dict[str, Any],
    n_events: int,
    epsilon_effective: float,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Simulate the proxy energy, produced photons, and detected MPPC PEs."""

    source = config["source_proxy"]
    energy = moyal.rvs(
        loc=float(source["energy_deposit_mpv_MeV"]),
        scale=float(source["energy_deposit_scale_MeV"]),
        size=n_events,
        random_state=rng,
    )
    energy = np.maximum(energy, 0.0)
    photons = rng.poisson(energy * float(source["scintillation_photons_per_MeV"]))
    photoelectrons = rng.binomial(photons, epsilon_effective)
    mppc = config["mppc"]
    crosstalk = float(mppc.get("optical_crosstalk_probability", 0.0))
    afterpulse = float(mppc.get("afterpulse_probability", 0.0))
    if crosstalk:
        photoelectrons = photoelectrons + rng.binomial(photoelectrons, crosstalk)
    if afterpulse:
        photoelectrons = photoelectrons + rng.binomial(photoelectrons, afterpulse)
    dark_mean = float(mppc.get("dark_count_rate_Hz", 0.0)) * integration_window_ns(config) * 1e-9
    if dark_mean:
        photoelectrons = photoelectrons + rng.poisson(dark_mean, size=n_events)
    return energy, photons, photoelectrons


def _histogram_mode(values: np.ndarray, bins: int = 160) -> float:
    """Estimate the peak of a Landau-like charge distribution."""

    low, high = np.percentile(values, [0.5, 99.5])
    counts, edges = np.histogram(values, bins=bins, range=(float(low), float(high)))
    index = int(np.argmax(counts))
    return float(0.5 * (edges[index] + edges[index + 1]))


def _inferred_active_fraction(experimental_efficiency: float, electronic_efficiency: float, pedestal_false_trigger: float) -> float:
    denominator = electronic_efficiency - pedestal_false_trigger
    if abs(denominator) < 1e-12:
        return math.nan
    return float(np.clip((experimental_efficiency - pedestal_false_trigger) / denominator, 0.0, 1.0))


def simulate_response(
    config: dict[str, Any],
    condition: str,
    *,
    n_events: int | None = None,
    seed: int | None = None,
    epsilon_effective: float | None = None,
    gain_Q_ADCns_per_pe: float | None = None,
    pedestal_sigma_Q_ADCns: float | None = None,
    threshold_Q_ADCns: float | None = None,
    active_fraction: float | None = None,
) -> tuple[ResponseMetrics, dict[str, np.ndarray]]:
    """Simulate one Hod2019 response point without imposing measured efficiency."""

    n = int(n_events or config["n_events"])
    rng = np.random.default_rng(int(config["seed"] if seed is None else seed))
    epsilon = float(epsilon_effective if epsilon_effective is not None else config["optical_collection"]["epsilon_effective"])
    electronics = config["electronics"]
    gain = float(gain_Q_ADCns_per_pe if gain_Q_ADCns_per_pe is not None else _condition_value(electronics["gain_Q_ADCns_per_pe"], condition))
    sigma = float(pedestal_sigma_Q_ADCns if pedestal_sigma_Q_ADCns is not None else _condition_value(electronics["pedestal_sigma_Q_ADCns"], condition))
    threshold = float(threshold_Q_ADCns if threshold_Q_ADCns is not None else _condition_value(electronics["natural_threshold_Q_ADCns"], condition))
    fraction = float(active_fraction if active_fraction is not None else config["trigger_level"]["active_fraction"])
    if not 0.0 <= epsilon <= 1.0:
        raise ValueError("epsilon_effective must lie in [0, 1]")
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("active_fraction must lie in [0, 1]")

    energy, photons, photoelectrons = _signal_photoelectrons(config, n, epsilon, rng)
    pedestal = rng.normal(0.0, sigma, size=n)
    signal_charge = gain * photoelectrons + pedestal
    active = rng.random(n) < fraction
    trigger_charge = np.where(active, signal_charge, pedestal)
    mpv = _histogram_mode(signal_charge)
    electronic_efficiency = float(np.mean(signal_charge > threshold))
    trigger_efficiency = float(np.mean(trigger_charge > threshold))
    false_trigger = float(np.mean(pedestal > threshold))
    experimental_efficiency = _constraint(config, condition, "efficiency_Q_natural_threshold")
    metrics = ResponseMetrics(
        condition=condition,
        epsilon_effective=epsilon,
        gain_Q_ADCns_per_pe=gain,
        pedestal_sigma_Q_ADCns=sigma,
        threshold_Q_ADCns=threshold,
        MPV_Q_ADCns=mpv,
        SNR_Q=mpv / sigma,
        electronic_efficiency=electronic_efficiency,
        trigger_level_efficiency=trigger_efficiency,
        pedestal_false_trigger_probability=false_trigger,
        inferred_active_fraction_for_experimental_efficiency=_inferred_active_fraction(experimental_efficiency, electronic_efficiency, false_trigger),
    )
    arrays = {
        "energy_deposit_proxy_MeV": energy,
        "scintillation_photons": photons,
        "photoelectrons_detected": photoelectrons,
        "pedestal_Q_ADCns": pedestal,
        "signal_Q_ADCns": signal_charge,
        "trigger_Q_ADCns": trigger_charge,
    }
    return metrics, arrays


def _evaluate(config: dict[str, Any], condition: str, metrics: ResponseMetrics) -> ResponseMetrics:
    target_mpv = _constraint(config, condition, "MPV_Q_ADCns")
    target_snr = _constraint(config, condition, "SNR_Q")
    target_efficiency = _constraint(config, condition, "efficiency_Q_natural_threshold")
    tolerances = config["scan"]["compatibility_relative_tolerance"]
    rel_mpv = abs(metrics.MPV_Q_ADCns / target_mpv - 1.0)
    rel_snr = abs(metrics.SNR_Q / target_snr - 1.0)
    rel_eff = abs(metrics.trigger_level_efficiency / target_efficiency - 1.0)
    response_scale_score = rel_mpv / float(tolerances["MPV_Q"]) + rel_snr / float(tolerances["SNR_Q"])
    return ResponseMetrics(
        **{
            **metrics.__dict__,
            "response_scale_score": response_scale_score,
            "score": response_scale_score + rel_eff / float(tolerances["efficiency_Q"]),
            "compatible_MPV_and_SNR": rel_mpv <= float(tolerances["MPV_Q"]) and rel_snr <= float(tolerances["SNR_Q"]),
            "compatible_all_constraints": rel_mpv <= float(tolerances["MPV_Q"]) and rel_snr <= float(tolerances["SNR_Q"]) and rel_eff <= float(tolerances["efficiency_Q"]),
        }
    )


def scan_response(config: dict[str, Any], condition: str) -> list[ResponseMetrics]:
    """Sweep optical/electronic parameters while leaving efficiency emergent."""

    scan = config["scan"]
    points: list[ResponseMetrics] = []
    index = 0
    for epsilon in scan["epsilon_effective"]:
        for gain in scan["gain_Q_ADCns_per_pe"][condition]:
            for sigma in scan["pedestal_sigma_Q_ADCns"][condition]:
                for threshold in scan["threshold_Q_ADCns"][condition]:
                    metrics, _arrays = simulate_response(
                        config,
                        condition,
                        n_events=int(config["scan_n_events"]),
                        seed=int(config["seed"]) + index,
                        epsilon_effective=float(epsilon),
                        gain_Q_ADCns_per_pe=float(gain),
                        pedestal_sigma_Q_ADCns=float(sigma),
                        threshold_Q_ADCns=float(threshold),
                    )
                    points.append(_evaluate(config, condition, metrics))
                    index += 1
    return sorted(points, key=lambda item: item.score)


def _metric_dict(metrics: ResponseMetrics) -> dict[str, Any]:
    return dict(metrics.__dict__)


def _write_scan_csv(path: Path, points: list[ResponseMetrics]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [_metric_dict(point) for point in points]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _plot_charge(path: Path, arrays: dict[str, np.ndarray], metrics: ResponseMetrics, experimental_mpv: float) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.8), constrained_layout=True)
    ax.hist(arrays["pedestal_Q_ADCns"], bins=130, density=True, histtype="step", linewidth=1.3, label="pedestal")
    ax.hist(arrays["signal_Q_ADCns"], bins=130, density=True, histtype="step", linewidth=1.3, label="signal conditioned on active response")
    ax.hist(arrays["trigger_Q_ADCns"], bins=130, density=True, histtype="step", linewidth=1.0, label="trigger-level mixture")
    ax.axvline(metrics.threshold_Q_ADCns, color="black", linestyle="--", label="natural threshold")
    ax.axvline(experimental_mpv, color="tab:red", linestyle=":", label="experimental MPV")
    ax.set_xlabel("Integrated charge Q [ADC ns]")
    ax.set_ylabel("Density")
    ax.set_title(f"Hod2019X {metrics.condition}: configurable phenomenological charge response")
    ax.legend(fontsize=8)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _plot_scan(path: Path, points: list[ResponseMetrics], config: dict[str, Any], condition: str) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.8), constrained_layout=True)
    x = np.asarray([point.MPV_Q_ADCns for point in points])
    y = np.asarray([point.trigger_level_efficiency for point in points])
    colors = np.asarray([point.SNR_Q for point in points])
    scatter = ax.scatter(x, y, c=colors, cmap="viridis", s=22, alpha=0.8)
    ax.scatter([_constraint(config, condition, "MPV_Q_ADCns")], [_constraint(config, condition, "efficiency_Q_natural_threshold")], marker="x", s=100, color="red", label="experiment")
    ax.set_xlabel("Simulated signal MPV Q [ADC ns]")
    ax.set_ylabel("Simulated trigger-level efficiency")
    ax.set_title(f"Hod2019X {condition}: MPV-efficiency sweep, color = SNR")
    ax.legend()
    fig.colorbar(scatter, ax=ax, label="SNR_Q simulated")
    fig.savefig(path, dpi=180)
    plt.close(fig)


def _comparison_table(config: dict[str, Any], condition: str, nominal: ResponseMetrics, best_scale: ResponseMetrics) -> list[str]:
    experimental = config["experimental_constraints"]["hod2019X"][condition]
    return [
        "| Metric | Experimental | Nominal simulation | Best response-only sweep point |",
        "| --- | ---: | ---: | ---: |",
        f"| pedestal sigma Q [ADC ns] | {experimental['pedestal_sigma_Q_ADCns']['value']} | {nominal.pedestal_sigma_Q_ADCns:.4g} | {best_scale.pedestal_sigma_Q_ADCns:.4g} |",
        f"| MPV Q [ADC ns] | {experimental['MPV_Q_ADCns']['value']} | {nominal.MPV_Q_ADCns:.4g} | {best_scale.MPV_Q_ADCns:.4g} |",
        f"| SNR Q | {experimental['SNR_Q']['value']} | {nominal.SNR_Q:.4g} | {best_scale.SNR_Q:.4g} |",
        f"| natural threshold Q [ADC ns] | {experimental['natural_threshold_Q_ADCns']['value']} | {nominal.threshold_Q_ADCns:.4g} | {best_scale.threshold_Q_ADCns:.4g} |",
        f"| electronic efficiency conditioned on active response | not directly measured | {nominal.electronic_efficiency:.4%} | {best_scale.electronic_efficiency:.4%} |",
        f"| trigger-level efficiency | {experimental['efficiency_Q_natural_threshold']['value']:.4%} | {nominal.trigger_level_efficiency:.4%} | {best_scale.trigger_level_efficiency:.4%} |",
        f"| inferred effective active fraction | diagnostic only | {nominal.inferred_active_fraction_for_experimental_efficiency:.4%} | {best_scale.inferred_active_fraction_for_experimental_efficiency:.4%} |",
    ]


def _write_report(path: Path, config: dict[str, Any], condition: str, nominal: ResponseMetrics, points: list[ResponseMetrics]) -> None:
    best_joint = points[0]
    best_scale = min(points, key=lambda point: point.response_scale_score)
    response_compatible = [point for point in points if point.compatible_MPV_and_SNR]
    all_compatible = [point for point in points if point.compatible_all_constraints]
    lines = [
        f"# Hod2019X {condition} integrated-charge response calibration",
        "",
        "## Scope",
        "",
        "This is a phenomenological response study, not a Geant4 optical validation. This repository does not contain Hod2019 geometry, optical surfaces, or sensitive-detector code. The model uses a documented deposited-energy proxy and does not alter detector geometry.",
        "",
        "The response chain is: deposited-energy proxy -> scintillation photons -> effective transport/coupling/PDE binomial -> MPPC photoelectrons -> integrated ADC charge + pedestal -> threshold decision.",
        "",
        "## Experimental comparison",
        "",
        *_comparison_table(config, condition, nominal, best_scale),
        "",
        "## Sweep result",
        "",
        f"- Sweep points evaluated: {len(points)}.",
        f"- Points approximately compatible with experimental MPV and SNR: {len(response_compatible)}.",
        f"- Points approximately compatible with MPV, SNR, and trigger-level efficiency simultaneously: {len(all_compatible)}.",
        f"- Best MPV/SNR scale point: epsilon_effective={best_scale.epsilon_effective:g}, gain={best_scale.gain_Q_ADCns_per_pe:g} ADC ns/PE, pedestal sigma={best_scale.pedestal_sigma_Q_ADCns:g} ADC ns, threshold={best_scale.threshold_Q_ADCns:g} ADC ns.",
        f"- Closest joint attempt still has MPV={best_joint.MPV_Q_ADCns:.4g} ADC ns, SNR={best_joint.SNR_Q:.4g}, and trigger-level efficiency={best_joint.trigger_level_efficiency:.4%}.",
        "",
        "## Interpretation",
        "",
        "The low measured trigger-level efficiency is not imposed on simulated events. If the signal-conditioned electronics efficiency is high while the measured trigger-level efficiency remains low, the discrepancy is evidence that a response-only threshold model is incomplete. The inferred active fraction is a diagnostic nuisance parameter, not a measured geometry correction. It can absorb effects such as optical losses, geometric acceptance, inactive channels, coupling defects, trigger definitions, or unmodeled reconstruction selection.",
        "",
        "The effective optical parameter combines transport, coupling, and MPPC PDE because this checkout lacks sufficient inputs to separate them. Simulated scintillation photons are not equated with MPPC-detected photons.",
        "",
        "## Figures",
        "",
        f"- `figures/hod2019_charge_response_{condition}.png`",
        f"- `figures/hod2019_response_scan_{condition}.png`",
        "",
        "## Limitations",
        "",
        "- Replace the deposited-energy proxy with Hod2019 Geant4 energy deposition or optical-photon records when those sources are available.",
        "- Validate WLS transport, reflector losses, coupling, PDE, crosstalk, afterpulsing, and dark counts with dedicated measurements.",
        "- Model v7 correlated baseline fluctuations explicitly if waveform-level data become available; the current v7 pedestal starts with a Gaussian reference width.",
        "- Do not describe effective-fit compatibility as a demonstration of detector efficiency.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_analysis(config_path: str | Path, output_dir: str | Path, condition: str) -> dict[str, Any]:
    """Run one nominal point and sweep, producing figures and summaries."""

    config = load_config(config_path)
    output = Path(output_dir)
    figures = output / "figures"
    output.mkdir(parents=True, exist_ok=True)
    nominal, arrays = simulate_response(config, condition)
    nominal = _evaluate(config, condition, nominal)
    points = scan_response(config, condition)
    _plot_charge(figures / f"hod2019_charge_response_{condition}.png", arrays, nominal, _constraint(config, condition, "MPV_Q_ADCns"))
    _plot_scan(figures / f"hod2019_response_scan_{condition}.png", points, config, condition)
    _write_scan_csv(output / f"hod2019_response_scan_{condition}.csv", points)
    summary = {
        "condition": condition,
        "model": "energy_deposit_proxy -> scintillation photons -> effective optical/PDE binomial -> MPPC PE -> ADC ns charge + pedestal",
        "nominal": _metric_dict(nominal),
        "best_MPV_and_SNR_sweep_point": _metric_dict(min(points, key=lambda point: point.response_scale_score)),
        "closest_joint_sweep_attempt": _metric_dict(points[0]),
        "n_scan_points": len(points),
        "n_compatible_MPV_and_SNR": sum(point.compatible_MPV_and_SNR for point in points),
        "n_compatible_all_constraints": sum(point.compatible_all_constraints for point in points),
    }
    (output / f"hod2019_response_summary_{condition}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    _write_report(output / f"hod2019_response_report_{condition}.md", config, condition, nominal, points)
    return summary


def run_calibration(config_path: str | Path, output_root: str | Path) -> dict[str, Any]:
    """Run v7 and v8 studies and write one combined conservative report."""

    output = Path(output_root)
    summaries = {condition: run_analysis(config_path, output / condition, condition) for condition in ("v7", "v8")}
    lines = [
        "# Hod2019 integrated-charge response calibration",
        "",
        "## Summary",
        "",
        "The Hod2019 response study adds a configurable phenomenological detector layer. It does not alter geometry and does not impose experimental efficiency. This checkout has no Hod2019 Geant4 optical output, so deposited energy is represented by a documented proxy.",
        "",
        "| Condition | Experimental MPV Q [ADC ns] | Best scale MPV Q [ADC ns] | Experimental SNR Q | Best scale SNR Q | Experimental efficiency | Best scale electronic efficiency | Inferred active fraction | Simultaneously compatible points |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    config = load_config(config_path)
    for condition, summary in summaries.items():
        best = summary["best_MPV_and_SNR_sweep_point"]
        lines.append(
            f"| {condition} | {_constraint(config, condition, 'MPV_Q_ADCns'):.4g} | {best['MPV_Q_ADCns']:.4g} | "
            f"{_constraint(config, condition, 'SNR_Q'):.4g} | {best['SNR_Q']:.4g} | "
            f"{_constraint(config, condition, 'efficiency_Q_natural_threshold'):.4%} | {best['electronic_efficiency']:.4%} | "
            f"{best['inferred_active_fraction_for_experimental_efficiency']:.4%} | {summary['n_compatible_all_constraints']} |"
        )
    lines.extend(
        [
            "",
            "## Commands executed",
            "",
            "```bash",
            "make hod2019-response",
            "```",
            "",
            "## Produced figures",
            "",
            "- `v7/figures/hod2019_charge_response_v7.png`",
            "- `v7/figures/hod2019_response_scan_v7.png`",
            "- `v8/figures/hod2019_charge_response_v8.png`",
            "- `v8/figures/hod2019_response_scan_v8.png`",
            "",
            "## Interpretation",
            "",
            "The MPV and SNR scale can be made approximately coherent with experiment through effective optical collection/PDE and charge-gain parameters. The low experimental efficiency does not emerge from the response-only threshold model at the same points. The inferred active fraction is reported as a diagnostic nuisance parameter; it may absorb missing optical transport, geometry, inactive channels, coupling defects, trigger definitions, or reconstruction selections.",
            "",
            "## Limitations",
            "",
            "- Replace the deposited-energy proxy with Hod2019 Geant4 records when available.",
            "- Treat v7 Gaussian pedestal noise as a first approximation; correlated baseline fluctuations require waveform-level modeling.",
            "- Do not state that this effective calibration demonstrates experimental detector efficiency.",
            "",
            "Detailed condition reports:",
            "",
            "- `v7/hod2019_response_report_v7.md`",
            "- `v8/hod2019_response_report_v8.md`",
        ]
    )
    output.mkdir(parents=True, exist_ok=True)
    combined = {"model": "phenomenological Hod2019 integrated-charge response", "conditions": summaries}
    (output / "hod2019_response_calibration_summary.json").write_text(json.dumps(combined, indent=2) + "\n", encoding="utf-8")
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return combined


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/hod2019_response.yaml"))
    parser.add_argument("--condition", choices=("v7", "v8", "all"), default="v8")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = run_calibration(args.config, args.output_dir) if args.condition == "all" else run_analysis(args.config, args.output_dir, args.condition)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
