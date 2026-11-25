# M16 independent-payload retrieval

Each bank contributes 16 full keys and 1,024 erased queries per method.

| Bank | Method | Clean /16 | Masked /1,024 | Wrong bits /16,384 | Worst /64 | Qualifies |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 251125101 | sdm | 16 | 1010 | 24 | 57 | False |
| 251125101 | table | 16 | 1024 | 0 | 64 | True |
| 251125101 | mod_cue | 16 | 874 | 320 | 48 | False |
| 251125101 | mod_stable | 16 | 1024 | 0 | 64 | True |
| 251125101 | sparse_cue | 16 | 812 | 447 | 40 | False |
| 251125101 | sparse_stable | 16 | 1024 | 0 | 64 | True |
| 251125101 | rnn20 | 16 | 927 | 248 | 48 | False |
| 251125102 | sdm | 16 | 1011 | 39 | 59 | True |
| 251125102 | table | 16 | 1024 | 0 | 64 | True |
| 251125102 | mod_cue | 16 | 820 | 361 | 39 | False |
| 251125102 | mod_stable | 16 | 1024 | 0 | 64 | True |
| 251125102 | sparse_cue | 15 | 766 | 449 | 27 | False |
| 251125102 | sparse_stable | 16 | 1024 | 0 | 64 | True |
| 251125102 | rnn20 | 16 | 853 | 574 | 43 | False |
| 251125103 | sdm | 16 | 1016 | 15 | 58 | True |
| 251125103 | table | 16 | 1024 | 0 | 64 | True |
| 251125103 | mod_cue | 16 | 846 | 322 | 40 | False |
| 251125103 | mod_stable | 16 | 1024 | 0 | 64 | True |
| 251125103 | sparse_cue | 15 | 733 | 628 | 8 | False |
| 251125103 | sparse_stable | 16 | 1024 | 0 | 64 | True |
| 251125103 | rnn20 | 16 | 911 | 345 | 46 | False |
| 251125104 | sdm | 16 | 1018 | 11 | 60 | True |
| 251125104 | table | 16 | 1024 | 0 | 64 | True |
| 251125104 | mod_cue | 16 | 867 | 342 | 40 | False |
| 251125104 | mod_stable | 16 | 1024 | 0 | 64 | True |
| 251125104 | sparse_cue | 15 | 793 | 419 | 39 | False |
| 251125104 | sparse_stable | 16 | 1024 | 0 | 64 | True |
| 251125104 | rnn20 | 16 | 928 | 252 | 52 | False |
