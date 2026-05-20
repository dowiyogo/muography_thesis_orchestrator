PYTHON ?= python
CONFIG ?= configs/thesis_scenario.yaml
PATHS ?= configs/paths.yaml
INTERMEDIATE := data/intermediate
RESULTS := data/results

ACC := $(INTERMEDIATE)/s01_acceptance.npz
TOL := $(INTERMEDIATE)/s02_tolerance_budget.npz
F := $(INTERMEDIATE)/s03_system_matrix.npz
OBS := $(INTERMEDIATE)/s03_observables.npz
RECO := $(INTERMEDIATE)/s04_reconstruction.npz
ERR := $(INTERMEDIATE)/s05_error_to_density.npz
REPORT := $(RESULTS)/REPORT.md

.PHONY: thesis s01 s02 s03 s04 s05 s06 clean lint test

thesis: $(REPORT)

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

$(REPORT): $(ACC) $(TOL) $(F) $(OBS) $(RECO) $(ERR)
	$(PYTHON) -m orchestrator.stages.s06_final_report --acceptance $(ACC) --tolerance $(TOL) --F $(F) --observables $(OBS) --reconstruction $(RECO) --errors $(ERR) --output $@

lint:
	ruff check orchestrator/

test:
	pytest tests/

clean:
	rm -f $(INTERMEDIATE)/*.npz $(RESULTS)/REPORT.md
