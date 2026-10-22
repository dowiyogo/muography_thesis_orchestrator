# FUENTES inversion diagnostics

## Inputs discovered

- Run folder: /home/reriosto/Inversion3D_Muography/DATA/run_01_gauss_10x10x10_vxls
- Selected phase-2 bundle: /home/reriosto/Inversion3D_Muography/DATA/run_01_gauss_10x10x10_vxls/fase_2_outputs/fase_2.2_outputs
- Selected bundle label: phase2_2
- Phase-1 volume: /home/reriosto/Inversion3D_Muography/DATA/run_01_gauss_10x10x10_vxls/fase_1_outputs/volumen_voxelizado_con_anomalia.npz
- Generated at: 2026-05-31T05:13:29Z

## [SIMULATION] Available reconstruction metrics

| name | value | unit | status | source/input |
| --- | --- | --- | --- | --- |
| rho_true_shape | [10, 10, 10] |  | available | volumen_voxelizado_con_anomalia.npz::density |
| rho_reco_shape | [10, 10, 10] |  | available | densidad_reconstruida.npz::rho_hat |
| rho_reco_min_g_cm3 | -0.201227 | g/cm^3 | available | densidad_reconstruida.npz::rho_hat |
| rho_reco_max_g_cm3 | 2.65 | g/cm^3 | available | densidad_reconstruida.npz::rho_hat |
| rho_reco_mean_g_cm3 | 0.841131 | g/cm^3 | available | densidad_reconstruida.npz::rho_hat |
| rho_reco_std_g_cm3 | 1.229099 | g/cm^3 | available | densidad_reconstruida.npz::rho_hat |
| mae_g_cm3 | 0.10192 | g/cm^3 | available | volumen_voxelizado_con_anomalia.npz::density + densidad_reconstruida.npz::rho_hat |
| rmse_g_cm3 | 0.496881 | g/cm^3 | available | volumen_voxelizado_con_anomalia.npz::density + densidad_reconstruida.npz::rho_hat |
| bias_g_cm3 | -0.091669 | g/cm^3 | available | volumen_voxelizado_con_anomalia.npz::density + densidad_reconstruida.npz::rho_hat |
| relative_rmse | 0.532676 | ratio | available | volumen_voxelizado_con_anomalia.npz::density + densidad_reconstruida.npz::rho_hat |

## [SIMULATION] Forward consistency

| name | value | unit | status | source/input |
| --- | --- | --- | --- | --- |
| n_tracks | 529 | tracks | available | matriz_F.npz::matriz_F |
| n_voxels | 1000 | voxels | available | matriz_F.npz::matriz_F |
| nnz | 5819 | nonzero_entries | available | matriz_F.npz::matriz_F |
| sparsity | 0.989 | ratio | available | matriz_F.npz::matriz_F |
| covered_voxels | 76 | voxels | available | matriz_F.npz::matriz_F |
| voxel_coverage_fraction | 0.076 | ratio | available | matriz_F.npz::matriz_F |
| track_coverage_fraction | 1 | ratio | available | matriz_F.npz::matriz_F |
| voxel_hits_per_voxel_stats | {"max": 276.0, "mean": 5.819, "median": 0.0, "min": 0.0, "p95": 21.0, "unit": "tracks_per_voxel"} | tracks_per_voxel | available | matriz_F.npz::matriz_F |
| voxels_crossed_per_track_stats | {"max": 13.0, "mean": 11.0, "median": 11.0, "min": 10.0, "p95": 12.0, "unit": "voxels_per_track"} | voxels_per_track | available | matriz_F.npz::matriz_F |
| forward_residual_norm | 1.960745e-04 | kg/m^2 | available | matriz_F.npz::matriz_F + reconstruction + gamma_obs |
| gamma_mae_g_cm2 | 1.625961e-07 | g/cm^2 | available | matriz_F.npz::matriz_F + gamma bundle |
| gamma_rmse_g_cm2 | 8.524978e-07 | g/cm^2 | available | matriz_F.npz::matriz_F + gamma bundle |
| reduced_chi2_gamma | 2.391921e-19 | ratio | available | datos_para_inversion.npz::W_gamma |

## [SIMULATION] Regularization / Bayesian diagnostics

| name | value | unit | status | source/input |
| --- | --- | --- | --- | --- |
| lambda_selected | 1.000000e-15 |  | available | densidad_reconstruida.npz::lambda_prior |
| rho_prior_value_g_cm3 |  | g/cm^3 | missing | datos_para_inversion.npz::rho_prior |
| data_misfit_norm | 1.960745e-04 | kg/m^2 | available | matriz_F.npz::matriz_F + gamma bundle |
| regularization_norm | 17.604369 | g/cm^3 | available | densidad_reconstruida.npz::rho_hat + prior |
| prior_norm | 50.280215 | g/cm^3 | available | datos_para_inversion.npz::rho_prior |

## [ILLUSTRATIVE] Smoke-test or prototype outputs
No illustrative outputs were generated in this run.

## [FUTURE WORK] Missing inputs and non-closed metrics

| name | value | unit | status | source/input |
| --- | --- | --- | --- | --- |
| rho_prior_value_g_cm3 |  | g/cm^3 | missing | datos_para_inversion.npz::rho_prior |
| true_contrast_g_cm3 |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| reco_contrast_g_cm3 |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| contrast_recovery_fraction |  | ratio | missing | volumen_voxelizado_con_anomalia.npz |
| contrast_bias_g_cm3 |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| cnr |  | ratio | missing | volumen_voxelizado_con_anomalia.npz |
| anomaly_mean_true |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| anomaly_mean_reco |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| host_mean_true |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| host_mean_reco |  | g/cm^3 | missing | volumen_voxelizado_con_anomalia.npz |
| lambda_selection_method |  |  | future_work | densidad_reconstruida.npz |
| posterior_uncertainty_status |  |  | future_work | densidad_reconstruida.npz |
| l_curve_points |  | points | future_work | missing |

## Figures generated

| figure | status | paths | comment |
| --- | --- | --- | --- |
| rho_true_vs_reco_scatter | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_true_vs_reco_scatter.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_true_vs_reco_scatter.pdf |  |
| rho_true_reco_maps | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_true_reco_maps.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_true_reco_maps.pdf |  |
| rho_residual_map | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_residual_map.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/rho_residual_map.pdf |  |
| voxel_coverage_histogram | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/voxel_coverage_histogram.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/voxel_coverage_histogram.pdf |  |
| voxel_coverage_map | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/voxel_coverage_map.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/voxel_coverage_map.pdf |  |
| gamma_residuals | generated | /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/gamma_residuals.png, /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/figures/gamma_residuals.pdf |  |
| contrast_recovery_summary | future_work |  | Required inputs were missing or not sufficiently explicit. |
| l_curve | future_work |  | Required inputs were missing or not sufficiently explicit. |
| posterior_sigma_map | future_work |  | Required inputs were missing or not sufficiently explicit. |

## Reproducibility manifest

- Manifest: /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/FUENTES_ARTIFACTS_MANIFEST.json
- Summary JSON: /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/fuentes_summary.json
- Summary CSV: /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/fuentes_summary.csv
- Report: /home/reriosto/Inversion3D_Muography/DATA/results/fuentes_diagnostics/fuentes_report.md

Downstream consumers can load `DATA/results/fuentes_diagnostics/fuentes_summary.json` for machine-readable metrics, `fuentes_report.md` for a human-readable narrative, and `figures/*.png` or `figures/*.pdf` for plots.
