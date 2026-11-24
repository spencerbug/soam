# Round-two B cell results

Percentages refer to 2,048 screen cues per root. The minimum refers to 64 cues per target. Each root supplies only one training realization per policy.

| Root | Model | Policy | Exact % | Identity % | BER % | Worst % | Qualifies | Selected update | Validation BCE |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 24112403 | BANK | bank | 100.00 | 100.00 | 0.000 | 100.00 | True | — | — |
| 24112404 | BANK | bank | 100.00 | 100.00 | 0.000 | 100.00 | True | — | — |
| 24112403 | GATE | anchor | 89.50 | 98.63 | 1.453 | 68.75 | False | 1000 | 0.042126 |
| 24112404 | GATE | anchor | 89.01 | 98.58 | 1.355 | 70.31 | False | 850 | 0.044418 |
| 24112403 | FF | balanced | 98.97 | 100.00 | 0.070 | 95.31 | True | 1200 | 0.003065 |
| 24112404 | FF | balanced | 99.32 | 100.00 | 0.049 | 90.62 | True | 1200 | 0.003373 |
| 24112403 | FLAT | balanced | 96.24 | 99.56 | 0.421 | 87.50 | False | 1050 | 0.011896 |
| 24112404 | FLAT | balanced | 97.17 | 99.95 | 0.262 | 89.06 | False | 1200 | 0.012332 |
| 24112403 | GATE | balanced | 89.70 | 98.93 | 1.318 | 59.38 | False | 950 | 0.048541 |
| 24112404 | GATE | balanced | 91.75 | 99.32 | 1.047 | 68.75 | False | 950 | 0.033397 |
| 24112403 | MOD | balanced | 89.70 | 99.22 | 1.306 | 60.94 | False | 850 | 0.041689 |
| 24112404 | MOD | balanced | 91.06 | 99.37 | 1.108 | 70.31 | False | 900 | 0.035416 |
| 24112403 | RNN | balanced | 90.92 | 99.12 | 1.239 | 64.06 | False | 1200 | 0.037912 |
| 24112404 | RNN | balanced | 91.89 | 99.51 | 1.016 | 81.25 | False | 1200 | 0.038694 |
| 24112403 | RNN2 | balanced | 97.56 | 99.56 | 0.333 | 87.50 | False | 450 | 0.011473 |
| 24112404 | RNN2 | balanced | 99.32 | 99.95 | 0.070 | 95.31 | True | 1200 | 0.004339 |
