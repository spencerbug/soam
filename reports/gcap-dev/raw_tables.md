# GCAP-D1 development screen

November 24, 2026 · SOAM-111

Status: complete; 56/56 screen cells (48 fits + 8 BANK evaluations).
Exact scientific repeat passed: True.

This is a two-root development screen, not a confirmation result or an estimate of optimal capacity.
Criteria: >=95% exact and identity recall, <=1% mean bit error, >=90% worst-association recall; 25% cue erasure.

| Model | N | M | Root | Exact recall | Worst association | Bit error | Updates | Plateau | Qualifies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| BANK | 16 | 32 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 16 | 32 | 2026112401 | 0.8926 | 0.7500 | 0.0089 | 1200 | False | False |
| FLAT | 16 | 32 | 2026112401 | 0.5605 | 0.2344 | 0.0419 | 1200 | False | False |
| GATE | 16 | 32 | 2026112401 | 0.3877 | 0.0469 | 0.0591 | 1200 | False | False |
| MOD | 16 | 32 | 2026112401 | 0.4067 | 0.0469 | 0.0587 | 1200 | False | False |
| RNN | 16 | 32 | 2026112401 | 0.6426 | 0.2812 | 0.0356 | 1200 | False | False |
| RNN2 | 16 | 32 | 2026112401 | 0.9434 | 0.8594 | 0.0064 | 1200 | False | False |
| BANK | 16 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 16 | 8 | 2026112401 | 0.9980 | 0.9844 | 0.0002 | 1200 | True | True |
| FLAT | 16 | 8 | 2026112401 | 0.9961 | 0.9844 | 0.0016 | 700 | True | True |
| GATE | 16 | 8 | 2026112401 | 0.9922 | 0.9688 | 0.0029 | 950 | True | True |
| MOD | 16 | 8 | 2026112401 | 0.9902 | 0.9688 | 0.0016 | 1200 | False | True |
| RNN | 16 | 8 | 2026112401 | 0.9707 | 0.8906 | 0.0046 | 1050 | True | False |
| RNN2 | 16 | 8 | 2026112401 | 0.9980 | 0.9844 | 0.0009 | 1050 | True | True |
| BANK | 32 | 32 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 32 | 32 | 2026112401 | 0.9888 | 0.9531 | 0.0008 | 1200 | False | True |
| FLAT | 32 | 32 | 2026112401 | 0.9727 | 0.8750 | 0.0036 | 1200 | False | False |
| GATE | 32 | 32 | 2026112401 | 0.9272 | 0.7344 | 0.0112 | 1200 | False | False |
| MOD | 32 | 32 | 2026112401 | 0.9072 | 0.7500 | 0.0127 | 1200 | False | False |
| RNN | 32 | 32 | 2026112401 | 0.8887 | 0.7188 | 0.0136 | 1200 | False | False |
| RNN2 | 32 | 32 | 2026112401 | 0.9844 | 0.9062 | 0.0016 | 1200 | False | True |
| BANK | 32 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 32 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 750 | True | True |
| FLAT | 32 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 900 | True | True |
| GATE | 32 | 8 | 2026112401 | 0.9961 | 0.9688 | 0.0012 | 1200 | False | True |
| MOD | 32 | 8 | 2026112401 | 0.9980 | 0.9844 | 0.0007 | 1000 | True | True |
| RNN | 32 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 950 | True | True |
| RNN2 | 32 | 8 | 2026112401 | 1.0000 | 1.0000 | 0.0000 | 650 | True | True |
| BANK | 16 | 32 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 16 | 32 | 2026112402 | 0.8945 | 0.7031 | 0.0085 | 950 | True | False |
| FLAT | 16 | 32 | 2026112402 | 0.5186 | 0.2188 | 0.0437 | 1200 | False | False |
| GATE | 16 | 32 | 2026112402 | 0.4028 | 0.0781 | 0.0545 | 1200 | False | False |
| MOD | 16 | 32 | 2026112402 | 0.4292 | 0.1250 | 0.0516 | 1200 | False | False |
| RNN | 16 | 32 | 2026112402 | 0.6147 | 0.2344 | 0.0358 | 1200 | False | False |
| RNN2 | 16 | 32 | 2026112402 | 0.9180 | 0.6562 | 0.0101 | 1200 | False | False |
| BANK | 16 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 16 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 1100 | True | True |
| FLAT | 16 | 8 | 2026112402 | 0.9941 | 0.9688 | 0.0023 | 1200 | False | True |
| GATE | 16 | 8 | 2026112402 | 0.9824 | 0.9062 | 0.0055 | 700 | True | True |
| MOD | 16 | 8 | 2026112402 | 0.9941 | 0.9844 | 0.0018 | 1200 | False | True |
| RNN | 16 | 8 | 2026112402 | 0.9824 | 0.9531 | 0.0022 | 1200 | False | True |
| RNN2 | 16 | 8 | 2026112402 | 0.9980 | 0.9844 | 0.0001 | 950 | True | True |
| BANK | 32 | 32 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 32 | 32 | 2026112402 | 0.9917 | 0.9531 | 0.0005 | 1200 | False | True |
| FLAT | 32 | 32 | 2026112402 | 0.9600 | 0.8594 | 0.0049 | 1200 | False | False |
| GATE | 32 | 32 | 2026112402 | 0.9351 | 0.8125 | 0.0075 | 1200 | False | False |
| MOD | 32 | 32 | 2026112402 | 0.9263 | 0.7344 | 0.0083 | 1200 | False | False |
| RNN | 32 | 32 | 2026112402 | 0.9302 | 0.8125 | 0.0085 | 1200 | False | False |
| RNN2 | 32 | 32 | 2026112402 | 0.9873 | 0.9062 | 0.0013 | 1200 | False | True |
| BANK | 32 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 0 | n/a | True |
| FF | 32 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 700 | True | True |
| FLAT | 32 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 850 | True | True |
| GATE | 32 | 8 | 2026112402 | 0.9961 | 0.9844 | 0.0009 | 950 | True | True |
| MOD | 32 | 8 | 2026112402 | 0.9980 | 0.9844 | 0.0007 | 950 | True | True |
| RNN | 32 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 600 | True | True |
| RNN2 | 32 | 8 | 2026112402 | 1.0000 | 1.0000 | 0.0000 | 600 | True | True |

## Largest tested qualifying load

Both roots must qualify. A pass at M=32 is right-censored; no pass means no qualifying tested load, not zero true capacity.
| Model | N | Qualifying tested loads | C/N | Deployment bytes | C/byte |
| --- | ---: | --- | ---: | ---: | ---: |
| GATE | 16 | [8] | 0.5 | 21888 | 0.0003654970760233918 |
| MOD | 16 | [8] | 0.5 | 21888 | 0.0003654970760233918 |
| FLAT | 16 | [8] | 0.5 | 21760 | 0.0003676470588235294 |
| RNN | 16 | [] | None | None | None |
| RNN2 | 16 | [8] | 0.5 | 21120 | 0.0003787878787878788 |
| FF | 16 | [8] | 0.5 | 19032 | 0.0004203446826397646 |
| BANK | 16 | [8, 32] | None | 13568 | 0.0023584905660377358 |
| GATE | 32 | [8] | 0.25 | 59008 | 0.00013557483731019523 |
| MOD | 32 | [8] | 0.25 | 59008 | 0.00013557483731019523 |
| FLAT | 32 | [8] | 0.25 | 58752 | 0.00013616557734204794 |
| RNN | 32 | [8] | 0.25 | 25216 | 0.00031725888324873094 |
| RNN2 | 32 | [8, 32] | 1.0 | 57472 | 0.0005567928730512249 |
| FF | 32 | [8, 32] | 1.0 | 53336 | 0.000599970001499925 |
| BANK | 32 | [8, 32] | None | 13568 | 0.0023584905660377358 |

## Interpretation limits

28/48 planned neural fits exhausted the update cap without the declared plateau.
The corpus roots are the independent units; individual cues are correlated. No confidence interval or confirmed advantage is claimed.
Counts describe this distance-constrained 16-bit ensemble and fixed projections. Only two loads were tested; neither maximum capacity nor a scaling law is measured.
BANK is an explicit-storage control; its N column identifies the common budget context, not neural units. GATE uses two state scalars per indexed unit.
Matched parameter counts (RNN) and matched state counts (RNN2) answer different questions. All weights, projections, readouts, scratch and retained state are counted under a common deployment ceiling; byte counts are not identical.
Gate interventions and energy descent are diagnostics, not proof of a learned graph. No action, online acquisition, or sensorimotor-learning claim is made.

## Provenance and resources

Scientific source fingerprint: `24dacaed28355cfad83b6d0e4d0efa5b729aa8127238fdee944d11681e6b608a`.
Per-cell records retain their actual source commit; fixture and screen receipts are separate.
Preflight: `{"passed": true, "projected_remaining_cpu_seconds": 225.94168600000162, "projected_remaining_wall_seconds": 228.01731452273455, "used_cpu_seconds": 2.044308, "used_wall_seconds": 1.4576649579685181}`.
Experiment sessions before report completion: `[{"artifact_bytes": 7564864, "cpu_seconds": 2.046484, "ended_utc": "2026-11-24T21:36:05.152352+00:00", "error": null, "peak_rss_bytes": 317833216, "phase": "fixture", "started_utc": "2026-11-24T21:36:03.740196+00:00", "status": "complete", "wall_seconds": 1.459863374941051}, {"artifact_bytes": 43456008, "cpu_seconds": 76.392793, "ended_utc": "2026-11-24T21:39:31.766689+00:00", "error": null, "peak_rss_bytes": 321978368, "phase": "screen", "started_utc": "2026-11-24T21:38:14.618212+00:00", "status": "complete", "wall_seconds": 77.2229621661827}, {"cpu_seconds": 0.859822, "peak_rss_bytes": 277266432, "phase": "report", "started_utc": "2026-11-24T21:39:57.260266+00:00", "status": "running", "wall_seconds": 0.04734995891340077}]`.
See results.json, cell result/checkpoint/prediction files, source snapshot, config.json and ledger.json. Report-phase resources are finalized in ledger.json.
