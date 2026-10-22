# Hod2019 experimental constraints for detector-response simulation

## Scope

This repository does not contain the Hod2019 Geant4 geometry, material,
optical-surface, sensitive-detector, or waveform-readout implementation. The
added model is therefore a configurable phenomenological response layer. It
does not modify detector geometry and must not be presented as a Geant4 optical
validation.

The purpose is to test whether a plausible response chain can be coherent with
the recent Hod2019X charge-integral measurements without imposing the observed
efficiency event by event.

## Experimental table

The integrated-charge values below are transcribed from `summary_charge.txt`.
That raw source file is not present in this checkout; the source identifier is
retained for traceability. Previous photon-counting SNR values are transcribed
from `summary_independent.txt`. Interpretive cautions are retained from
`NOTES.md`. The white-noise/Poisson cross-check is associated with
`summary_poisson.txt`, which is also not present in this checkout.

| Metric | hod2018X v7 | hod2018X v8 | hod2019X v7 | hod2019X v8 | Source |
| --- | ---: | ---: | ---: | ---: | --- |
| pedestal sigma Q [ADC ns] | 1712 | 87 | 1606 | 83 | `summary_charge.txt` |
| Landau MPV Q [ADC ns] | 20820 | 3764 | 20926 | 4131 | `summary_charge.txt` |
| SNR Q = MPV / sigma | 12.2 | 43.2 | 13.0 | 49.7 | `summary_charge.txt` |
| previous SNR ph | 19.7 | unavailable | 14 | 14 | `summary_independent.txt` |
| natural threshold Q [ADC ns] | 12378 | 1741 | 12513 | 2346 | `summary_charge.txt` |
| efficiency at natural Q threshold | 12.3% | 2.5% | 14.9% | 2.1% | `summary_charge.txt` |

For Hod2019X v8, the integration window uses 12 samples at 15.38 ns/sample.
The natural threshold of 2346 ADC ns is therefore approximately equivalent to
a 12.7 ADC average pulse height. These values are configuration inputs and
comparison constraints, not event-level imposed outputs.

## Response chain

The model in `orchestrator/hod2019_response.py` uses:

```text
deposited-energy proxy
  -> scintillation photons produced
  -> optical transport x coupling x MPPC PDE
  -> detected MPPC photoelectrons
  -> electronic charge scale [ADC ns / PE]
  -> pedestal fluctuation
  -> integrated Q threshold decision
```

The implementation samples:

```text
N_pe_detected ~ Binomial(N_scintillation_photons, epsilon_effective)
Q_sim_ADCns = gain_Q_ADCns_per_pe * N_pe_detected + pedestal_noise_Q
```

`epsilon_effective` is a nuisance parameter combining optical transport,
reflector and coupling losses, WLS capture where relevant, and MPPC PDE. The
available information does not support splitting those factors. Simulated
optical photons are never equated with MPPC-detected photons.

The deposited-energy proxy is Moyal-distributed as a Landau-like approximation.
It must be replaced with Hod2019 Geant4 energy deposition or optical-photon
records when that simulation becomes available.

## Parameter classification

| Parameter | Classification | Notes |
| --- | --- | --- |
| Integration window: 12 x 15.38 ns | measured configuration | Hod2019X v8 reference |
| pedestal sigma Q | measured comparison input | v7 and v8 differ strongly |
| natural Q threshold | measured comparison input | applied after simulated charge generation |
| experimental MPV Q, SNR Q, efficiency | measured constraints | used for comparison and sweep scoring |
| `epsilon_effective` | effective nuisance | transport x coupling x PDE |
| `gain_Q_ADCns_per_pe` | calibrable electronic scale | swept, not imposed event by event |
| scintillation yield | nominal proxy input | replace with validated material model |
| active fraction | diagnostic nuisance | defaults to 1.0; inferred value is reported, not imposed |

## Interpretation rules

- A narrower v8 pedestal can improve noise rejection without recovering
  physical or geometric efficiency.
- The v7 Gaussian pedestal is only a starting approximation. Its width is too
  large for a naive white-noise model and likely needs correlated baseline,
  EMI, or digitizer-condition modeling if waveform data are recovered.
- Compatibility of an effective response fit is not proof of experimental
  efficiency.
- A low inferred active fraction may absorb geometric acceptance, optical
  losses, dead channels, coupling defects, trigger definitions, or
  reconstruction selections. It is a diagnostic, not a geometry correction.

## Reproducible run

```bash
scripts/run_hod2019_response_calibration.sh
```

Outputs are written under `outputs/hod2019_response_calibration/{v7,v8}/`.
