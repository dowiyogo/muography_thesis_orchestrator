from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

from orchestrator.fuentes import (
    generate_beamer_backup,
    load_fuentes_summary,
    render_fuentes_markdown,
    resolve_fuentes_root,
    sync_fuentes_artifacts,
)


def _write_source(root: Path, *, with_figures: bool = True, with_chi2: bool = False) -> Path:
    directory = root / "DATA" / "results" / "fuentes_diagnostics"
    figures = directory / "figures"
    figures.mkdir(parents=True)
    metrics = [
        {"name": "rmse_g_cm3", "value": 0.12, "unit": "g/cm^3", "status": "available", "source/input": "rho_hat", "comment": "", "section": "reconstruction"},
        {"name": "mae_g_cm3", "value": 0.08, "unit": "g/cm^3", "status": "available", "source/input": "rho_hat", "comment": "", "section": "reconstruction"},
        {"name": "bias_g_cm3", "value": 0.01, "unit": "g/cm^3", "status": "available", "source/input": "rho_hat", "comment": "", "section": "reconstruction"},
        {"name": "relative_rmse", "value": 0.05, "unit": "dimensionless", "status": "available", "source/input": "rho_hat", "comment": "", "section": "reconstruction"},
        {"name": "voxel_coverage_fraction", "value": 0.9, "unit": "fraction", "status": "available", "source/input": "F", "comment": "", "section": "forward"},
        {"name": "track_coverage_fraction", "value": 0.8, "unit": "fraction", "status": "available", "source/input": "F", "comment": "", "section": "forward"},
        {"name": "gamma_rmse_g_cm2", "value": 0.02, "unit": "g/cm^2", "status": "available", "source/input": "gamma", "comment": "", "section": "forward"},
        {"name": "gamma_mae_g_cm2", "value": 0.01, "unit": "g/cm^2", "status": "available", "source/input": "gamma", "comment": "", "section": "forward"},
    ]
    if with_chi2:
        metrics.append({"name": "reduced_chi2_gamma", "value": 1.03, "unit": "dimensionless", "status": "available", "source/input": "gamma", "comment": "", "section": "forward"})
    else:
        metrics.append({"name": "reduced_chi2_gamma", "value": None, "unit": "dimensionless", "status": "future_work", "source/input": "gamma", "comment": "not serialized", "section": "forward"})
    metrics.extend(
        [
            {"name": "lambda_selected", "value": 0.7, "unit": "dimensionless", "status": "available", "source/input": "lambda sweep", "comment": "", "section": "regularization"},
            {"name": "posterior_uncertainty_status", "value": "future_work", "unit": "", "status": "future_work", "source/input": "covariance", "comment": "posterior covariance and voxel precision remain future work", "section": "regularization"},
        ]
    )
    summary = {"metadata": {}, "warnings": [], "metrics": metrics}
    (directory / "fuentes_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    (directory / "fuentes_summary.csv").write_text("name,value,unit,status,source/input,comment,section\nrmse_g_cm3,0.12,g/cm^3,available,rho_hat,,reconstruction\n", encoding="utf-8")
    (directory / "fuentes_report.md").write_text(
        "# FUENTES inversion diagnostics\n\n## [SIMULATION]\n\nSynthetic inversion diagnostic.\n\n## [ILLUSTRATIVE]\n\nDiagnostic summary only.\n\n## [FUTURE WORK]\n\n- posterior covariance and voxel-level precision remain future work unless explicitly serialized\n",
        encoding="utf-8",
    )
    (directory / "FUENTES_ARTIFACTS_MANIFEST.json").write_text(json.dumps({"generated_at": "now", "artifacts": [], "missing": []}), encoding="utf-8")
    if with_figures:
        for stem in (
            "rho_true_vs_reco_scatter",
            "rho_true_reco_maps",
            "rho_residual_map",
            "gamma_residuals",
            "voxel_coverage_histogram",
            "voxel_coverage_map",
        ):
            (figures / f"{stem}.png").write_bytes(f"{stem}-png".encode("utf-8"))
            (figures / f"{stem}.pdf").write_bytes(f"{stem}-pdf".encode("utf-8"))
    return directory


def test_load_summary_reads_json_and_preserves_statuses(tmp_path: Path) -> None:
    source = _write_source(tmp_path / "repo", with_figures=False)
    summary = load_fuentes_summary(source)
    assert summary is not None
    assert summary["metrics"][0]["name"] == "rmse_g_cm3"
    assert summary["metrics"][-1]["status"] == "future_work"


def test_sync_copies_artifacts_with_hash_manifest_and_audit(tmp_path: Path) -> None:
    source = _write_source(tmp_path / "repo", with_figures=True)
    output = tmp_path / "results" / "fuentes_diagnostics"
    deck = tmp_path / "deck"
    manifest = sync_fuentes_artifacts(tmp_path / "repo", output, deck)
    copied = output / "fuentes_summary.json"
    record = next(item for item in manifest["artifacts"] if item["destination_file"].endswith("fuentes_summary.json"))
    assert copied.exists()
    assert record["state"] == "copied"
    assert record["sha256"] == hashlib.sha256(copied.read_bytes()).hexdigest()
    assert Path(record["destination_file"]).name == "fuentes_summary.json"
    assert manifest["beamer_figures"] == ["rho_true_vs_reco_scatter", "rho_true_reco_maps", "gamma_residuals", "voxel_coverage_histogram"]
    assert (output / "FUENTES_AUDIT.md").exists()
    assert (output / "FUENTES_IMPORT_MANIFEST.json").exists()
    fragment = (deck / "sections" / "fuentes_backup_generated.tex").read_text(encoding="utf-8")
    assert r"\tagsim" in fragment
    assert "posterior covariance and voxel-level precision remain future work" in fragment
    assert (deck / "figures" / "fuentes" / "rho_true_vs_reco_scatter.png").exists()
    assert source.exists()


def test_missing_artifacts_warn_and_continue(tmp_path: Path, caplog) -> None:
    output = tmp_path / "results"
    manifest = sync_fuentes_artifacts(tmp_path / "missing-repo", output)
    assert manifest["artifacts"]
    assert any(item["state"] == "missing" for item in manifest["artifacts"])
    assert (output / "FUENTES_IMPORT_MANIFEST.json").exists()
    assert "continuing" in caplog.text.lower()


def test_missing_refresh_does_not_reuse_stale_artifacts(tmp_path: Path) -> None:
    output = tmp_path / "results"
    deck = tmp_path / "deck"
    _write_source(tmp_path / "repo", with_figures=True)
    sync_fuentes_artifacts(tmp_path / "repo", output, deck)
    assert (output / "fuentes_summary.json").exists()
    assert (deck / "sections" / "fuentes_backup_generated.tex").exists()
    manifest = sync_fuentes_artifacts(tmp_path / "missing-repo", output, deck)
    assert manifest["artifacts"]
    assert not (output / "fuentes_summary.json").exists()
    assert not (deck / "sections" / "fuentes_backup_generated.tex").exists()


def test_json_parsing_and_markdown_keep_unavailable_metrics_conservative(tmp_path: Path) -> None:
    source = _write_source(tmp_path / "repo", with_figures=False, with_chi2=False)
    markdown = render_fuentes_markdown(source, tmp_path / "REPORT.md")
    assert "## FUENTES inversion diagnostics" in markdown
    assert "fuentes_report.md" in markdown
    assert "rmse_g_cm3" in markdown
    assert "lambda_selected" in markdown
    assert "posterior_uncertainty_status" in markdown
    assert "reduced_chi2_gamma" not in markdown
    assert "future work" in markdown.lower()
    assert "posterior covariance and voxel-level precision remain future work" in markdown
    assert "not promoted to conclusions" in markdown


def test_beamer_generation_is_optional_without_figures(tmp_path: Path) -> None:
    source = _write_source(tmp_path / "repo", with_figures=False)
    deck = tmp_path / "deck"
    assert generate_beamer_backup(source, deck) == []
    assert not (deck / "sections" / "fuentes_backup_generated.tex").exists()


def test_fuentes_root_can_come_from_environment_and_paths(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("FUENTES_REPO", str(tmp_path / "env-repo"))
    assert resolve_fuentes_root() == tmp_path / "env-repo"
    monkeypatch.delenv("FUENTES_REPO", raising=False)
    paths = tmp_path / "paths.yaml"
    paths.write_text(yaml.safe_dump({"fuentes_path": str(tmp_path / "yaml-repo")}), encoding="utf-8")
    assert resolve_fuentes_root(paths_config=paths) == tmp_path / "yaml-repo"
