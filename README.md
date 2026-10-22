# Muography Thesis Orchestrator

This repository orchestrates two already validated muography pipelines, `characterization/` in Meiga and `Inversion3D_Muography` (FUENTES), through strict `.npz` data contracts and stage scripts. It does not modify either upstream codebase; it calls them as black boxes and assembles a consolidated thesis-grade markdown report.

## Architecture

```text
configs/*.yaml
   |
   v
s00 import optional Meiga FoM -> manifest, audit, Markdown/Beamer inputs
   |
   +--> optional FUENTES diagnostics import -> manifest, audit, Markdown/Beamer inputs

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

Useful smaller targets are `make s01`, `make s03`, `make fuentes`, `make test`, and `make lint`. All intermediate handoffs are `.npz` files under `data/intermediate/`, and each stage validates its inputs and outputs.

## Hod2019 Response Calibration

The optional Hod2019 study adds a configurable phenomenological detector-response layer without changing geometry:

```bash
make hod2019-response
```

It models deposited-energy proxy -> scintillation photons -> effective optical transport/coupling/PDE -> MPPC photoelectrons -> integrated ADC charge plus pedestal -> threshold decision. The sweep compares simulated MPV, pedestal width, SNR, and emergent efficiency against the recent v7/v8 Hod2019X constraints. It does not impose the measured `2.1%` efficiency.

See `docs/hod2019_experimental_constraints.md`. Outputs are written under `outputs/hod2019_response_calibration/`.

The follow-up efficiency-definition audit intentionally keeps the reported low efficiency separate from the electronic response model:

```bash
make hod2019-efficiency-audit
```

It reads the literal Hod2019 channel map from the operator XLSX, records which alternative experimental denominators cannot be evaluated without event-level TTrees, and exports simulation-only Meiga active-bar factors separately. See `docs/hod2019_efficiency_definition_audit.md`. Optional event input can be supplied with `HOD2019_EVENTS_CSV=/path/to/hod2019_events.csv`.

## Optional Meiga Figures Of Merit

The Meiga aggregator complements the existing Phase A/B/C and FUENTES products; it does not replace them. Run it before the orchestrator when refreshed figures of merit are available:

```bash
cd /path/to/meiga
make figures-of-merit

cd /home/reriosto/muography_thesis_orchestrator
make fom
make thesis
```

`make fom` discovers `data/results/figures_of_merit/` from the Meiga checkout configured in `configs/paths.yaml`, copies available CSV/JSON/Markdown and PNG/PDF artifacts into `data/results/figures_of_merit/`, and writes `FOM_ARTIFACTS_MANIFEST.json` plus `FOM_AUDIT.md`. It also generates optional Muographers backup slides when prioritized PNG figures exist. Missing FoM artifacts emit warnings and do not fail the thesis pipeline.

## Optional FUENTES Diagnostics

The FUENTES import layer mirrors the FoM workflow, but it reads the conservative inversion diagnostics already generated in `Inversion3D_Muography`:

```bash
cd /home/reriosto/Inversion3D_Muography
python fuentes_diagnostics/run_inversion_diagnostics.py

cd /home/reriosto/muography_thesis_orchestrator
FUENTES_REPO=/home/reriosto/Inversion3D_Muography make fuentes
make thesis
```

`make fuentes` discovers `DATA/results/fuentes_diagnostics/` from `FUENTES_REPO`, from `configs/paths.yaml`, or from `--fuentes-root`, copies the curated CSV/JSON/Markdown manifests and the PNG/PDF figures into `data/results/fuentes_diagnostics/`, writes `FUENTES_IMPORT_MANIFEST.json` plus `FUENTES_AUDIT.md`, and emits optional Beamer backup slides when figures exist. Missing FUENTES artifacts emit warnings and do not fail the thesis pipeline.

The final `REPORT.md` adds a conservative `## FUENTES inversion diagnostics` section that summarizes the imported metrics without converting missing or future-work quantities into closed results.

To override the Meiga checkout without editing `configs/paths.yaml`, set `MEIGA_REPO=/path/to/meiga` or run:

```bash
python -m orchestrator.stages.s00_import_fom \
  --meiga-root /path/to/meiga \
  --output-dir data/results/figures_of_merit \
  --beamer-dir docs/beamer/muographers2026
```

## Validation Layers

`tests/test_tolerance_nonzero.py` guards against silently dropping tolerance terms in s05 by checking nominal tolerances produce positive `sigma_rho_tolerance_total` while all-zero tolerances produce zero.

`tests/test_end_to_end_recovery.py` is a fixed-seed synthetic recovery check. It verifies the anomaly voxel lies within the 3-sigma interval and that global 1-sigma/2-sigma coverage stays in calibrated bands.

`tests/test_thesis_scenario_smoke.py` runs the thesis scenario with a reduced voxel grid and verifies the report contains the five-panel sigma decomposition, dominant-source map, and non-negligible tolerance variance.

## Upstream Safety

The orchestrator never writes into `/home/reriosto/Inversion3D_Muography`. The only upstream characterization change made for thesis readiness is the public API promotion of `forward.trajectories.fast_pair_kinematics`, with `_fast_pair_kinematics` retained as a deprecation alias. Configuration is passed through imports for characterization and environment variables plus subprocess arguments for FUENTES. Use `FUENTES_REPO` or `configs/paths.yaml` to point at the upstream `Inversion3D_Muography` checkout.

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
