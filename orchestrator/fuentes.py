"""Import and render optional diagnostics from Inversion3D_Muography FUENTES."""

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

import yaml

LOGGER = logging.getLogger(__name__)

FUENTES_SOURCE_SCRIPT = "Inversion3D_Muography/fuentes_diagnostics/run_inversion_diagnostics.py"
FUENTES_RELATIVE_DIR = Path("DATA/results/fuentes_diagnostics")
FUENTES_BEAMER_FRAGMENT = Path("sections/fuentes_backup_generated.tex")
FUENTES_BEAMER_FIGURES = Path("figures/fuentes")
CORE_ARTIFACTS = (
    "fuentes_summary.csv",
    "fuentes_summary.json",
    "fuentes_report.md",
    "FUENTES_ARTIFACTS_MANIFEST.json",
)
CURATED_FIGURE_STEMS = (
    "rho_true_vs_reco_scatter",
    "rho_true_reco_maps",
    "rho_residual_map",
    "gamma_residuals",
    "voxel_coverage_histogram",
    "voxel_coverage_map",
)
COMPACT_METRICS = (
    "rmse_g_cm3",
    "mae_g_cm3",
    "bias_g_cm3",
    "relative_rmse",
    "voxel_coverage_fraction",
    "track_coverage_fraction",
    "gamma_rmse_g_cm2",
    "gamma_mae_g_cm2",
    "reduced_chi2_gamma",
    "lambda_selected",
    "posterior_uncertainty_status",
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, Path):
        return str(value)
    if hasattr(value, "tolist"):
        return _jsonable(value.tolist())
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            return str(value)
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _format_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        if value != value:
            return "nan"
        if abs(value) >= 1000 or (0 < abs(value) < 0.01):
            return f"{value:.6e}"
        return f"{value:.6f}".rstrip("0").rstrip(".")
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(_jsonable(value), ensure_ascii=False, sort_keys=True)
    return str(value)


def _tex_escape(text: str) -> str:
    return text.replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top-level YAML value must be a mapping")
    return data


def _source_dir_from_root(root: Path | None) -> Path | None:
    if root is None:
        return None
    candidate = Path(root).expanduser()
    if candidate.is_file():
        candidate = candidate.parent
    if candidate.name == FUENTES_RELATIVE_DIR.name and (candidate / "fuentes_report.md").exists():
        return candidate
    nested = candidate / FUENTES_RELATIVE_DIR
    if nested.exists():
        return nested
    if (candidate / "fuentes_report.md").exists() or (candidate / "fuentes_summary.json").exists():
        return candidate
    return nested


def resolve_fuentes_root(explicit_root: str | Path | None = None, paths_config: str | Path | None = None) -> Path | None:
    """Resolve the FUENTES repository from CLI, ``FUENTES_REPO``, or paths YAML."""

    if explicit_root:
        return Path(explicit_root).expanduser()
    env_root = os.environ.get("FUENTES_REPO")
    if env_root:
        return Path(env_root).expanduser()
    if paths_config:
        config = _load_yaml(Path(paths_config))
        candidate = config.get("fuentes_path") or config.get("fuentes_root")
        if candidate:
            return Path(candidate).expanduser()
    return None


def discover_fuentes_artifacts(fuentes_root: str | Path | None) -> tuple[Path | None, list[Path], list[str]]:
    """Discover curated FUENTES diagnostics without assuming every artifact exists."""

    source_dir = _source_dir_from_root(Path(fuentes_root) if fuentes_root is not None else None)
    expected = [*CORE_ARTIFACTS, *(f"figures/{stem}.{ext}" for stem in CURATED_FIGURE_STEMS for ext in ("png", "pdf"))]
    if source_dir is None or not source_dir.exists():
        return None, [], expected

    artifacts: list[Path] = []
    for relative in CORE_ARTIFACTS:
        candidate = source_dir / relative
        if candidate.is_file():
            artifacts.append(candidate)

    figure_dir = source_dir / "figures"
    found_relative: set[str] = set()
    if figure_dir.exists():
        for stem in CURATED_FIGURE_STEMS:
            for ext in ("png", "pdf"):
                candidate = figure_dir / f"{stem}.{ext}"
                relative = f"figures/{stem}.{ext}"
                if candidate.is_file():
                    artifacts.append(candidate)
                    found_relative.add(relative)
        missing_figures = [relative for relative in expected if relative.startswith("figures/") and relative not in found_relative]
    else:
        missing_figures = [relative for relative in expected if relative.startswith("figures/")]

    found_core = {path.name for path in artifacts if path.parent == source_dir}
    missing_core = [relative for relative in CORE_ARTIFACTS if relative not in found_core]
    missing = [*missing_core, *missing_figures]
    return source_dir, artifacts, missing


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return data


def _load_csv_summary(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    metrics = []
    for row in rows:
        metrics.append(
            {
                "name": row.get("name") or row.get("metric") or "",
                "value": row.get("value") or None,
                "unit": row.get("unit") or "",
                "status": row.get("status") or "",
                "source/input": row.get("source/input") or row.get("source") or "",
                "comment": row.get("comment") or row.get("note") or "",
                "section": row.get("section") or "",
            }
        )
    return {"metadata": {}, "warnings": [], "metrics": metrics}


def load_fuentes_summary(fuentes_dir: str | Path) -> dict[str, Any] | None:
    """Load the curated FUENTES summary, preferring JSON and preserving labels."""

    directory = Path(fuentes_dir)
    json_path = directory / "fuentes_summary.json"
    csv_path = directory / "fuentes_summary.csv"
    try:
        if json_path.exists():
            data = _load_json(json_path)
            if isinstance(data.get("metrics"), list):
                return data
        if csv_path.exists():
            return _load_csv_summary(csv_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        LOGGER.warning("Could not parse FUENTES summary: %s", exc)
    return None


def _copy(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != destination.resolve():
        shutil.copy2(source, destination)


def _clear_previous_import(destination: Path, beamer_dir: Path | None = None) -> None:
    manifest_path = destination / "FUENTES_IMPORT_MANIFEST.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            manifest = {}
        for item in manifest.get("artifacts", []):
            target = destination / str(item.get("destination_file", ""))
            if target.is_file():
                target.unlink()
    if beamer_dir is not None:
        fragment = beamer_dir / FUENTES_BEAMER_FRAGMENT
        if fragment.exists():
            fragment.unlink()


def _artifact_record(source: Path, destination: Path, state: str) -> dict[str, Any]:
    record = {
        "source_file": str(source),
        "destination_file": str(destination),
        "state": state,
        "imported_at": _utc_now_iso(),
        "size_bytes": None,
        "sha256": None,
    }
    if state == "copied" and destination.exists():
        record["size_bytes"] = destination.stat().st_size
        record["sha256"] = _sha256(destination)
    return record


def _source_path(source_dir: Path | None, relative: str) -> Path:
    if source_dir is None:
        return Path(relative)
    return source_dir / relative


def _destination_path(destination: Path, relative: str) -> Path:
    return destination / relative


def _compact_metric_rows(summary: dict[str, Any] | None) -> list[list[Any]]:
    metrics = {str(item.get("name", "")): item for item in (summary or {}).get("metrics", [])}
    rows: list[list[Any]] = []
    for name in COMPACT_METRICS:
        item = metrics.get(name)
        if name == "reduced_chi2_gamma" and (not item or str(item.get("status", "")).lower() != "available"):
            continue
        if not item:
            rows.append([name, "", "", "missing", ""])
            continue
        rows.append([name, item.get("value"), item.get("unit", ""), item.get("status", ""), item.get("comment", "")])
    return rows


def _beamerspecs(source_dir: Path) -> list[list[str]]:
    figures = source_dir / "figures"
    if not figures.exists():
        return []
    coverage = None
    for stem in ("voxel_coverage_histogram", "voxel_coverage_map"):
        if (figures / f"{stem}.png").exists():
            coverage = stem
            break
    specs = [
        [stem for stem in ("rho_true_vs_reco_scatter", "rho_true_reco_maps") if (figures / f"{stem}.png").exists()],
        [stem for stem in ("gamma_residuals", coverage) if stem and (figures / f"{stem}.png").exists()],
    ]
    return [spec for spec in specs if spec]


def _copy_beamer_figures(source_dir: Path, beamer_dir: Path, specs: list[list[str]]) -> None:
    for pair in specs:
        for stem in pair:
            _copy(source_dir / "figures" / f"{stem}.png", beamer_dir / FUENTES_BEAMER_FIGURES / f"{stem}.png")
            pdf = source_dir / "figures" / f"{stem}.pdf"
            if pdf.exists():
                _copy(pdf, beamer_dir / FUENTES_BEAMER_FIGURES / f"{stem}.pdf")


def generate_beamer_backup(fuentes_dir: str | Path, beamer_dir: str | Path) -> list[str]:
    """Generate up to two optional backup frames from copied FUENTES PNG figures."""

    source_dir = Path(fuentes_dir)
    deck_dir = Path(beamer_dir)
    fragment = deck_dir / FUENTES_BEAMER_FRAGMENT
    specs = _beamerspecs(source_dir)
    selected = [stem for spec in specs for stem in spec]
    if not specs:
        if fragment.exists():
            fragment.unlink()
        return []

    _copy_beamer_figures(source_dir, deck_dir, specs)
    deck_dir.mkdir(parents=True, exist_ok=True)
    lines = ["% Generated by orchestrator.fuentes; do not edit by hand."]
    for pair in specs:
        lines.extend([r"\begin{frame}{Backup: FUENTES inversion diagnostics}", r"\centering", r"\tagsim\;Synthetic inversion diagnostics"])
        for stem in pair:
            lines.extend(
                [
                    r"\begin{minipage}{0.48\textwidth}",
                    r"\centering",
                    rf"\includegraphics[width=\linewidth,height=0.31\textheight,keepaspectratio]{{fuentes/{stem}.png}}",
                    "",
                    rf"\scriptsize \tagsim\;\texttt{{{_tex_escape(stem)}}}",
                    r"\end{minipage}",
                    r"\hfill",
                ]
            )
        lines.extend(
            [
                r"\vspace{0.4em}",
                "",
                r"\scriptsize Synthetic inversion diagnostic; posterior covariance and voxel-level precision remain future work unless explicitly available.",
                r"\end{frame}",
            ]
        )
    fragment.parent.mkdir(parents=True, exist_ok=True)
    fragment.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return selected


def render_fuentes_audit(manifest: dict[str, Any], summary: dict[str, Any] | None) -> str:
    """Render the standalone FUENTES audit section used by derived products."""

    metrics = {str(item.get("name", "")): item for item in (summary or {}).get("metrics", [])}
    available = [item for item in metrics.values() if str(item.get("status", "")).lower() == "available"]
    missing = [item for item in metrics.values() if str(item.get("status", "")).lower() == "missing"]
    future = [item for item in metrics.values() if str(item.get("status", "")).lower() == "future_work"]
    imported_figures = [item for item in manifest.get("artifacts", []) if str(item.get("destination_file", "")).endswith((".png", ".pdf"))]

    lines = [
        "# FUENTES audit",
        "",
        f"Source script: `{FUENTES_SOURCE_SCRIPT}`.",
        "",
        "## Artifacts found",
        "",
    ]
    if manifest.get("artifacts"):
        lines.extend(
            f"- `{item['source_file']}` -> `{item['destination_file']}` ({item['state']}, {item.get('size_bytes') or 0} bytes, SHA256 `{item.get('sha256') or ''}`)"
            for item in manifest["artifacts"]
        )
    else:
        lines.append("- No artifacts were imported. The orchestrator continues without FUENTES diagnostics.")
    lines.extend(["", "## Artifacts missing", ""])
    if manifest.get("missing"):
        lines.extend(f"- `{item}`" for item in manifest["missing"])
    else:
        lines.append("- None.")
    lines.extend(["", "## Figures imported", ""])
    if imported_figures:
        lines.extend(f"- `{item['destination_file']}`" for item in imported_figures)
    else:
        lines.append("- None.")
    lines.extend(["", "## Metrics available", ""])
    if available:
        lines.extend(f"- `{item['name']}` = {_format_value(item.get('value'))} {item.get('unit', '')}".rstrip() for item in available)
    else:
        lines.append("- None.")
    lines.extend(["", "## Metrics missing", ""])
    if missing:
        lines.extend(f"- `{item['name']}`" for item in missing)
    else:
        lines.append("- None.")
    lines.extend(["", "## Metrics future work", ""])
    if future:
        lines.extend(f"- `{item['name']}`: {item.get('comment', '')}".rstrip() for item in future)
    else:
        lines.append("- None.")
    return "\n".join(lines) + "\n"


def render_fuentes_markdown(fuentes_dir: str | Path, report_path: str | Path) -> str:
    """Render the conservative FUENTES section used in the thesis report."""

    directory = Path(fuentes_dir)
    report = directory / "fuentes_report.md"
    summary = load_fuentes_summary(directory)
    if summary is None and not report.exists():
        return ""

    report_output = Path(report_path)
    metric_rows = _compact_metric_rows(summary)
    lines = [
        "## FUENTES inversion diagnostics",
        "",
        f"Primary source: [`fuentes_report.md`]({_relative_link(report, report_output)})" if report.exists() else "Primary source: FUENTES diagnostics summary only.",
        "",
        "The imported diagnostics keep explicit `[SIMULATION]`, `[ILLUSTRATIVE]`, and `[FUTURE WORK]` labels. Missing or future-work metrics remain open and are not promoted to conclusions.",
        "",
        "| Metric | Value | Unit | Status | Comment |",
        "| --- | ---: | --- | --- | --- |",
    ]
    if metric_rows:
        for name, value, unit, status, comment in metric_rows:
            lines.append(f"| {name} | {_format_value(value)} | {unit} | {status} | {comment} |")
    else:
        lines.append("| - | - | - | - | No compact metrics were available. |")

    if report.exists():
        report_text = report.read_text(encoding="utf-8")
        future_lines = []
        capture = False
        for line in report_text.splitlines():
            if line.startswith("## [FUTURE WORK]"):
                capture = True
                continue
            if capture and line.startswith("## "):
                break
            if capture and line.startswith("- "):
                future_lines.append(line)
        if future_lines:
            lines.extend(["", "### [FUTURE WORK]", "", *future_lines])
        lines.extend(["", "The full imported report preserves the upstream status labels and keeps posterior covariance plus voxel-level precision as future work unless explicitly serialized."])
    return "\n".join(lines) + "\n"


def sync_fuentes_artifacts(
    fuentes_root: str | Path | None,
    output_dir: str | Path,
    beamer_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Copy optional FUENTES diagnostics and write a traceability manifest."""

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    beamer_path = Path(beamer_dir) if beamer_dir is not None else None
    source_dir, _artifacts, missing = discover_fuentes_artifacts(fuentes_root)
    _clear_previous_import(destination, beamer_path)
    if source_dir is None:
        LOGGER.warning("FUENTES root is not configured; continuing without diagnostics artifacts.")
    elif not _artifacts:
        LOGGER.warning("No FUENTES diagnostics artifacts found under %s; continuing.", source_dir)

    records: list[dict[str, Any]] = []
    for relative in CORE_ARTIFACTS:
        source = _source_path(source_dir, relative)
        target = _destination_path(destination, relative)
        if source_dir is not None and (source_dir / relative).is_file():
            _copy(source, target)
            records.append(_artifact_record(source, target, "copied"))
        else:
            records.append(_artifact_record(source, target, "missing"))

    for stem in CURATED_FIGURE_STEMS:
        for ext in ("png", "pdf"):
            relative = f"figures/{stem}.{ext}"
            source = _source_path(source_dir, relative)
            target = _destination_path(destination, relative)
            if source_dir is not None and (source_dir / relative).is_file():
                _copy(source, target)
                records.append(_artifact_record(source, target, "copied"))
            else:
                records.append(_artifact_record(source, target, "missing"))

    summary = load_fuentes_summary(destination)
    selected_figures = generate_beamer_backup(destination, beamer_path) if beamer_path is not None else []
    if beamer_path is not None and not selected_figures:
        fragment = beamer_path / FUENTES_BEAMER_FRAGMENT
        if fragment.exists():
            fragment.unlink()

    manifest = {
        "aggregator": FUENTES_SOURCE_SCRIPT,
        "artifact_root": str(FUENTES_RELATIVE_DIR),
        "source_root": str(source_dir) if source_dir is not None else None,
        "destination_root": str(destination),
        "generated_at": _utc_now_iso(),
        "artifacts": records,
        "missing": missing,
        "beamer_figures": selected_figures,
    }
    (destination / "FUENTES_IMPORT_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (destination / "FUENTES_AUDIT.md").write_text(render_fuentes_audit(manifest, summary), encoding="utf-8")
    return manifest


def _relative_link(path: Path, report_path: Path) -> str:
    try:
        return str(path.relative_to(report_path.parent))
    except ValueError:
        return str(path)
