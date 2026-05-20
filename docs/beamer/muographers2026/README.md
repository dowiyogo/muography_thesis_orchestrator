# Muographers 2026 Beamer Deck

Build from this directory:

```bash
make pdf
```

The build only compiles LaTeX. It does not regenerate figures or run Python.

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
| Anomaly voxel variance percentages | `data/results/REPORT_thesis_scenario_v1.md` |
| Recovery coverage `73.5%`, `97.3%` | `data/results/REPORT_thesis_scenario_v1.md` and `data/results/recovery_metrics.json` |
| 30-day 5-sigma range `19.5 m` | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseC1.md` |

See `FIGURES_MISSING.md` for requested figure types that do not currently exist as standalone artifacts.
