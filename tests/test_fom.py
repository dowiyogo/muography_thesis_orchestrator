from __future__ import annotations

import hashlib
import json

from orchestrator.fom import (
    generate_beamer_backup,
    load_fom_summary,
    render_fom_markdown,
    resolve_meiga_root,
    sync_fom_artifacts,
)


def _write_source(root, with_figures: bool = True):
    directory = root / "data" / "results" / "figures_of_merit"
    directory.mkdir(parents=True)
    metrics = [
        {"section": "geometric", "scope": "D=150 mm", "metric": "angular_pitch", "value": 13.3, "unit": "mrad", "status": "SIMULATION", "source": "scan.csv", "note": ""},
        {"section": "geometric", "scope": "D=150 mm", "metric": "median_omega", "value": None, "unit": "sr", "status": "SIMULATION", "source": "scan.csv", "note": "not stored"},
        {"section": "sensitivity", "scope": "30 days", "metric": "maximum_range_at_5sigma", "value": 18.2, "unit": "m", "status": "ILLUSTRATIVE", "source": "phase_c.md", "note": "synthetic"},
    ]
    (directory / "fom_summary.json").write_text(json.dumps({"metadata": {}, "warnings": [], "metrics": metrics}), encoding="utf-8")
    (directory / "fom_summary.csv").write_text("section,scope,metric,value,unit,status,source,note\ngeometric,D=150 mm,angular_pitch,13.3,mrad,SIMULATION,scan.csv,\n", encoding="utf-8")
    (directory / "fom_report.md").write_text(
        "# Figures of merit\n\n## [SIMULATION]\n\nGeometry metrics.\n\n## [ILLUSTRATIVE]\n\nSynthetic sensitivity metrics.\n\n## [FUTURE WORK]\n\n- Serialize posterior covariance before reporting voxel-level precision.\n",
        encoding="utf-8",
    )
    if with_figures:
        figures = directory / "figures"
        figures.mkdir()
        for name in ("fom_vs_D", "sensitivity_range_exposure"):
            (figures / f"{name}.png").write_bytes(f"{name}-png".encode())
            (figures / f"{name}.pdf").write_bytes(f"{name}-pdf".encode())
    return directory


def test_sync_copies_artifacts_with_hash_manifest_and_audit(tmp_path):
    source = _write_source(tmp_path / "meiga")
    output = tmp_path / "results" / "figures_of_merit"
    deck = tmp_path / "deck"
    manifest = sync_fom_artifacts(tmp_path / "meiga", output, deck)
    copied = output / "fom_summary.json"
    record = next(item for item in manifest["artifacts"] if item["path"] == "fom_summary.json")
    assert copied.exists()
    assert record["sha256"] == hashlib.sha256(copied.read_bytes()).hexdigest()
    assert record["origin"] == "data/results/figures_of_merit/fom_summary.json"
    assert "markdown_report" in record["used_by"]
    assert manifest["beamer_figures"] == ["fom_vs_D", "sensitivity_range_exposure"]
    assert "Figures of merit artifacts" in (output / "FOM_AUDIT.md").read_text(encoding="utf-8")
    fragment = (deck / "sections" / "fom_backup_generated.tex").read_text(encoding="utf-8")
    assert r"\tagsim" in fragment
    assert r"\tagillus" in fragment
    assert r"\tagfuture" in fragment
    assert (deck / "figures" / "fom" / "fom_vs_D.png").exists()
    assert source.exists()


def test_missing_artifacts_warn_and_continue(tmp_path, caplog):
    output = tmp_path / "results"
    manifest = sync_fom_artifacts(tmp_path / "missing-meiga", output)
    assert manifest["artifacts"] == []
    assert "fom_summary.json" in manifest["missing"]
    assert (output / "FOM_ARTIFACTS_MANIFEST.json").exists()
    assert "continuing" in caplog.text


def test_missing_refresh_does_not_reuse_stale_artifacts(tmp_path):
    output = tmp_path / "results"
    deck = tmp_path / "deck"
    _write_source(tmp_path / "meiga")
    sync_fom_artifacts(tmp_path / "meiga", output, deck)
    assert (output / "fom_summary.json").exists()
    assert (deck / "sections" / "fom_backup_generated.tex").exists()
    manifest = sync_fom_artifacts(tmp_path / "missing-meiga", output, deck)
    assert manifest["artifacts"] == []
    assert not (output / "fom_summary.json").exists()
    assert not (deck / "sections" / "fom_backup_generated.tex").exists()


def test_json_parsing_and_markdown_keep_unavailable_metrics_conservative(tmp_path):
    output = _write_source(tmp_path / "meiga", with_figures=False)
    summary = load_fom_summary(output)
    assert summary is not None
    assert summary["metrics"][1]["value"] is None
    markdown = render_fom_markdown(output, tmp_path / "REPORT.md")
    assert "## Figures of merit summary" in markdown
    assert "[SIMULATION]" in markdown
    assert "[ILLUSTRATIVE]" in markdown
    assert "median_omega" not in markdown
    assert "Serialize posterior covariance" in markdown
    assert "not converted into conclusions" in markdown


def test_beamer_generation_is_optional_without_figures(tmp_path):
    output = _write_source(tmp_path / "meiga", with_figures=False)
    deck = tmp_path / "deck"
    assert generate_beamer_backup(output, deck) == []
    assert not (deck / "sections" / "fom_backup_generated.tex").exists()


def test_meiga_root_can_come_from_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("MEIGA_REPO", str(tmp_path / "meiga"))
    assert resolve_meiga_root() == tmp_path / "meiga"
