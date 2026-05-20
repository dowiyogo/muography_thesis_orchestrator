# Muography Thesis Orchestrator

This repository orchestrates two already validated muography pipelines, `characterization/` in Meiga and `Inversion3D_Muography` (FUENTES), through strict `.npz` data contracts and stage scripts. It does not modify either upstream codebase; it calls them as black boxes and assembles a consolidated thesis-grade markdown report.

## Architecture

```text
configs/*.yaml
   |
   v
s01 detector chars  -> AcceptanceArtifact
   |                         |
   v                         v
s02 tolerance budget -> ToleranceBudgetArtifact
   |
   +--> s05 error-to-density bridge -> ErrorPropagationArtifact

s03 forward model -> SystemMatrixArtifact from characterization
                 -> ObservablesArtifact from FUENTES subprocess
   |
   v
s04 inversion -> ReconstructionArtifact
   |
   v
s06 final report -> data/results/REPORT.md
```

## Setup

```bash
cd /home/reriosto/muography_thesis_orchestrator
python -m pip install -e .[dev]
```

Edit `configs/paths.yaml` if either upstream repository moves. `fuentes_venv` is optional and lets FUENTES run under a different interpreter.

## Scenarios

`configs/smoke_scenario.yaml` is the CI profile: small characterization grid, full DAG coverage, and fast local turnaround.

`configs/thesis_scenario.yaml` is the production report profile used for `data/results/REPORT_thesis_scenario_v1.md`: NA64/F_nominal geometry constants, `D = 150 mm`, 30-day exposure, nominal engineering tolerances, and a `40 x 40 x 30` voxel grid. It uses a tractable virtual-channel profile because the upstream Phase-B scalar tolerance kernel is CPU-bound for the full 16-channel pair matrix.

`configs/thesis_scenario_hires.yaml` keeps the full 16-channel/high-resolution profile for final-quality figures; expect a much longer runtime.

## Usage

```bash
make thesis
make thesis CONFIG=configs/smoke_scenario.yaml
```

Useful smaller targets are `make s01`, `make s03`, `make test`, and `make lint`. All intermediate handoffs are `.npz` files under `data/intermediate/`, and each stage validates its inputs and outputs.

## Validation Layers

`tests/test_tolerance_nonzero.py` guards against silently dropping tolerance terms in s05 by checking nominal tolerances produce positive `sigma_rho_tolerance_total` while all-zero tolerances produce zero.

`tests/test_end_to_end_recovery.py` is a fixed-seed synthetic recovery check. It verifies the anomaly voxel lies within the 3-sigma interval and that global 1-sigma/2-sigma coverage stays in calibrated bands.

`tests/test_thesis_scenario_smoke.py` runs the thesis scenario with a reduced voxel grid and verifies the report contains the five-panel sigma decomposition, dominant-source map, and non-negligible tolerance variance.

## Upstream Safety

The orchestrator never writes into `/home/reriosto/Inversion3D_Muography`. The only upstream characterization change made for thesis readiness is the public API promotion of `forward.trajectories.fast_pair_kinematics`, with `_fast_pair_kinematics` retained as a deprecation alias. Configuration is passed through imports for characterization and environment variables plus subprocess arguments for FUENTES.

## First-time setup

```bash
cp configs/paths.yaml.template configs/paths.yaml
# Edit configs/paths.yaml and set the absolute paths to
# your local checkouts of the Meiga and FUENTES pipelines.
```

Upstream pipeline SHAs for reproducibility are recorded in
`configs/upstream_manifest.yaml`.

## Requirements

- Python 3.10+
- `pip install -e .` (or install from `pyproject.toml`)
- A local checkout of the Meiga repository (characterization/)
- A local checkout of Inversion3D_Muography on branch
  `feature/hodoscope-na64-geometry`
- Optional: `latexmk` or `pdflatex` for recompiling the Beamer deck
