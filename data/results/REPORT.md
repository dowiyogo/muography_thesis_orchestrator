# Consolidated Muography Thesis Report

This report assembles detector characterization, tolerance propagation, forward modeling, FUENTES inversion, and density-space error propagation without modifying either upstream pipeline.

## Artifact Summary

| Product | Source | Shape / size | Units |
| --- | --- | --- | --- |
| Acceptance T | characterization Phase A | (16, 16) | dimensionless |
| Solid angle omega | characterization Phase A | (16, 16) | sr |
| Tolerance sigma_Omega | characterization Phase B | (16, 16) | sr |
| Sparse F | characterization Phase C-1 DDA | (256, 48000), nnz=7800 | cm |
| Observed opacity | FUENTES forward smoke pipeline | (500,) | g/cm^2 |
| Reconstructed density | FUENTES inversion | (1000,) | g/cm^3 |
| Density uncertainty | bridge stage | (1000,) | g/cm^3 |

## Default Scenario Error Comment

In the default scenario, the dominant sigma_rho contribution is `Poisson` for 1000 voxels. Mean contributions are Poisson=0.0264, D=0.02286, tilt=0.001615, xy=0.001925 g/cm^3; under the stage-05 linearization this means `Poisson` sets the practical uncertainty floor.

No voxel in this discretized field of view has a tolerance source as the largest single contribution; tolerances instead appear as a co-limiting floor at the anomaly voxel.

## Sigma_Rho Decomposition

![Five-panel sigma_rho decomposition](sigma_rho_decomposition_central_slice.png)

![Dominant noise source map](dominant_noise_source_central_slice.png)

At the anomaly voxel, the variance decomposition is:

| Component | Percent of total variance |
| --- | ---: |
| Poisson | 56.86% |
| sigma_D | 42.63% |
| sigma_tilt | 0.21% |
| sigma_xy | 0.30% |
| tolerance_total | 43.14% |

## Recovery Coverage

Mean coverage: 0.735 at 1 sigma; worst-case coverage: 0.973 at 2 sigma.

## Figure Refresh Note

The high-resolution profile `configs/thesis_scenario_hires.yaml` was attempted with a 15 min budget and was terminated during `s02_tolerance_budget` before producing a valid tolerance artifact. The refreshed sigma-rho figures in this snapshot therefore use the tractable thesis profile. The dominant-source map has zero non-Poisson-dominant voxels; tolerances are visible as a co-limiting anomaly-voxel contribution rather than as the largest single component anywhere in the field of view.

## Embedded Figures

![FUENTES true vs reconstructed density](/home/reriosto/Inversion3D_Muography/outputs/orchestrator_thesis_smoke/true_vs_reco_smoke.png)

## Maintenance Surface

- characterization `DetectorGeometry`, `forward.trajectories.fast_pair_kinematics`, `solid_angle.omega_analytical`, `tolerances.error_budget.jacobian_matrix`, `forward.voxel_grid.VoxelGrid`, and `forward.system_matrix.build_F` signatures remain compatible.
- FUENTES `scripts/muographers2026_run_smoke_test.py` keeps its CLI options and output filenames.
- FUENTES smoke densities remain kg/m^3 so the adapter converts to g/cm^3.
- FUENTES output metadata JSON files keep `lambda_prior` and `fuentes_output_dir` semantics.
