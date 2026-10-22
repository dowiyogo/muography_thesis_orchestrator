# Muographers 2026 Beamer Review Notes

**Date:** 2026-05-30  
**Final PDF:** `data/results/beamer/muographers2026_rios.pdf`  
**Final page count:** 28  
**Build status:** successful; no LaTeX errors and no `Overfull`/`Underfull` boxes.

## 1. Files reviewed

### Beamer sources

- `docs/beamer/muographers2026/main.tex`
- `docs/beamer/muographers2026/sections/01_motivation.tex`
- `docs/beamer/muographers2026/sections/02_detector.tex`
- `docs/beamer/muographers2026/sections/03_sipm_fom.tex`
- `docs/beamer/muographers2026/sections/03_characterization.tex`
- `docs/beamer/muographers2026/sections/04_tolerances.tex`
- `docs/beamer/muographers2026/sections/05_forward_inversion.tex`
- `docs/beamer/muographers2026/sections/06_central_result.tex`
- `docs/beamer/muographers2026/sections/07_limitations.tex`
- `docs/beamer/muographers2026/sections/08_conclusions.tex`
- `docs/beamer/muographers2026/detector_schematic.tex`
- `docs/beamer/muographers2026/README.md`
- `docs/beamer/muographers2026/FIGURES_MISSING.md`
- `docs/beamer/muographers2026/Makefile`

### Evidence and ledgers

- `data/results/AUDIT_for_beamer.md`
- `data/results/REPORT.md`
- `data/results/REPORT_thesis_scenario_v1.md`
- `data/results/recovery_metrics.json`
- `configs/thesis_scenario.yaml`
- `configs/thesis_scenario_hires.yaml`

### Relevant scripts

- `orchestrator/adapters/characterization.py`
- `orchestrator/adapters/fuentes.py`
- `orchestrator/stages/s02_tolerance_budget.py`
- `orchestrator/stages/s03_forward_model.py`
- `orchestrator/stages/s05_error_to_density.py`
- `orchestrator/stages/s06_final_report.py`
- `tests/test_end_to_end_recovery.py`

## 2. Main changes

- Reframed the subtitle around experimental heritage and the path toward muography.
- Added explicit provenance tags: `[EXPERIMENTAL]`, `[SIMULATION]`, `[DESIGN]`, `[ONGOING]`, `[FUTURE WORK]`, and `[ILLUSTRATIVE]`.
- Rewrote the NA64 opening as experimental heritage, without claiming completed muography validation.
- Replaced the visible HOD2 identity TODO with a discreet lineage caveat.
- Split run-3661 efficiency and relative channel response into separate experimental slides.
- Kept `99.28%`, run `3661`, `62/67 ADC`, 16 active X + 16 active Y channels, the 2D map, and `75 mm` bar length.
- Made the 2D-map caveat explicit: Std Dev is beam-spot width, not detector spatial resolution.
- Removed the empty SiPM bench slide from the main flow and replaced it with a concise backup plan.
- Recast MAP and FUENTES material as an implemented prototype and smoke test, without field-readiness claims.
- Moved placeholder posterior-density uncertainty material to backup and added an analysis roadmap in the main flow.
- Replaced the dense limitations slide with a balanced current-characterization status slide.
- Shortened footer metadata to remove repeated Beamer footer overflow.

## 3. Slide-by-slide audit

| Page | Slide | Classification | Review action |
| --- | --- | --- | --- |
| 1 | Title | REWRITE | Subtitle now matches the defensible experimental-to-muography story. |
| 2 | Experimental heritage from NA64 | REWRITE / NEEDS CAVEAT | Keeps NA64 context; states lineage and pending exact unit identity. |
| 3 | Why compact muography? | REWRITE | Removes unsupported precision-floor headline; retains motivation. |
| 4 | Beam-test system efficiency: 99.28% | REWRITE / NEEDS CAVEAT | Closed experimental result; explicitly not cosmic-muon efficiency. |
| 5 | Relative response across active channels | REWRITE / NEEDS CAVEAT | Shows 16 active X + 16 active Y channels and 62/67 ADC as relative response, not absolute calibration. |
| 6 | 2D hit map: active-area imaging | REWRITE / NEEDS CAVEAT | Keeps map and mandatory beam-width caveat; dual-port check marked ongoing. |
| 7 | From NA64 heritage to a muography detector concept | REWRITE / NEEDS CAVEAT | Uses detector-lineage language, not exact-hardware identity. |
| 8 | Compact interleaved hodoscope geometry | REWRITE | Presents 75 x 3 x 1 mm bars and interleaving as design. |
| 9 | Simulation inputs for geometry studies | REWRITE / NEEDS CAVEAT | Labels tolerances as engineering estimates, not surveyed values. |
| 10 | Existing analysis workflow and follow-up | REWRITE | Separates implemented simulation path from uncertainty follow-up. |
| 11 | From muon tracks to acceptance | KEEP | Traceable simulation result with units clarified. |
| 12 | Solid angle scan | REWRITE | Removes visible extraction TODO; presents only traceable scan trend. |
| 13 | General-orientation kernel validation | KEEP | Traceable simulation validation. |
| 14 | First-order tolerance formalism | REWRITE | Stops before claiming completed density propagation. |
| 15 | Derivative maps | KEEP | Traceable Phase-B simulation output. |
| 16 | Tilt kernel bias check | KEEP | Traceable simulated stress test. |
| 17 | Sparse DDA forward operator | KEEP / NEEDS CAVEAT | Keeps traceable speedup and benchmark context as simulation. |
| 18 | MAP inversion workflow: implemented prototype | REWRITE / NEEDS CAVEAT | Labels shared-grid and posterior covariance as ongoing. |
| 19 | Smoke-test reconstruction output | REWRITE / NEEDS CAVEAT | States CRF=3.2% does not recover cavity contrast in this benchmark. |
| 20 | Sensitivity at 5 sigma: operational range | REWRITE / NEEDS CAVEAT | Keeps 19.5 m only as a stated simulation benchmark. |
| 21 | Toward a consistent density-reconstruction model | REWRITE | Replaces placeholder uncertainty claims with a roadmap. |
| 22 | Current characterization status | REWRITE | Leads with measured and simulated achievements; future work remains concise. |
| 23 | Compactness as a design direction | REWRITE / NEEDS CAVEAT | Avoids claiming validated borehole deployment. |
| 24 | Take-home messages | REWRITE | Summary now prioritizes reproducible achievements. |
| 25 | Backup: SiPM bench characterization plan | MOVE TO BACKUP/FUTURE | Planned component-level measurements only; no empty TODO fields. |
| 26 | Backup: illustrative uncertainty-propagation prototype | MOVE TO BACKUP/FUTURE / NEEDS CAVEAT | Placeholder density-uncertainty bridge retained only for questions. |
| 27 | Backup: synthetic integration check | MOVE TO BACKUP/FUTURE / NEEDS CAVEAT | Regression-test coverage retained only as illustrative backup. |
| 28 | Backup: parameters and provenance | KEEP | Parameter traceability retained. |

## 4. Claims corrected or softened

- NA64 HOD2 validates detector response under controlled beam conditions; it does not prove muography performance.
- HOD2 and the muography prototype are described as the same detector lineage; exact hardware identity/evolution remains under confirmation.
- `99.28%` is beam-test system efficiency relative to S2 for run `3661`, not cosmic-muon efficiency.
- `62/67 ADC` are relative raw-SADC response means, not a complete absolute SiPM calibration.
- The 2D map Std Dev is beam-spot width / impact-distribution width, not intrinsic detector spatial resolution.
- Timing resolution is not presented as an extracted NA64 result.
- Engineering tolerances are simulation inputs from configuration, not surveyed detector constants.
- The FUENTES result is a smoke-test reconstruction output; CRF=`3.2%` is disclosed.
- `19.5 m` is a Phase-C1 simulation benchmark under the stated scenario, not measured field reach.
- Posterior MAP covariance, final voxel-level density precision, and consistent shared-grid inversion are not presented as closed results.

## 5. Material moved to backup or removed from the main narrative

- SiPM empty-value slide: replaced by a backup characterization plan.
- Internal `SSHPASS` / `rsync` transfer instructions: removed from slides.
- Placeholder density-uncertainty decomposition: moved to backup and marked `[ILLUSTRATIVE]`.
- Fixed-seed synthetic coverage values: moved to backup and described as regression-test output.
- Large central limitations wall: replaced with a concise status slide.

## 6. Remaining follow-up items

### Necessary future work

- Dedicated SiPM bench measurements: `V_br`, gain, DCR, optical crosstalk, and PDE.
- Dedicated cosmic-muon efficiency measurement for the final muography configuration.
- Spatial and timing resolution measurements.
- Physical-assembly metrology.
- Shared-grid reconstruction validation and MAP posterior-covariance propagation.

### Pending confirmation

- Exact HOD2 / muography-prototype hardware identity or evolution.
- Combined dual-port position reconstruction check.

### Removed from the main narrative

- Internal DAQ pull instructions.
- Placeholder Poisson / geometry percentage headlines.
- Synthetic integration-test coverage as a central result.
- Voxelization mismatch as a dominant presentation theme; it remains visible in the analysis roadmap and backup provenance.

## 7. Build commands

```bash
cd docs/beamer/muographers2026
make clean
make pdf
cp main.pdf ../../../data/results/beamer/muographers2026_rios.pdf
```

The existing `Makefile` ran `pdflatex -interaction=nonstopmode -halt-on-error main.tex` twice because `latexmk` was not available.

## 8. Final PDF state

- Final artifact: `data/results/beamer/muographers2026_rios.pdf`
- Final pages: `28`
- Build errors: none
- Layout overflow: none
- Remaining non-fatal warnings: Computer Modern sans-serif font fallback and one appendix-bookmark `hyperref` warning.
