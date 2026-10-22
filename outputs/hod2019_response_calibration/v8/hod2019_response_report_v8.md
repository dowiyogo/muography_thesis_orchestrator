# Hod2019X v8 integrated-charge response calibration

## Scope

This is a phenomenological response study, not a Geant4 optical validation. This repository does not contain Hod2019 geometry, optical surfaces, or sensitive-detector code. The model uses a documented deposited-energy proxy and does not alter detector geometry.

The response chain is: deposited-energy proxy -> scintillation photons -> effective transport/coupling/PDE binomial -> MPPC photoelectrons -> integrated ADC charge + pedestal -> threshold decision.

## Experimental comparison

| Metric | Experimental | Nominal simulation | Best response-only sweep point |
| --- | ---: | ---: | ---: |
| pedestal sigma Q [ADC ns] | 83.0 | 83 | 83 |
| MPV Q [ADC ns] | 4131.0 | 2996 | 4165 |
| SNR Q | 49.7 | 36.1 | 50.18 |
| natural threshold Q [ADC ns] | 2346.0 | 2346 | 2346 |
| electronic efficiency conditioned on active response | not directly measured | 90.5460% | 99.4833% |
| trigger-level efficiency | 2.1000% | 90.5460% | 99.4833% |
| inferred effective active fraction | diagnostic only | 2.3193% | 2.1109% |

## Sweep result

- Sweep points evaluated: 225.
- Points approximately compatible with experimental MPV and SNR: 79.
- Points approximately compatible with MPV, SNR, and trigger-level efficiency simultaneously: 0.
- Best MPV/SNR scale point: epsilon_effective=0.025, gain=16.5 ADC ns/PE, pedestal sigma=83 ADC ns, threshold=2346 ADC ns.
- Closest joint attempt still has MPV=1972 ADC ns, SNR=23.76, and trigger-level efficiency=36.7667%.

## Interpretation

The low measured trigger-level efficiency is not imposed on simulated events. If the signal-conditioned electronics efficiency is high while the measured trigger-level efficiency remains low, the discrepancy is evidence that a response-only threshold model is incomplete. The inferred active fraction is a diagnostic nuisance parameter, not a measured geometry correction. It can absorb effects such as optical losses, geometric acceptance, inactive channels, coupling defects, trigger definitions, or unmodeled reconstruction selection.

The effective optical parameter combines transport, coupling, and MPPC PDE because this checkout lacks sufficient inputs to separate them. Simulated scintillation photons are not equated with MPPC-detected photons.

## Figures

- `figures/hod2019_charge_response_v8.png`
- `figures/hod2019_response_scan_v8.png`

## Limitations

- Replace the deposited-energy proxy with Hod2019 Geant4 energy deposition or optical-photon records when those sources are available.
- Validate WLS transport, reflector losses, coupling, PDE, crosstalk, afterpulsing, and dark counts with dedicated measurements.
- Model v7 correlated baseline fluctuations explicitly if waveform-level data become available; the current v7 pedestal starts with a Gaussian reference width.
- Do not describe effective-fit compatibility as a demonstration of detector efficiency.
