"""Import and render optional figures-of-merit artifacts from Meiga."""

from __future__ import annotations

import csv
import hashlib
import json
import logging
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOGGER = logging.getLogger(__name__)

AGGREGATOR_SOURCE = "meiga/characterization/figures_of_merit/run_fom.py"
FOM_RELATIVE_DIR = Path("data/results/figures_of_merit")
CORE_ARTIFACTS = ("fom_summary.csv", "fom_summary.json", "fom_report.md")
PRIORITY_FIGURES = (
    "fom_vs_D",
    "tolerance_budget_bar",
    "sensitivity_range_exposure",
    "forward_operator_sparsity",
    "reconstruction_fom",
)
FIGURE_SECTIONS = {
    "fom_vs_D": ("geometric",),
    "tolerance_budget_bar": ("robustness",),
    "sensitivity_range_exposure": ("sensitivity",),
    "forward_operator_sparsity": ("forward_operator",),
    "reconstruction_fom": ("reconstruction",),
}
COMPACT_METRICS = (
    "angular_pitch",
    "sigma_theta_proxy",
    "relative_variance_contribution_D",
    "relative_variance_contribution_alpha",
    "relative_variance_contribution_xy",
    "maximum_range_at_5sigma",
    "sparsity",
    "row_nnz_mean",
    "build_time_s",
    "speedup",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _copy(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != destination.resolve():
        shutil.copy2(source, destination)


def _clear_previous_import(destination: Path) -> None:
    manifest_path = destination / "FOM_ARTIFACTS_MANIFEST.json"
    if not manifest_path.exists():
        return
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        return
    for item in manifest.get("artifacts", []):
        path = destination / str(item.get("path", ""))
        if path.is_file():
            path.unlink()


def resolve_meiga_root(
    explicit_root: str | Path | None = None,
    paths_config: str | Path | None = None,
) -> Path | None:
    """Resolve the Meiga checkout from CLI, ``MEIGA_REPO``, or paths YAML."""

    if explicit_root:
        return Path(explicit_root).expanduser()
    if os.environ.get("MEIGA_REPO"):
        return Path(os.environ["MEIGA_REPO"]).expanduser()
    if paths_config:
        import yaml

        path = Path(paths_config)
        if path.exists():
            config = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            characterization = config.get("characterization_path")
            if characterization:
                candidate = Path(characterization).expanduser()
                return candidate.parent if candidate.name == "characterization" else candidate
    return None


def discover_fom_artifacts(meiga_root: str | Path | None) -> tuple[Path | None, list[Path], list[str]]:
    """Discover known and future PNG/PDF artifacts without requiring them."""

    expected = [*CORE_ARTIFACTS, *(f"figures/{name}.png" for name in PRIORITY_FIGURES)]
    if meiga_root is None:
        return None, [], expected
    source_dir = Path(meiga_root).expanduser() / FOM_RELATIVE_DIR
    artifacts = [source_dir / name for name in CORE_ARTIFACTS if (source_dir / name).is_file()]
    figures_dir = source_dir / "figures"
    if figures_dir.exists():
        artifacts.extend(sorted(path for path in figures_dir.iterdir() if path.is_file() and path.suffix.lower() in {".png", ".pdf"}))
    found = {str(path.relative_to(source_dir)) for path in artifacts}
    missing = [name for name in expected if name not in found]
    return source_dir, artifacts, missing


def _load_csv_summary(path: Path) -> dict[str, Any]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["value"] = row.get("value") or None
    return {"metadata": {}, "warnings": [], "metrics": rows}


def load_fom_summary(fom_dir: str | Path) -> dict[str, Any] | None:
    """Load FoM JSON, falling back to CSV while preserving unavailable values."""

    directory = Path(fom_dir)
    json_path = directory / "fom_summary.json"
    csv_path = directory / "fom_summary.csv"
    try:
        if json_path.exists():
            data = json.loads(json_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("metrics"), list):
                return data
        if csv_path.exists():
            return _load_csv_summary(csv_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        LOGGER.warning("Could not parse figures-of-merit summary: %s", exc)
    return None


def _status_for_figure(summary: dict[str, Any] | None, figure: str) -> str:
    sections = set(FIGURE_SECTIONS.get(figure, ()))
    statuses = {
        str(metric.get("status", "")).upper()
        for metric in (summary or {}).get("metrics", [])
        if metric.get("section") in sections
    }
    if "ILLUSTRATIVE" in statuses:
        return "ILLUSTRATIVE"
    if "SIMULATION" in statuses:
        return "SIMULATION"
    return "FUTURE WORK"


def _tex_escape(text: str) -> str:
    return text.replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def _tex_tag(status: str) -> str:
    return {"SIMULATION": r"\tagsim", "ILLUSTRATIVE": r"\tagillus"}.get(status, r"\tagfuture")


def generate_beamer_backup(fom_dir: str | Path, beamer_dir: str | Path) -> list[str]:
    """Generate up to two optional backup frames from copied FoM PNG figures."""

    source_dir = Path(fom_dir)
    deck_dir = Path(beamer_dir)
    fragment = deck_dir / "sections" / "fom_backup_generated.tex"
    selected = [name for name in PRIORITY_FIGURES if (source_dir / "figures" / f"{name}.png").exists()][:4]
    if not selected:
        if fragment.exists():
            fragment.unlink()
        return []

    summary = load_fom_summary(source_dir)
    figure_dir = deck_dir / "figures" / "fom"
    for name in selected:
        _copy(source_dir / "figures" / f"{name}.png", figure_dir / f"{name}.png")

    lines = ["% Generated by orchestrator.stages.s00_import_fom; do not edit by hand."]
    for index in range(0, len(selected), 2):
        lines.extend([r"\begin{frame}{Backup: figures of merit}", r"\centering"])
        for name in selected[index : index + 2]:
            status = _status_for_figure(summary, name)
            lines.extend(
                [
                    r"\begin{minipage}{0.48\textwidth}",
                    r"\centering",
                    rf"\includegraphics[width=\linewidth,height=0.31\textheight,keepaspectratio]{{fom/{name}.png}}",
                    "",
                    rf"\scriptsize {_tex_tag(status)} \texttt{{{_tex_escape(name)}}}",
                    r"\end{minipage}",
                    r"\hfill",
                ]
            )
        if index + 2 >= len(selected):
            lines.extend(
                [
                    r"\vspace{0.4em}",
                    "",
                    r"\scriptsize \tagfuture Reconstruction FoMs remain open when dedicated serialized inputs are absent.",
                    "",
                    r"\scriptsize Posterior covariance and voxel-level precision are not presented as closed results.",
                ]
            )
        lines.append(r"\end{frame}")
    fragment.parent.mkdir(parents=True, exist_ok=True)
    fragment.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return selected


def render_fom_audit(manifest: dict[str, Any]) -> str:
    """Render the standalone FoM audit section used by derived products."""

    lines = [
        "# Figures of merit artifacts",
        "",
        f"Source aggregator: `{manifest['aggregator']}`.",
        "",
        "## Found",
        "",
    ]
    artifacts = manifest.get("artifacts", [])
    lines.extend(f"- `{item['path']}` ({item['size_bytes']} bytes, SHA256 `{item['sha256']}`)" for item in artifacts)
    if not artifacts:
        lines.append("- No FoM artifacts were found. The pipeline continues without optional FoM products.")
    lines.extend(["", "## Missing", ""])
    lines.extend(f"- `{path}`" for path in manifest.get("missing", []))
    if not manifest.get("missing"):
        lines.append("- None.")
    lines.extend(["", "## Used", ""])
    used = [item for item in artifacts if item.get("used_by")]
    lines.extend(f"- `{item['path']}`: {', '.join(item['used_by'])}" for item in used)
    if not used:
        lines.append("- No FoM artifacts were incorporated.")
    return "\n".join(lines) + "\n"


def sync_fom_artifacts(
    meiga_root: str | Path | None,
    output_dir: str | Path,
    beamer_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Copy optional Meiga FoM artifacts and write a traceability manifest."""

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    source_dir, artifacts, missing = discover_fom_artifacts(meiga_root)
    if source_dir is None or source_dir.resolve() != destination.resolve():
        _clear_previous_import(destination)
    if source_dir is None:
        LOGGER.warning("Meiga root is not configured; continuing without figures-of-merit artifacts.")
    elif not artifacts:
        LOGGER.warning("No figures-of-merit artifacts found under %s; continuing.", source_dir)
    for path in missing:
        LOGGER.warning("Optional figures-of-merit artifact is missing: %s", path)

    records = []
    available = {str(path.relative_to(source_dir)) for path in artifacts}
    for source in artifacts:
        relative = source.relative_to(source_dir)
        target = destination / relative
        _copy(source, target)
        used_by = []
        if str(relative) == "fom_report.md" or str(relative) == "fom_summary.json":
            used_by.append("markdown_report")
        if str(relative) == "fom_summary.csv" and "fom_summary.json" not in available:
            used_by.append("markdown_report")
        records.append(
            {
                "path": str(relative),
                "origin": str(FOM_RELATIVE_DIR / relative),
                "copied_at": datetime.now(timezone.utc).isoformat(),
                "size_bytes": target.stat().st_size,
                "sha256": _sha256(target),
                "used_by": used_by,
            }
        )

    selected = generate_beamer_backup(destination, beamer_dir) if beamer_dir else []
    selected_paths = {f"figures/{name}.png" for name in selected}
    for record in records:
        if record["path"] in selected_paths:
            record["used_by"].append("beamer_backup")

    manifest = {
        "aggregator": AGGREGATOR_SOURCE,
        "artifact_root": str(FOM_RELATIVE_DIR),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "artifacts": records,
        "missing": missing,
        "beamer_figures": selected,
    }
    (destination / "FOM_ARTIFACTS_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (destination / "FOM_AUDIT.md").write_text(render_fom_audit(manifest), encoding="utf-8")
    return manifest


def _relative_link(path: Path, report_path: Path) -> str:
    try:
        return str(path.relative_to(report_path.parent))
    except ValueError:
        return str(path)


def _future_work(report_text: str) -> list[str]:
    lines = report_text.splitlines()
    try:
        start = lines.index("## [FUTURE WORK]") + 1
    except ValueError:
        return []
    future = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        if line.startswith("- "):
            future.append(line)
    return future


def _compact_metrics(summary: dict[str, Any]) -> list[dict[str, Any]]:
    metrics = summary.get("metrics", [])
    selected = []
    for name in COMPACT_METRICS:
        item = next((metric for metric in metrics if metric.get("metric") == name and metric.get("value") is not None), None)
        if item:
            selected.append(item)
    return selected


def render_fom_markdown(fom_dir: str | Path, report_path: str | Path) -> str:
    """Render an optional conservative Markdown section from copied artifacts."""

    directory = Path(fom_dir)
    report = directory / "fom_report.md"
    summary = load_fom_summary(directory)
    if not report.exists() or summary is None:
        return ""
    report_output = Path(report_path)
    lines = [
        "## Figures of merit summary",
        "",
        f"Primary source: [`fom_report.md`]({_relative_link(report, report_output)}), generated by `{AGGREGATOR_SOURCE}`.",
        "",
        "The imported table below includes available metrics only and preserves the aggregator maturity labels. Missing metrics remain unavailable; they are not converted into conclusions.",
        "",
        "| Section | Scope | Metric | Value | Unit | Maturity |",
        "| --- | --- | --- | ---: | --- | --- |",
    ]
    for item in _compact_metrics(summary):
        lines.append(f"| {item.get('section', '')} | {item.get('scope', '')} | {item.get('metric', '')} | {item.get('value')} | {item.get('unit', '')} | [{str(item.get('status', '')).upper()}] |")
    if len(lines) == 8:
        lines.append("| - | - | No available compact metrics | - | - | - |")
    future = _future_work(report.read_text(encoding="utf-8"))
    if future:
        lines.extend(["", "### [FUTURE WORK]", "", *future])
    lines.extend(["", "The full imported report retains the complete `[SIMULATION]`, `[ILLUSTRATIVE]`, and `[FUTURE WORK]` sections."])
    return "\n".join(lines) + "\n"
