# Random payload recovery with sparse distributed memory

SOAM-123 · Associative information campaign, first round · reference track

## 1. Frozen hypothesis and predictions

A one-pass sparse distributed memory (SDM) should associate independent 16-bit payloads with their keys and recover them under four key erasures. The forecast required all four 32-pair banks to return every clean payload and at least three banks to meet the complete masked-recall guard. A clean-to-masked loss of at least five percentage points on three high-load banks would support an access-specific limitation. A direct paired table should return every payload, given the supplied key separation. The native calibration had to succeed before any common-task acquisitions. [Independent proposal](independent-proposal.md) · [Reviewed method](reviewed-method.md)

## 2. Exact method and deviations

In native calibration, each independent bank supplied 101 random 128-bit words and 1,024 uniform random hard addresses. A write added the word signs to all inclusive-radius counter rows. A clean read summed the selected rows once. Radii 43, 49 and 55 shared the words, addresses and externally assigned independent fair tie coins within each root. This tests one section of Keeler's interior recovery ridge. Center recall of at least 51 words and superiority by at least 11 words over each flank are project criteria. The original figure gives neither those thresholds nor pointwise numerics, seeds and tie realizations. [Keeler, Fig. 2 and Eqs. 14–16](https://proceedings.neurips.cc/paper_files/paper/1987/file/3c5882a72c072a68dc50d4091eae11df-Paper.pdf) · [Flynn et al., §1.4 and Table 2.1](https://ntrs.nasa.gov/api/citations/19890004606/downloads/19890004606.pdf)

For the common task, four independent random banks supplied nested loads 8, 16 and 32. The keys were drawn with minimum Hamming separation six. Payloads came from an independent uniform 16-bit stream. Both SDM and the direct table received the same distinct supervised pairs once. SDM used 1,024 fixed random 16-bit locations, radius three and float64 counters. A read with four erased key bits used the sum of raw votes over all 16 possible completions, followed by one sign threshold. One physical scan evaluates the exact multiplicities 15, 11, 5, 1, 0 for increasing visible mismatch. This is a new adapter with a uniform completion prior. The table scanned all records for a unique visible match. Neither reference received the target index or any payload bits during retrieval. The evaluator applied the prespecified tie coins, scoring and overlap attribution separately after ordinary votes. [Frozen protocol](../../docs/ASSOCIATIVE_INFORMATION_CAMPAIGN.md)

All 32 acquisitions used the original methods, coordinates, radii and bank sizes. The reviewed addition of the shared 16-pair load preceded source release. The coordinator retained one canonical raw archive with hashes and compact evidence in Git to avoid extra physical copies. There were no scientific deviations, retried cells or post-outcome changes to thresholds. A preflight engineering correction to charge incremental artifact bytes preceded source freeze.

## 3. Complete inventory, including failed or stopped runs

| Phase | Acquisitions | Pair writes | Ordinary outputs | Other evidence |
|---|---:|---:|---:|---|
| Native fixture, 251125191, 16 words | 1 | 16 | 16 | 1 independent dense vote check |
| Native roots 251125111–112, three radii | 6 | 606 | 606 | 6 independent dense vote checks |
| Common roots 251125101–104, three loads, two methods | 24 | 448 | 29,120 | 29,120 cyclic-label comparisons from sealed outputs |
| Exact repeat, 251125101, 32-pair SDM | 1 | 32 | 2,080 | Independent rebuild from empty counters |
| **Total** | **32** | **1,102** | **31,822** | **7 native checks** |

All registered attempts completed. Eight M16 builds were physically executed once by A and shared equally, for 28 charged A acquisition opportunities. B's 22 neural fits and four shared credits are separate. Initial campaign use was 54 physical acquisitions. The 8 A constructed checks and sealed reporting arithmetic consumed zero fits. The fixture root was also exposed to its registered constructed bank-only check. [Cell and phase records](compact-evidence.json) · [Finite inventory](../associative-information-campaign/initial-inventory.json)

## 4. All required baselines, outcomes and guardrails

**Native calibration passed on both roots.** The table gives exact words out of 101, wrong output bits out of 12,928, empty reads, tied bits, mean selected hard locations, and mean expected exact fraction after averaging independent fair tie coins on the same raw votes. Native writes and clean reads use the same addresses, so the empty counts apply to both.

| Native root | Radius | Exact words | Wrong bits | BER | Empty | Tie bits | Mean rows | Tie-averaged exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 251125111 | 43 | 10 | 5,798 | 44.85% | 91 | 11,648 | 0.10 | .0990 |
| | 49 | 85 | 233 | 1.80% | 2 | 463 | 4.98 | .8398 |
| | 55 | 0 | 836 | 6.47% | 0 | 43 | 69.12 | 0 |
| 251125112 | 43 | 9 | 5,863 | 45.35% | 92 | 11,776 | 0.10 | .0891 |
| | 49 | 90 | 114 | 0.88% | 0 | 204 | 5.24 | .8924 |
| | 55 | 0 | 708 | 5.48% | 0 | 16 | 68.23 | 0 |

The expected selected counts under uniform addresses were 0.132, 5.166 and 67.904. Radius 49 repaired 76 words and lost one against radius 43 on the first bank, and repaired 83 and lost two on the second. Against radius 55 it repaired 85 and 90 with zero losses. All six independently computed dense vote vectors and selection matrices agreed exactly with the implemented reads and writes. The largest absolute observed counter was 14. The narrow sphere commonly missed the query entirely. With the broad sphere, every query reached counters but every 128-bit word had at least one error.

**Common task.** Every clean SDM payload was correct in every cell. Each row below reports SDM outcomes. Every matched table cell returned every clean and masked payload exactly, with zero bit errors and 64/64 on its worst key. Thus the table repaired every SDM masked error, with no losses against SDM. The integer masked whole-payload minima are 487, 973 and 1,946, and the corresponding bit-error ceilings are 81, 163 and 327. All keys must achieve at least 58/64. Key IDs below are zero-based.

| Root suffix | Pairs | Masked exact | Wrong bits | Worst key /64 | Keys below 58 | Failed guards |
|---|---:|---:|---:|---:|---|---|
| 101 | 8 | 511/512 | 5 | 63 | — | none |
| 102 | 8 | 512/512 | 0 | 64 | — | none |
| 103 | 8 | 512/512 | 0 | 64 | — | none |
| 104 | 8 | 512/512 | 0 | 64 | — | none |
| 101 | 16 | 1,010/1,024 | 24 | 57 | 9 | worst key |
| 102 | 16 | 1,011/1,024 | 39 | 59 | — | none |
| 103 | 16 | 1,016/1,024 | 15 | 58 | — | none |
| 104 | 16 | 1,018/1,024 | 11 | 60 | — | none |
| 101 | 32 | 1,817/2,048 | 410 | 33 | 3, 4, 6, 9, 11, 14, 15, 18, 20, 23, 26, 28, 29, 30 | exact, BER, worst key |
| 102 | 32 | 1,825/2,048 | 613 | 12 | 8, 9, 11, 12, 17, 23, 26, 28, 29 | exact, BER, worst key |
| 103 | 32 | 1,905/2,048 | 272 | 35 | 2, 6, 15, 16, 19, 27, 29 | exact, worst key |
| 104 | 32 | 1,897/2,048 | 354 | 16 | 1, 12, 21, 23, 26, 27, 31 | exact, BER, worst key |

SDM qualified at loads 8, 16 and 32 on **4/4, 3/4 and 0/4 banks**, respectively. The failed high-load guard was explicit in the forecast. Root 103 met the 1% BER guard at 32 pairs while failing both whole-payload and worst-key recall. The table qualified on all four banks at every load. Scoring the sealed readouts against cyclically reassigned payloads yielded zero masked exact hits in every method/load/root cell. Cyclic masked BER ranged from 45.31% to 54.69%. The compact file retains both clean and masked nulls, per-output and per-key errors, and all failed guards. [All cell scores and guards](compact-evidence.json)

**Clean-to-erased access.** At 32 pairs, clean-to-masked exact losses were 11.28, 10.89, 6.98 and 7.37 percentage points. All four banks crossed the prespecified five-point margin, which required three. They produced 231, 223, 143 and 151 masked failures for keys whose payloads were clean-correct. Every affected query overlapped the correct write support. The following counts classify votes from the same sealed predictions. A strict target coefficient greater than the sum of all competing coefficients certifies correctness for any bipolar payload assignment. A weaker target coefficient leaves the result dependent on the competitors' payloads.

| Root suffix | Dominant and exact /2,048 | Other exact | Other wrong | Tied bits | Negative-margin bits | Tie-averaged exact |
|---|---:|---:|---:|---:|---:|---:|
| 101 | 1,379 | 438 | 231 | 57 | 382 | .8870 |
| 102 | 1,523 | 302 | 223 | 58 | 580 | .8904 |
| 103 | 1,683 | 222 | 143 | 36 | 251 | .9303 |
| 104 | 1,669 | 228 | 151 | 34 | 340 | .9255 |

At M32 all four banks had zero blank writes, zero blank masked reads and zero masked reads with no target coefficient. Target mass means were 56.80, 56.75, 52.68 and 57.55. Competing-mass means were 44.65, 37.98, 35.21 and 36.24. Raw votes reconstructed exactly from the sealed query/write overlap coefficients times the stored payloads. The appreciable numbers of negative margins explain why favorable tie draws could not rescue the aggregate high-load criteria. No strictly dominant response was wrong. This localizes a failure in the particular corrupted-address read and cross-talk during retrieval. It leaves alternative read adapters and reservoir layouts open. The evaluator used the known target only for decomposition after predictions were sealed. [Split attribution summaries](compact-evidence.json)

## 5. Uncertainty and independent-unit counts

The bridge has four independent bank/layout realizations and the native calibration has two. Loads are prefixes within each bank, methods share queries, and 64 masks for one key repeatedly probe the same association. The unit for the four-root result is the bank. Even four concordant differences yield a two-sided sign-test probability of .125 under equal signs, and four of four successes have a two-sided exact 95% binomial lower limit near .398. Across the four M32 banks, observed exact fraction ranged from 88.72% to 93.02%, BER from 0.83% to 1.87% and worst-key success from 12 to 35 of 64. These results determine the frozen decisions for these banks. The finite sample leaves population reliability and the capacity boundary between tested loads uncertain. All method comparisons are conditional on the supplied separated-key design.

## 6. Learning curves and optimization adequacy

Reference acquisition is a fixed single write per pair. There is no optimizer, validation selection, epoch curve, fitted output layer or adjustable stopping rule. The nested-load results above give the available loading curve. Every native arithmetic check and the full M32 repeat passed. Exact clean recovery after resetting transient state shows that all tested bindings were readable on their complete keys. The SDM study does not bound the best radius, adapter, location count or possible neural optimizer. The direct table implements the task's unambiguous visible-match decoder and supplies a competent achieved ceiling.

## 7. Memory, exposure, timing and compute accounting

The generative payload entropy conditional on the keys is 128, 256 or 512 bits at the three loads. A single realized bank, repeated queries and the raw counter bytes do not measure mutual information. The largest *tested qualified* SDM bindings per bank were eight pairs on 101 (128 nominal bits) and 16 on the other banks (256 bits). All four tables demonstrated the 32-pair level (512 bits).

- Native memory used 16,384 packed address bytes plus 1,048,576 counter bytes. Bridge SDM used 2,048 packed address bytes plus 131,072 counter bytes, for **133,120 live persistent bytes** at each load. The tables stored two packed key bytes plus two packed value bytes per pair, or 32, 64 and 128 bytes. At each bank's largest qualifying tested load this yields about .000962 or .001923 nominal payload bits per live SDM byte and 4 per table byte. These are implementation-specific ratios before general-purpose runtime overhead.
- In the four M32 SDM cells, clean reads touched an average 10.41–11.38 hard locations. Erased reads touched 74.11–75.48 on average, with observed extremes 49 and 102. The mean summed weight divided by 16 was 10.67–11.07. Each read scanned all 1,024 addresses. Each M32 masked set performed 2,097,152 partial address inspections, equivalent algebraically to 33,554,432 complete address comparisons. The four sets read 2,473,328, 2,443,760, 2,428,432 and 2,464,096 counter coordinates. An active hard location contains 16 output counters. Counting a location as one active neuron would conceal both its payload work and the dense address scan. The paired table scans all M records on the 12 visible bits (or 16 on a clean read).
- Data streams generated complete 32-pair banks and split arrays for reproducibility. The evaluator retained the original pairs, labels, selected row weights, overlap coefficients and per-key outcomes. Only the packed addresses and learned counters, or the packed table itself, served ordinary memory reads. At M32 the two float64 input arrays occupy 8,192 bytes, and the SDM write-selector instrumentation adds 32,768 bytes. Batched evaluator buffers include a 2,048×1,024-byte masked selector matrix, ground truth, predictions, coins, vote and attribution arrays; these diagnostic allocations and the NumPy/PyTorch runtime are included in peak process measurements. The shared neural arms received the same distinct pairs plus corrupted practice, validation and replay under their own budget. A received no additional associations from those records.
- No executed actions, online policy, graph discovery or new persistent writes during inference occurred. The two memory mechanisms learned bindings from supplied pairs; the keys, separation, read geometry, supervised labels and query policy were supplied.

| Supervised job | CPU seconds | Wall seconds | Sampled tree peak, bytes |
|---|---:|---:|---:|
| A checks | 1.305053 | 2.055325 | 264,404,992 |
| A fixture | 1.163028 | 2.059662 | 301,088,768 |
| A native | 1.316498 | 2.053426 | 282,787,840 |
| A common and repeat | 3.194116 | 4.108594 | 353,484,800 |
| A sealed analysis | .092514 | 1.023839 | 23,085,056 |

The supervisors sampled process-tree RSS approximately every second, which may miss short peaks and count shared pages more than once. The monitored jobs used one CPU thread per library. The fixture's doubled one-copy forecast was 40,684,544 bytes. The actual raw archive contains 215 files and 3,428,200 bytes. The two tracked compact evidence outputs total 424,803 bytes. Phase wall times include startup and supervision. Shared-cell CPU clocks are available separately for cost credit. [Raw file manifest](archive-manifest.json) · [Supervisor receipts](../associative-information-campaign/jobs)

## 8. Reproducibility checks and source fingerprints

All acquisition jobs recorded generating checkout `2750712ae5e7983cef9a41802594df4b9210bcb9`, scientific-source fingerprint `bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e`, deterministic CPU float64, Torch 2.14.1, NumPy 2.5.4 and Python 3.12.13. A used the shared main interpreter with A's worktree on PYTHONPATH and checked the actual imported source paths. The native fixture and all 31 later acquisitions preserved the stored arrays across reads. The repeated 32-pair SDM on root 101 matched its original fitted state, clean and masked predictions, tie coins, read selectors, source inputs and attribution arrays exactly. [Frozen sources](../associative-information-campaign/source-freeze-v1.json) · [Execution commands](commands-v1.md)

Eight constructed checks passed before acquisition. The sealed analysis used commit `192e732`, verified the 32 attempt receipts against their output hashes and finite operation caps, and matched both M16 A references' inputs within each bank. Full source-bank/prefix and training, validation, clean and held-out query/label/ordinal/mask digests for the four M16 references are under `shared_m16`; the same cells supply the mandatory references for B's independent comparison. The A report includes no private neural outcomes. Compact evidence SHA-256 is `764799fbed14aca751973c47d45392a9aa7f1f7753061b35eeaeb623aa0a1317`, raw manifest SHA-256 is `2ccf969fb66a8c5066277d2a231fef074bdf383d42c598f40843f80ff74fc9ae`. The raw manifest identifies every file by size and SHA-256 relative to the archive root. The designated single-copy home after coordinator verification is `runs/associative-information/A`; a Git clone alone contains the compact evidence and manifest. [Sealed arithmetic](analyze_sealed.py) · [Shared cell hashes and all key scores](compact-evidence.json) · [Archive manifest](archive-manifest.json)

## 9. Strongest alternative explanation

The keybook geometry makes supervised record lookup sufficient for perfect masked retrieval. Four missing bits cannot erase all six distinguishing coordinates between two keys. A unique visible key plus its stored record therefore recovers the independent payload using ordinary explicit memory. SDM pays to access a wide overlapping set of hard locations and weights all possible completions, including those excluded by the supplied keybook. Its mistakes can arise from this combination even where the stored binding is intact. The clean success and positive target overlaps support that explanation, while the absence of a different read adapter at fixed counters prevents separating completion-prior choice from geometry and payload cross-talk. This also explains why the strong native result transfers imperfectly: native clean autoassociation and corrupted independent-payload recall are different tests.

## 10. Conclusions, limitations and proposed follow-up

The calibrated SDM provides a useful ordinary comparator. It recalled every clean independent payload, qualified on every eight-pair bank, and missed the predicted masked reliability at 32 pairs on every bank. The separately predicted clean-to-erased access loss occurred on all four high-load banks. A stored table recovered all available payloads at every tested load with 128 live bytes at its largest load. These findings support carrying an explicit key–payload table and a faithful SDM into architectural comparisons where this key geometry applies. They do not establish a neural capacity advantage, general-purpose long-term memory, active sensing, emergent assemblies or durability during ongoing acquisition.

The smallest follow-up worth considering would keep the acquired high-load counters and bank fixed, then test whether replacing corrupted admission with the clean key's read support restores the same failed recalls against a fixed wrong-support control. The present clean result already identifies an upper bound for this intervention. Because the clean ceiling is already measured, the more informative single follow-up would instead retain the ordinary partial cue and fixed positive-support set, comparing the multiplicity weights with equal positive weights on fresh masks. Predictions must be made before inspecting answers and retain the table ceiling. This paired read-only contrast could isolate a contribution from within-support weighting; both outcomes would still depend on the high-load layout. Neither intervention was executed, and this report activates no new resource allocation.

**Publication candidate.** A useful takeaway is that a faithful sparse memory can store arbitrary supervised bindings visibly on clean cues and still lose whole payloads under modest key erasure, while an ordinary table solves the same problem exactly. The strongest evidence is the native radius cross-section, the M32 clean/erased divergence in all four banks and the paired table ceiling. The supplied separated codebook, specialized erasure adapter, two native banks and four common banks limit generality. Before publication, have the independent judge verify the sealed word/cue counts, matched M16 provenance and raw-file custody, and reconcile the separately submitted neural outcomes. [Cell evidence](compact-evidence.json) · [Owning study](../../tickets/SOAM-123-associative-information-reference.md)
