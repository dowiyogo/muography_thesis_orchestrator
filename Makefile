PYTHON ?= python
CONFIG ?= configs/thesis_scenario.yaml
PATHS ?= configs/paths.yaml
INTERMEDIATE := data/intermediate
RESULTS := data/results
FUENTES_DIR := $(RESULTS)/fuentes_diagnostics

ACC := $(INTERMEDIATE)/s01_acceptance.npz
TOL := $(INTERMEDIATE)/s02_tolerance_budget.npz
F := $(INTERMEDIATE)/s03_system_matrix.npz
OBS := $(INTERMEDIATE)/s03_observables.npz
RECO := $(INTERMEDIATE)/s04_reconstruction.npz
ERR := $(INTERMEDIATE)/s05_error_to_density.npz
REPORT := $(RESULTS)/REPORT.md
FOM_DIR := $(RESULTS)/figures_of_merit
BEAMER_DIR := docs/beamer/muographers2026

.PHONY: thesis fom fuentes hod2019-response hod2019-efficiency-audit s01 s02 s03 s04 s05 s06 clean lint test

thesis: fom fuentes $(REPORT)

fom:
	$(PYTHON) -m orchestrator.stages.s00_import_fom --paths $(PATHS) --output-dir $(FOM_DIR) --beamer-dir $(BEAMER_DIR)

fuentes:
	$(PYTHON) -m orchestrator.stages.s00_import_fuentes --paths $(PATHS) --output-dir $(FUENTES_DIR) --beamer-dir $(BEAMER_DIR)

hod2019-response:
	bash scripts/run_hod2019_response_calibration.sh

hod2019-efficiency-audit:
	bash scripts/run_hod2019_efficiency_audit.sh

s01: $(ACC)
s02: $(TOL)
s03: $(F) $(OBS)
s04: $(RECO)
s05: $(ERR)
s06: $(REPORT)

$(ACC): $(CONFIG) $(PATHS)
	$(PYTHON) -m orchestrator.stages.s01_detector_chars --config $(CONFIG) --paths $(PATHS) --output $@

$(TOL): $(ACC) $(CONFIG) $(PATHS)
	$(PYTHON) -m orchestrator.stages.s02_tolerance_budget --acceptance $(ACC) --config $(CONFIG) --paths $(PATHS) --output $@

$(F) $(OBS): $(ACC) $(CONFIG) $(PATHS)
	$(PYTHON) -m orchestrator.stages.s03_forward_model --acceptance $(ACC) --config $(CONFIG) --paths $(PATHS) --F-output $(F) --observables-output $(OBS)

$(RECO): $(OBS) $(F) $(CONFIG)
	$(PYTHON) -m orchestrator.stages.s04_inversion --observables $(OBS) --F $(F) --config $(CONFIG) --output $@

$(ERR): $(TOL) $(RECO)
	$(PYTHON) -m orchestrator.stages.s05_error_to_density --tolerance $(TOL) --reconstruction $(RECO) --output $@

$(REPORT): fom fuentes $(ACC) $(TOL) $(F) $(OBS) $(RECO) $(ERR)
	$(PYTHON) -m orchestrator.stages.s06_final_report --acceptance $(ACC) --tolerance $(TOL) --F $(F) --observables $(OBS) --reconstruction $(RECO) --errors $(ERR) --fom-dir $(FOM_DIR) --output $@

lint:
	ruff check orchestrator/

test:
	pytest tests/

clean:
	rm -f $(INTERMEDIATE)/*.npz $(RESULTS)/REPORT.md
	rm -rf $(FUENTES_DIR) docs/beamer/muographers2026/sections/fuentes_backup_generated.tex docs/beamer/muographers2026/figures/fuentes
