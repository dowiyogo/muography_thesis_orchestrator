# Hod2019 efficiency-definition audit

## Current evidence status

The event-level Hod2019 analysis script, TTree, and the files
`summary_charge.txt`, `summary_independent.txt`, `summary_poisson.txt`, and
`NOTES.md` are not available in the local checkouts searched on 2026-05-31.
The reported Hod2019X v8 value of 2.1% therefore has an unverified numerator and
denominator.

Until those sources are recovered, describe 2.1% as a **reported global
selection efficiency at the natural charge threshold**, not as intrinsic
detector efficiency.

## Required experimental definitions

The audit script calculates the following alternatives when supplied with an
event-level CSV:

| Metric | Formula |
| --- | --- |
| `epsilon_trigger` | Hod2019 hits / total triggers |
| `epsilon_given_hod2018` | Hod2019 hits / valid Hod2018 events |
| `epsilon_given_track` | Hod2019 hits / reconstructed tracks |
| `epsilon_given_geometric_crossing` | Hod2019 hits / tracks crossing Hod2019 active area |
| `epsilon_charge_threshold` | Hod2019 signals above Q threshold / Hod2019 signals |
| `epsilon_channel_expected` | observed expected channel / tracks pointing to a known expected channel |

The CSV schema is:

```text
trigger_total,hod2018_valid,track_reconstructed,geometric_crossing_hod2019,
hod2019_signal,hod2019_q_adcns,hod2019_hit,expected_channel,observed_channel
```

`hod2019_hit` is optional. When omitted, the script derives threshold hits from
`hod2019_q_adcns`.

Additional optional columns enable diagnostic maps:

```text
hod2018_observed_channel,projected_x_mm,projected_y_mm
```

When the required columns are absent, the script records each missing map in
`unavailable_diagnostics.csv` instead of fabricating a proxy.

## Related Hod2018 code

The only locally available experimental efficiency implementation is:

```text
/home/reriosto/na64-hod2018/code/efficiency.C
```

It computes:

```text
n(S2_amp > 700 ADC && any HOD2X_p3 > 50 ADC && any HOD2Y_p3 > 50 ADC)
----------------------------------------------------------------------
                         n(S2_amp > 700 ADC)
```

This is a Hod2018/HOD2 beam-test system efficiency relative to S2. It uses raw
port-3 pulse height, requires X AND Y, and does not require a reconstructed
track or expected channel. It is not evidence that the missing Hod2019 analysis
used the same denominator or cuts.

## Literal Hod2019 channel mapping

The operator workbook `/mnt/d/hodo/Disposicion Correcta Hodoscopios.xlsx`
contains the authoritative increasing-coordinate order:

```text
Hod2019 X: 53,61,54,62,55,63,52,60,51,59,50,58,49,57,48,56
Hod2019 Y: 37,45,38,46,39,47,36,44,35,43,34,42,33,41,32,40
```

This mapping is interleaved and must be read literally. Do not infer Hod2019
channels using a generic direct or reversed rule. Looking in the wrong channel
can create an apparent efficiency loss.

## Geometry status

The available local files do not establish the experimental relative
Hod2018/Hod2019 position, detector separation, overlap area, physical bar
dimensions, track projection constants, or whether the reported efficiency
uses X only or an X/Y coincidence. Do not change geometry until these records
and event-level projections are recovered.

Meiga contains a separate NA64-mini simulation geometry and serialized active
bar hits. Its audit output is useful as a `SIMULATION_ONLY` crossing/hit proxy,
not as a Hod2019 experimental efficiency.

## Reproducible command

```bash
make hod2019-efficiency-audit
```

Optional event-level input:

```bash
HOD2019_EVENTS_CSV=/path/to/hod2019_events.csv make hod2019-efficiency-audit
```

Outputs are written under `outputs/hod2019_efficiency_audit/`.
