# Beamer Deck Figure-of-Merit Audit

**Date:** 2026-05-30  
**Auditor:** Claude Sonnet 4.6 (automated audit for Muographers 2026 deck)  
**Scope:** `data/intermediate/*.npz`, `orchestrator/adapters/fuentes.py`, `orchestrator/stages/s05_error_to_density.py`, `tests/test_end_to_end_recovery.py`, `data/results/REPORT*.md`, `configs/*.yaml`

---

## Summary verdict

| FoM | Category | Presentable? | Evidence |
|-----|----------|--------------|----------|
| T(r), Ω(r) — acceptance and solid-angle scans | SIMULATION | ✓ Yes | `s01_acceptance.npz`; shape (16,16); units dimensionless / sr |
| σ_Ω tolerance decomposition | SIMULATION | ✓ Yes | `s02_tolerance_budget.npz`; shape (16,16); units sr |
| ∂Ω/∂ξ derivative maps | SIMULATION | ✓ Yes | characterization Phase B; `REPORT_phaseB.md` |
| Tilt-kernel bias (0.63% at ±20 mrad) | SIMULATION | ✓ Yes | characterization Phase B; `REPORT_phaseB.md` |
| General-kernel agreement at zero tilt | SIMULATION | ✓ Yes | characterization Phase B; machine-precision (2.33e-16, 3.28e-16) |
| F — DDA system matrix | SIMULATION | ✓ (with caveat) | `s03_system_matrix.npz`; shape (256,48000); **incompatible with ρ̂** — see §3 |
| DDA speedup (1.19 s vs 164.88 s, ×138) | SIMULATION | ✓ Yes | `/mnt/d/hodo/meiga/characterization/results/REPORT_phaseC1.md` |
| Borehole distance curve (5σ at 19.5 m, 30 d) | SIMULATION | ✓ Yes | characterization Phase C-1; `REPORT_phaseC1.md` |
| ρ̂ — MAP reconstruction (FUENTES smoke) | SIMULATION | ✓ with honest caveats | `s04_reconstruction.npz`; CRF=3.2%; PHYSICS_WARNING; σ_ρ̂=0 |
| **σρ decomposition (Poisson 56.86%, σ_D 42.63%)** | **ILLUSTRATIVE** | ⚠️ Only with ILLUSTRATIVE label | See §1 — artifact of zero posterior covariance |
| **Recovery coverage (73.5% at 1σ, 97.3% at 2σ)** | **ILLUSTRATIVE** | ⚠️ Only with ILLUSTRATIVE label | See §2 — synthetic unit test, fixed seed |
| SiPM I-V, gain, DCR, crosstalk | EXPERIMENTAL | ✗ Not available | SSHPASS not set; DAQ not pulled |
| Per-channel efficiency, uniformity, timing | EXPERIMENTAL | ✗ Not available | SSHPASS not set; DAQ not pulled |

---

## §1. σρ decomposition — ILLUSTRATIVE (placeholder decomposition)

**Files:** `orchestrator/adapters/fuentes.py:110`, `orchestrator/stages/s05_error_to_density.py:50–56`

### Root cause chain

1. `fuentes.py:110` sets `sigma_rho_hat = np.zeros_like(rho_g_cm3)`.  
   The FUENTES MAP inversion does not emit a posterior covariance; the adapter fills zeros.

2. `s05_error_to_density.py:50`: `base = max(sigma_rho_hat, 0.01 * |rho_hat|)`  
   With `sigma_rho_hat = 0`, every voxel gets `base = 0.01 * |rho_hat|` — i.e., **1% of the reconstructed density**.

3. Lines 51–55 then set:
   ```python
   poisson = base                                         # = 1% of |ρ̂|
   d      = base * norms["D"] / total_norm               # same base × fraction
   tilt   = base * (norms["tilt_x"]+norms["tilt_y"]) / total_norm
   xy     = base * (norms["dx"]+norms["dy"]) / total_norm
   ```
   All four components are **the same shape rescaled** by the ratio of characterization source norms from `s02`.

4. The source norms (from `s05_error_to_density.npz` metadata):

   | Source | Norm [sr] | Fraction |
   |--------|-----------|----------|
   | D      | 2.656e-6  | 93.01%   |
   | dx     | 1.119e-7  | 3.92%    |
   | dy     | 1.119e-7  | 3.92%    |
   | tilt_x | 9.383e-8  | 3.28%    |
   | tilt_y | 9.383e-8  | 3.28%    |

   The D norm dominates purely because of the geometry (Ω∝D⁻²), not because D actually drives the density uncertainty in this run.

5. The "Poisson 56.86% / σ_D 42.63%" variance percentages in the slides are computed from the squares of these components. The "Poisson" label is a misnomer — it is actually the 1% floor, not a Poisson count uncertainty.

**Conclusion:** The five-panel decomposition and the dominant-source map are an **artifact of the zero-posterior-covariance assumption plus the tolerance-norm rescaling**. They must be labeled ILLUSTRATIVE if shown at all.

---

## §2. Recovery coverage — ILLUSTRATIVE (synthetic calibration test)

**File:** `tests/test_end_to_end_recovery.py:21–94`, `data/results/recovery_metrics.json`

The values 73.5% at 1σ and 97.3% at 2σ come from a **fixed-seed synthetic unit test** (`SEED = 20260520`):
- `rho_true = 2.7 g/cm³` everywhere, single anomaly at `(7,7,5)` with `rho_true = 1.0 g/cm³`
- Perturbation: `rho_hat = rho_true + rng.normal(0, 0.011·rho_true)` — hand-tuned Gaussian, not Poisson
- Assertion bands (0.55–0.80 at 1σ, 0.85–0.99 at 2σ) were chosen to pass this specific configuration

This is a **pipeline integration test**, not a measurement of the detector's calibrated precision. The `data/results/recovery_metrics.json` values should not be shown as reconstruction results.

---

## §3. Voxelization mismatch — F and ρ̂ are incompatible

| Artifact | Shape | Voxel grid | Config |
|----------|-------|-----------|--------|
| F from characterization (`s03_system_matrix.npz`) | (256, 48000) | 40×40×30 = 48000 voxels | `thesis_scenario.yaml` n_channels=4 |
| γ_obs from FUENTES (`s03_observables.npz`) | (500,) | 500 tracks on FUENTES 10×10×10 grid | FUENTES nBars=16, max_tracks=500 |
| ρ̂ from FUENTES (`s04_reconstruction.npz`) | (1000,) | 10×10×10 = 1000 voxels | FUENTES internal grid |

The system matrix F (48000 columns) cannot multiply ρ̂ (1000 elements). They are from different voxelizations produced by different runs. The orchestrator stores them side-by-side but they are never combined in s04 (which uses only the FUENTES-internal F_smoke).

The physical model γ = F·ρ is therefore **not end-to-end consistent** in the current artifacts.

---

## §4. Bar length — RESOLVED

**Physical bar length: 75 mm** (confirmed by operator on 2026-05-30).
The abstract stated "70 mm" — this was a typo in the abstract. All config files correctly use 75 mm.
The deck now shows 75 mm without a placeholder.

---

## §5. hires run status

`configs/thesis_scenario_hires.yaml` (16 real channels, 100×100×50 voxels) was attempted and **terminated in s02 before producing a valid tolerance artifact** (confirmed by `data/results/REPORT.md` "Figure Refresh Note"). No hires FoM exist.

All current simulation FoMs use `configs/thesis_scenario.yaml`:
- `n_channels: 4` (virtual — not the physical 16×16 readout)
- `n_voxels: [40, 40, 30]` = 48000 voxels (but FUENTES uses 10×10×10 internally)

---

## §6. T definition — dimensionless, not cm²·sr

`orchestrator/contracts.py:105` defines `T` with `units_manifest = {"T": "dimensionless", "omega": "sr"}`.

The physical geometric acceptance A·Ω would have units cm²·sr, but `T` as stored is the dimensionless ratio emitted by the characterization adapter. The deck must not label `T` as "[cm²·sr]".

---

## §7. run_error_propagation_D — placeholder, not ∂ρ̂/∂D

`orchestrator/adapters/fuentes.py:120–121`:
```python
base = np.maximum(reco.sigma_rho_hat, 0.01 * np.maximum(reco.rho_hat, 1e-9))
sigma_d = base * (1.0 + float(tol))
```
`sigma_d` is `base × (1 + mean_sigma_Omega)`, not the analytic derivative ∂ρ̂/∂D from FUENTES' error-propagation module. This is a placeholder bridge, not physics.

---

## §8. Dedicated SiPM bench FoM — not available (SSHPASS not set)

SSH to `xplus@100.114.138.29` requires `$SSHPASS` to be exported in the shell before launching this audit. At audit time `SSHPASS` was empty. Dedicated component-level SiPM bench FoM (I-V, gain, DCR, crosstalk, afterpulsing, PDE) therefore remain future work.

The revised deck no longer shows internal DAQ-transfer instructions or empty `\todo{}` placeholders in the main narrative. System-level HOD2 beam efficiency and relative per-channel response are separately closed by the NA64 run-3661 material described in §10.

**Action required:** operator must export `$SSHPASS` and re-run the DAQ pull section of this task to populate the experimental slides.

---

## §9. FUENTES reconstruction quality warning

The `orchestrator_thesis_smoke` run (`nBars=16, D=150mm, max_tracks=500`) produces:
- Anomaly voxel at index 554 (grid [5,5,4]): ρ̂=2.555 g/cm³ vs ρ_true=0.0 g/cm³ (cavity)
- Contrast Recovery Factor (CRF) = 3.2% → PHYSICS_WARNING
- Only 6.7% of voxels are covered by any track

The reconstruction does not recover the cavity for this scenario. If the true-vs-reco figure is shown, it must be captioned honestly with the PHYSICS_WARNING and CRF value.

---

## Deck provenance summary (what config produced each figure)

| Figure | Config / Source | Label |
|--------|----------------|-------|
| `mean_T_vs_D.png` | characterization Phase A scan | SIMULATION |
| `mean_Omega_vs_D.png` | characterization Phase A scan | SIMULATION |
| `derivative_maps_composite.png` | characterization Phase B | SIMULATION |
| `tilt_kernel_validation.png` | characterization Phase B | SIMULATION |
| `tilt_kernel_corner_to_corner.png` | characterization Phase B | SIMULATION |
| `phaseC1_borehole_distance_curve.png` | characterization Phase C-1 | SIMULATION |
| `phaseC1_operational_exposure_curves.png` | characterization Phase C-1 | SIMULATION |
| `phaseC1_frame_convention.png` | characterization Phase C-1 | SIMULATION |
| `sigma_rho_decomposition_central_slice.png` | `thesis_scenario.yaml` (n_channels=4) + zero σ_ρ̂ | **ILLUSTRATIVE** |
| `dominant_noise_source_central_slice.png` | `thesis_scenario.yaml` (n_channels=4) + zero σ_ρ̂ | **ILLUSTRATIVE** |
| `central_result_panel.png` | `thesis_scenario.yaml` (n_channels=4) + zero σ_ρ̂ | **ILLUSTRATIVE** |
| FUENTES `true_vs_reco_smoke.png` | FUENTES nBars=16, D=150mm, max_tracks=500 | SIMULATION (PHYSICS_WARNING, CRF=3.2%) |

---

---

## §10. NA64 2018 HOD2 beam-test data (addendum 2026-05-30)

**Source:** `/home/reriosto/na64-hod2018`  
**Analysis:** R. Carrera, 25 May 2026.  
**Detector:** Hod2018 (P. Ulloa et al., Chilean team, NA64).  
**Data:** NA64 Collaboration, 2018 H4 test beam, CERN SPS, 100 GeV electron beam.  
**Reconstruction:** p348reco / p348-daq (P348/NA64, gitlab.cern.ch/P348/p348-daq).

No local ROOT file — raw data lives on CERN EOS (`/eos/experiment/na64/data/raw/2018/`).
All figures use the **committed PNGs** from `na64-hod2018/plots/`.

| FoM | Value | Units | Run | Caveat |
|-----|-------|-------|-----|--------|
| Detection efficiency | **99.28%** | % | 3661 | Relative to S2 (700 ADC); HOD2 hit = any X ∧ Y strip > 50 ADC; 100 GeV e⁻, near-normal incidence. **Not cosmic-muon efficiency.** |
| HOD2X mean amplitude | 62 ± 86 | ADC | 3661 | Raw SADC waveform; all 16 channels active; 1,277,597 entries |
| HOD2Y mean amplitude | 67 ± 60 | ADC | 3661 | Raw SADC waveform; all 16 channels active; 1,192,842 entries |
| Beam spot mean (X, Y) | (16.8, 15.3) | mm | 3661 | Nearest-neighbour position, port 3 only; Std Dev = beam width ≠ spatial resolution |
| Beam spot Std Dev (X, Y) | (5.0, 5.7) | mm | 3661 | Beam extent, not detector position resolution |
| Reconstructed 2D hits | 117,700 | events | 3661 | 2D coincidences with both X and Y strip above threshold |

**Figures in deck:**
- `hod2_2d_hitmap.png` — 2D hit map (X [mm] vs Y [mm]), port 3, nearest-neighbour assignment. EXPERIMENTAL.
- `hod2_strip_hits_X.png` — Hits per X strip (amp > 50 ADC), beam profile. EXPERIMENTAL.

**What HOD2 data closes vs leaves open:**
| Item | Status after HOD2 |
|------|------------------|
| System detection efficiency | ✓ CLOSED (99.28%, fully captioned) |
| Per-channel amplitude uniformity | ✓ CLOSED (62/67 ADC, all 16 ch active) |
| 2D imaging / active area | ✓ CLOSED (committed PNG, EXPERIMENTAL) |
| SiPM bench FoM (V_br, gain, DCR, crosstalk, PDE) | ✗ STILL OPEN (requires DAQ pull via \$SSHPASS) |
| Time resolution [ns] | ✗ STILL OPEN (no timing figure in NA64 2018 material) |
| Cosmic-muon angular efficiency | ✗ STILL OPEN (beam test ≠ muon measurement) |
| HOD2 = muography detector identity | ✗ PENDING operator confirmation |

---

## Follow-up items retained by the revised deck

1. **Bar length**: ✓ RESOLVED — 75 mm confirmed by operator.
2. **HOD2 identity**: confirm whether Hod2018 is the same physical unit as the muography detector or an evolution thereof.
3. **SiPM bench FoM** (I-V, V_br, gain, DCR, crosstalk, afterpulsing, PDE) — requires DAQ pull: `export $SSHPASS` + rsync from `xplus@100.114.138.29`.
4. **Cosmic-muon efficiency** — lab measurement with muon source; separate from beam efficiency.
5. **Time resolution [ns]** — no timing-resolution figure in NA64 2018 material; lab measurement needed.
6. **Dual-port position reconstruction** — verify combined port 3 + port 5 hit map vs port 3 only.
7. **Real σρ budget** — requires FUENTES MAP posterior covariance.
8. **Consistent voxelization** — F (48,000 voxels) ≠ ρ̂ (1,000 voxels); must share same grid.
9. **Tolerance metrology** — replace engineering-estimate σ_D, σ_tilt, σ_xy with surveyed values.
