# Muographers 2026 Beamer Deck

Build from this directory:

```bash
make pdf
```

The build only compiles LaTeX. It does not regenerate figures or run Python.

Optional Meiga FoM backup slides are generated before compilation with:

```bash
make -C ../../.. fom
```

The generated `sections/fom_backup_generated.tex` fragment is included only when prioritized FoM PNG files exist. Its labels preserve the upstream `[SIMULATION]`, `[ILLUSTRATIVE]`, and `[FUTURE WORK]` maturity categories.

Optional FUENTES backup slides are generated before compilation with:

```bash
make -C ../../.. fuentes
```

The generated `sections/fuentes_backup_generated.tex` fragment is included only when the curated FUENTES PNG figures exist. The backup frames stay explicit about their `[SIMULATION]` status and keep posterior covariance plus voxel-level precision as future work unless they were serialized upstream.

## Figure Sources

| Deck figure | Source |
| --- | --- |
| `sigma_rho_decomposition_central_slice.png` | `data/results/sigma_rho_decomposition_central_slice.png` |
| `dominant_noise_source_central_slice.png` | `data/results/dominant_noise_source_central_slice.png` |
| `mean_T_vs_D.png` | `/mnt/d/hodo/meiga/characterization/results/mean_T_vs_D.png` |
| `mean_Omega_vs_D.png` | `/mnt/d/hodo/meiga/characterization/results/mean_Omega_vs_D.png` |
| `map_dOmega_dD.png` | `/mnt/d/hodo/meiga/characterization/results/tolerances/map_dOmega_dD.png` |
| `map_dOmega_dtilt_x.png` | `/mnt/d/hodo/meiga/characterization/results/tolerances/map_dOmega_dtilt_x.png` |
| `map_dOmega_ddx.png` | `/mnt/d/hodo/meiga/characterization/results/tolerances/map_dOmega_ddx.png` |
| `tilt_kernel_corner_to_corner.png` | `/mnt/d/hodo/meiga/characterization/results/tolerances/tilt_kernel_corner_to_corner.png` |
| `phaseC1_borehole_distance_curve.png` | `/mnt/d/hodo/meiga/characterization/results/forward/phaseC1_borehole_distance_curve.png` |
| `phaseC1_operational_exposure_curves.png` | `/mnt/d/hodo/meiga/characterization/results/forward/phaseC1_operational_exposure_curves.png` |
| `phaseC1_frame_convention.png` | `/mnt/d/hodo/meiga/characterization/results/forward/phaseC1_frame_convention.png` |
| `hod2_strip_hits_X.png` | `/home/reriosto/na64-hod2018/plots/`; run 3661 experimental beam profile |
| `hod2_2d_hitmap.png` | `/home/reriosto/na64-hod2018/plots/`; run 3661 experimental impact map |
| `true_vs_reco_smoke.png` | FUENTES smoke-test output; simulation with CRF caveat |
| `rho_true_vs_reco_scatter.png` | `data/results/fuentes_diagnostics/figures/rho_true_vs_reco_scatter.png` |
| `rho_true_reco_maps.png` | `data/results/fuentes_diagnostics/figures/rho_true_reco_maps.png` |
| `rho_residual_map.png` | `data/results/fuentes_diagnostics/figures/rho_residual_map.png` |
| `gamma_residuals.png` | `data/results/fuentes_diagnostics/figures/gamma_residuals.png` |
| `voxel_coverage_histogram.png` | `data/results/fuentes_diagnostics/figures/voxel_coverage_histogram.png` |
| `voxel_coverage_map.png` | `data/results/fuentes_diagnostics/figures/voxel_coverage_map.png` |

## Numerical Traceability

| Claim in deck | Source artifact |
| --- | --- |
| `D = 150 mm` | `configs/thesis_scenario.yaml` |
| 75x3x1 mm bars | `configs/thesis_scenario.yaml` and characterization geometry defaults |
| `sigma_D = 0.5 mm` | `configs/thesis_scenario.yaml` |
| `sigma_tilt = 5.0 mrad` | `configs/thesis_scenario.yaml` |
| `sigma_xy = 0.5 mm` | `configs/thesis_scenario.yaml` |
| General-kernel agreement `2.33e-16`, `3.28e-16` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseB.md` |
| Tilt bias checked over `[-20, 20] mrad` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseB.md` |
| Corner-to-corner max tilt bias `0.63%` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseB.md` |
| DDA build `1.19 s`, Python reference `164.88 s`, speedup `137.98x` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseC1.md` |
| Anomaly voxel variance percentages `[ILLUSTRATIVE]` | `data/results/REPORT_thesis_scenario_v1.md`; placeholder bridge, backup only |
| Recovery coverage `73.5%`, `97.3%` `[ILLUSTRATIVE]` | `data/results/recovery_metrics.json`; synthetic integration check, backup only |
| 30-day 5-sigma range `19.5 m` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseC1.md` |
| HOD2 run-3661 efficiency `99.28%` | `/home/reriosto/na64-hod2018`; relative to S2, not cosmic-muon efficiency |
| HOD2 relative amplitudes `62/67 ADC` | `/home/reriosto/na64-hod2018`; raw SADC relative channel response |

See `FIGURES_MISSING.md` for requested figure types that do not currently exist as standalone artifacts.
