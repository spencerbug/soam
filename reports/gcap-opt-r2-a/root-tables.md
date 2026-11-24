# Track A fresh-root performance

Percentages are based on 2,048 reset queries per root. Blank cells denote the lookup bank.

| Root | Model | Policy | Exact % | ID % | BER % | Worst % | Usable | Best BCE | Selected update | First plateau |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| 24112403 | GATE | anchor | 89.502 | 98.633 | 1.453 | 68.750 | False | 0.042126 | 1000 | None |
| 24112403 | GATE | projection | 89.307 | 98.096 | 1.584 | 67.188 | False | 0.042460 | 1100 | None |
| 24112403 | MOD | projection | 89.795 | 99.023 | 1.291 | 65.625 | False | 0.044365 | 1000 | None |
| 24112403 | FLAT | projection | 97.168 | 99.756 | 0.308 | 92.188 | True | 0.012822 | 1200 | None |
| 24112403 | RNN | projection | 89.111 | 99.072 | 1.501 | 75.000 | False | 0.042487 | 900 | None |
| 24112403 | RNN2 | projection | 97.119 | 99.854 | 0.327 | 87.500 | False | 0.009698 | 1150 | None |
| 24112403 | FF | projection | 99.023 | 100.000 | 0.061 | 95.312 | True | 0.003606 | 1200 | 1200 |
| 24112403 | BANK | bank | 100.000 | 100.000 | 0.000 | 100.000 | True |  |  |  |
| 24112404 | GATE | anchor | 89.014 | 98.584 | 1.355 | 70.312 | False | 0.044418 | 850 | None |
| 24112404 | GATE | projection | 88.477 | 98.389 | 1.498 | 62.500 | False | 0.045126 | 900 | None |
| 24112404 | MOD | projection | 89.258 | 99.072 | 1.389 | 65.625 | False | 0.043977 | 950 | None |
| 24112404 | FLAT | projection | 93.213 | 99.268 | 0.772 | 73.438 | False | 0.028533 | 1200 | None |
| 24112404 | RNN | projection | 90.430 | 99.609 | 1.175 | 82.812 | False | 0.046325 | 600 | None |
| 24112404 | RNN2 | projection | 98.291 | 99.951 | 0.208 | 93.750 | True | 0.005832 | 750 | None |
| 24112404 | FF | projection | 99.219 | 100.000 | 0.055 | 96.875 | True | 0.004083 | 1200 | None |
| 24112404 | BANK | bank | 100.000 | 100.000 | 0.000 | 100.000 | True |  |  |  |
