# Hod2019 efficiency-definition audit

## Executive answer

The locally available Hod2019X v8 summary reports `2.1000%` at `Q_thr = 2346 ADC ns`, but the event-level script and TTree used to compute that number are not present. Its exact numerator, denominator, cuts, X/Y coincidence rule, expected-bar matching rule, and offline selections therefore remain unverified.

The separate phenomenological response sweep gives `99.4833%` signal-conditioned electronic efficiency at an MPV/SNR-compatible point. The corresponding unresolved non-electronic factor is `2.1109%`. This is diagnostic only: it must not be assigned to geometry, optics, channel activity, trigger definition, or reconstruction until event-level data are audited.

## Experimental efficiency definitions

| Metric | Formula | Numerator | Denominator | Value | Maturity | Note |
| --- | --- | ---: | ---: | ---: | --- | --- |
| reported_efficiency_Q_natural_threshold | source summary value; denominator not serialized | unavailable | unavailable | 2.1000% | EXPERIMENTAL_REPORTED | Source `summary_charge.txt` is not present locally. |
| epsilon_trigger | hod2019 hit / total triggers | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `trigger_total`. |
| epsilon_given_hod2018 | hod2019 hit / valid Hod2018 events | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `hod2018_valid`. |
| epsilon_given_track | hod2019 hit / reconstructed tracks | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `track_reconstructed`. |
| epsilon_given_geometric_crossing | hod2019 hit / tracks crossing Hod2019 active area | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `geometric_crossing_hod2019`. |
| epsilon_charge_threshold | Hod2019 signal with Q > threshold / Hod2019 signals | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `hod2019_signal`. |
| epsilon_channel_expected | observed expected channel / tracks pointing to a known expected channel | unavailable | unavailable | unavailable | EXPERIMENTAL_UNAVAILABLE | Requires event-level Hod2019 input column `expected_channel`. |

## Available related code

The only locally available experimental efficiency implementation is `/home/reriosto/na64-hod2018/code/efficiency.C`. It is a Hod2018/HOD2 beam-test macro, not the missing Hod2019 charge-analysis script. Its formula is:

```text
n(S2_amp > 700 ADC && any HOD2X_p3 > 50 ADC && any HOD2Y_p3 > 50 ADC)
----------------------------------------------------------------------
                         n(S2_amp > 700 ADC)
```

It uses port 3 raw pulse height, requires X AND Y, and does not require an expected channel or reconstructed track. This definition must not be assumed for Hod2019.

## Channel mapping audit

The operator workbook `/mnt/d/hodo/Disposicion Correcta Hodoscopios.xlsx` was read literally. Hod2019 is not direct or reverse ordered:

- X physical positions 0..15 -> channels `53,61,54,62,55,63,52,60,51,59,50,58,49,57,48,56`.
- Y physical positions 0..15 -> channels `37,45,38,46,39,47,36,44,35,43,34,42,33,41,32,40`.

Any analysis that infers Hod2019 channel order through a generic direct/reverse rule can search the wrong channel and create an apparent efficiency loss. Event-level validation is required before attributing the loss to optics.

## Geometry audit

Experimental Hod2018/Hod2019 relative positions, detector separation, overlap area, physical bar dimensions, plane selection, and track projection constants were not found in the available local sources. Geometry must not be changed until those records are recovered.

Meiga provides a separate NA64-mini simulation geometry with two XY modules, 16 channels per axis, 75 mm bars, 3 mm width, 1 mm active thickness, and 98.4 mm center separation. Its serialized active-hit factors are useful simulation diagnostics only:

| Metric | Formula | Numerator | Denominator | Value | Maturity |
| --- | --- | ---: | ---: | ---: | --- |
| simulation_lower_x_hit | Meiga events with LOWER_X active-bar hit / generated events | 771 | 1000 | 77.1000% | SIMULATION_ONLY |
| simulation_lower_y_hit | Meiga events with LOWER_Y active-bar hit / generated events | 785 | 1000 | 78.5000% | SIMULATION_ONLY |
| simulation_upper_x_hit | Meiga events with UPPER_X active-bar hit / generated events | 770 | 1000 | 77.0000% | SIMULATION_ONLY |
| simulation_upper_y_hit | Meiga events with UPPER_Y active-bar hit / generated events | 785 | 1000 | 78.5000% | SIMULATION_ONLY |
| simulation_lower_xy_coincidence | Meiga LOWER_XY coincidence / generated events | 569 | 1000 | 56.9000% | SIMULATION_ONLY |
| simulation_upper_xy_coincidence | Meiga UPPER_XY coincidence / generated events | 568 | 1000 | 56.8000% | SIMULATION_ONLY |
| simulation_four_plane_coincidence | Meiga four-plane coincidence / generated events | 567 | 1000 | 56.7000% | SIMULATION_ONLY |

## Factorized efficiency model

```text
efficiency_total_sim = efficiency_geometric
                     x efficiency_active_bar
                     x efficiency_optical
                     x efficiency_MPPC_electronic
                     x efficiency_charge_threshold
                     x efficiency_reconstruction
```

| Factor | Local status | Interpretation |
| --- | --- | --- |
| geometric acceptance | EXPERIMENTAL_UNAVAILABLE | Requires measured relative placement and projected tracks. |
| active-bar crossing | EXPERIMENTAL_UNAVAILABLE | Meiga can report a simulation-only active-hit proxy. |
| optical collection | EFFECTIVE_NUISANCE | Not separable from coupling/PDE with current inputs. |
| MPPC/electronics and Q threshold | RESPONSE_SIMULATION | MPV/SNR-compatible point gives `99.4833%` conditioned on signal. |
| reconstruction/offline selection | EXPERIMENTAL_UNAVAILABLE | Missing Hod2019 event-level analysis and cuts. |
| unresolved non-electronic combined factor | DIAGNOSTIC_ONLY | `2.1109%`; do not assign causality yet. |

## Requested diagnostic maps

- Produced: `figures/hod2019_literal_channel_map.png` from the operator workbook.
- Produced: `figures/meiga_simulated_active_bar_occupancy.png` from simulation-only Geant4 JSON.
- Unavailable: `experimental_hod2019_occupancy`; required input: Hod2019 event-level `observed_channel`.
- Unavailable: `experimental_hod2018_occupancy_same_events`; required input: Hod2018 event-level `hod2018_observed_channel`.
- Unavailable: `projected_tracks_on_hod2019`; required input: track projections `projected_x_mm`, `projected_y_mm` and measured Hod2019 placement.
- Unavailable: `expected_vs_observed_channel_matrix`; required input: event-level `expected_channel` and `observed_channel`.
- Unavailable: `experimental_efficiency_by_channel`; required input: event-level `expected_channel` and `observed_channel`.
- Unavailable: `experimental_Q_by_channel`; required input: event-level `observed_channel` and `hod2019_q_adcns`.
- Unavailable: `missing_signal_for_expected_crossing`; required input: event-level `geometric_crossing_hod2019`, `expected_channel`, and `hod2019_signal`.

## Answers

A. The low Hod2019 v8 efficiency is not explained by the Q threshold in the current response model: the signal-conditioned electronic efficiency is near unity at an MPV/SNR-compatible point.

B. Acceptance geometry and the experimental denominator remain plausible explanations, but cannot be tested without projected tracks and the original efficiency script/TTree.

C. Channel mapping is a concrete high-priority risk. The literal Hod2019 map is interleaved and cannot be inferred from a generic rule.

D. A real optical loss must not be claimed yet. Per-channel occupancy and Q distributions from experimental Hod2019 events are required.

E. The reported 2.1% must currently be treated as a global reported selection efficiency with an unverified denominator, not as an intrinsic detector efficiency.

## Inputs and commands

- Mapping workbook: `/mnt/d/hodo/Disposicion Correcta Hodoscopios.xlsx`.
- Hod2019 event-level CSV: `not available`.
- Meiga simulation JSON: `/mnt/d/hodo/meiga/build/Applications/G4HodoscopeSimulator/output.json`.

```bash
make hod2019-efficiency-audit
```
