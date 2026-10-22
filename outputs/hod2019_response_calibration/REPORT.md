# Hod2019 integrated-charge response calibration

## Summary

The Hod2019 response study adds a configurable phenomenological detector layer. It does not alter geometry and does not impose experimental efficiency. This checkout has no Hod2019 Geant4 optical output, so deposited energy is represented by a documented proxy.

| Condition | Experimental MPV Q [ADC ns] | Best scale MPV Q [ADC ns] | Experimental SNR Q | Best scale SNR Q | Experimental efficiency | Best scale electronic efficiency | Inferred active fraction | Simultaneously compatible points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v7 | 2.093e+04 | 2.11e+04 | 13 | 13.14 | 14.9000% | 99.0000% | 15.0505% | 0 |
| v8 | 4131 | 4165 | 49.7 | 50.18 | 2.1000% | 99.4833% | 2.1109% | 0 |

## Commands executed

```bash
make hod2019-response
```

## Produced figures

- `v7/figures/hod2019_charge_response_v7.png`
- `v7/figures/hod2019_response_scan_v7.png`
- `v8/figures/hod2019_charge_response_v8.png`
- `v8/figures/hod2019_response_scan_v8.png`

## Interpretation

The MPV and SNR scale can be made approximately coherent with experiment through effective optical collection/PDE and charge-gain parameters. The low experimental efficiency does not emerge from the response-only threshold model at the same points. The inferred active fraction is reported as a diagnostic nuisance parameter; it may absorb missing optical transport, geometry, inactive channels, coupling defects, trigger definitions, or reconstruction selections.

## Limitations

- Replace the deposited-energy proxy with Hod2019 Geant4 records when available.
- Treat v7 Gaussian pedestal noise as a first approximation; correlated baseline fluctuations require waveform-level modeling.
- Do not state that this effective calibration demonstrates experimental detector efficiency.

Detailed condition reports:

- `v7/hod2019_response_report_v7.md`
- `v8/hod2019_response_report_v8.md`
