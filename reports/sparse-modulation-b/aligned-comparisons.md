# Aligned B cue comparisons

Each comparison counts cases newly correct under the competitive candidate, formerly correct cases lost, and cases incorrect under both. The full per-target rows are in audit-results.json.

| Root | Load | Reference | Repairs | Losses | Both wrong | Net |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 25112501 | 8 | B-local | 6 | 6 | 28 | +0 |
| 25112501 | 8 | B-permuted | 7 | 6 | 28 | +1 |
| 25112501 | 8 | RNN20 | 1 | 34 | 0 | -33 |
| 25112501 | 8 | FF20 | 0 | 34 | 0 | -34 |
| 25112501 | 8 | BANK | 0 | 34 | 0 | -34 |
| 25112501 | 24 | B-local | 174 | 67 | 251 | +107 |
| 25112501 | 24 | B-permuted | 137 | 92 | 226 | +45 |
| 25112501 | 24 | B-route-ff | 96 | 134 | 184 | -38 |
| 25112501 | 24 | RNN20 | 216 | 253 | 65 | -37 |
| 25112501 | 24 | FF20 | 232 | 283 | 35 | -51 |
| 25112501 | 24 | BANK | 0 | 318 | 0 | -318 |
| 25112501 | 24 | candidate_low_to_high_prefix | 3 | 45 | 31 | -42 |
| 25112502 | 8 | B-local | 5 | 15 | 17 | -10 |
| 25112502 | 8 | B-permuted | 16 | 16 | 16 | +0 |
| 25112502 | 8 | RNN20 | 3 | 32 | 0 | -29 |
| 25112502 | 8 | FF20 | 0 | 32 | 0 | -32 |
| 25112502 | 8 | BANK | 0 | 32 | 0 | -32 |
| 25112502 | 24 | B-local | 129 | 109 | 202 | +20 |
| 25112502 | 24 | B-permuted | 109 | 120 | 191 | -11 |
| 25112502 | 24 | B-route-ff | 100 | 163 | 148 | -63 |
| 25112502 | 24 | RNN20 | 173 | 274 | 37 | -101 |
| 25112502 | 24 | FF20 | 166 | 247 | 64 | -81 |
| 25112502 | 24 | BANK | 0 | 311 | 0 | -311 |
| 25112502 | 24 | candidate_low_to_high_prefix | 1 | 98 | 31 | -97 |
