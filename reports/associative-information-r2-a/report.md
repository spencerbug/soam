# Concentrating SDM votes improved whole-payload recall and left difficult keys unreliable

SOAM-125 · Final associative-information round · Conventional memory and ordinary access

Squaring the original location weights repaired more 16-bit payloads than it broke on every bank. It also increased the number of wrong bits on two banks and cost individual keys more than the allowed two recalls on three banks. **The prespecified mechanism claim failed. No 32-pair SDM bank qualified.** The 128-byte explicit table remains the practical choice for these separated keys. [Complete paired outcomes](outcomes.json)

## 1. Frozen hypothesis and predictions

Weakly weighted peripheral locations might dilute reliable votes from more strongly matched locations. Holding the accessed locations and counters fixed, the primary squared-weight decoder had to gain at least 41 masked payloads out of 2,048 over *both* linear and flat weighting on the same three or more banks. On every bank it also had to improve realized and tie-averaged exact recall over linear, avoid increasing BER, and cost no key more than two net recalls out of 64. Independently, the original M32 usability prediction required at least three banks to qualify, including every clean payload correct on all four banks. [Independent proposal](independent-proposal.md) · [Reviewed method](reviewed-method.md)

## 2. Exact method and deviations

We used the four existing M32 stores, all original masked queries, and their archived positive location weights, without modifying the counters or support. Four visible mismatch levels produce positive multiplicities 1, 5, 11 or 15. For each query, we summed the 16-coordinate counter rows separately at each level. Weighting those four sums by 1, by their multiplicities or by squared multiplicities gives flat, original linear and primary square votes. Decode each coordinate once by sign, using the same archived independent fair coin on a zero. The original linear rule exactly marginalizes over all 16 possible completions before decoding. Squaring is a deterministic alternative read law with no such probabilistic interpretation. Both changes use only ordinary observed-cue geometry. Ground-truth payloads and key identities entered scoring after all four alternative-output files were sealed.

There were no scientific deviations. The original generating input order, eight stored baseline cells, complete clean results and scores were verified. The check benefited from a pre-release engineering correction to bind the exact source checkout and include the final receipt in the file budget. No radius, weights, cutoffs, coins or supports were tuned. [Frozen common contract](../../docs/ASSOCIATIVE_INFORMATION_ROUND2.md) · [Static corrections](engineering-review.md)

## 3. Complete inventory, including failed or stopped runs

| Job | Queries and arithmetic | Fits / pair writes |
|---|---|---|
| AI2-A-CHECK | One registered test, four hand-written weight queries and 12 two-coordinate vote/sign vectors. One malformed code rejected as designed, two tie-average cases and four guard boundaries | 0 / 0 |
| AI2-A-WEIGHT | 4 roots × 32 keys × 64 original masks = 8,192 queries. 32,768 length-16 shell sums, 8,192 original linear vote/sign replays and 16,384 new readouts (flat and square) | 0 / 0 |

Both jobs completed on their first release. There were no stopped or failed jobs, new scientific data, new masks, training, debiasing, trials on alternative exponents or scientific RNG draws. Reporting also used the same 8,192 sealed masked table responses and 128 clean responses per method. Clean SDM location weights are binary, hence the three clean laws coincide exactly. [Execution inventory](execution-v2.json) · [Full raw manifest](raw-manifest.json)

## 4. Baselines, outcomes and guardrails

Every clean payload was recovered on every bank under all three SDM laws. The table returned all 2,048 masked payloads per bank, with zero errors and a worst key of 64/64. The masked exact minimum was 1,946/2,048, the wrong-bit maximum was 327/32,768, and each key had to reach at least 58/64. Each triple below is **exact payloads / wrong bits / worst-key hits**. Banks use the common root prefix 251125.

| Bank | Flat | Original linear | Squared | Square minus linear, exact | Square minus flat, exact |
|---|---:|---:|---:|---:|---:|
| 101 | 728 / 2,623 / 3 | 1,817 / 410 / 33 | 1,894 / 379 / 39 | +77 | +1,166 |
| 102 | 1,009 / 2,759 / 0 | 1,825 / 613 / 12 | 1,911 / 524 / 28 | +86 | +902 |
| 103 | 880 / 2,372 / 2 | 1,905 / 272 / 35 | 1,945 / 353 / 47 | +40 | +1,065 |
| 104 | 1,010 / 2,292 / 0 | 1,897 / 354 / 16 | 1,938 / 405 / 27 | +41 | +928 |

All four squared cells failed masked exact, BER and worst-key usability. Bank 103 missed the aggregate whole-payload threshold by one and lost the BER guard that linear had previously passed. Its worst key was eleven recalls below its required 58. Flat failed every masked usability guard on all four banks. The matched table passed all of them. Reweighting does not change any earlier linear result.

**Where repairs came at a cost.** The fractions below are whole-payload repairs/losses on the same queries. The opportunities column counts erroneous original linear reads. Corrections relative to the table are impossible because it had zero errors.

| Bank | Linear error opportunities | Square vs linear | Square vs flat | Linear vs flat | Worst net key change, square vs linear |
|---|---:|---:|---:|---:|---:|
| 101 | 231 | 95 / 18 | 1,182 / 16 | 1,098 / 9 | −3 |
| 102 | 223 | 101 / 15 | 907 / 5 | 816 / 0 | −1 |
| 103 | 143 | 57 / 17 | 1,076 / 11 | 1,032 / 7 | −3 |
| 104 | 151 | 55 / 14 | 939 / 11 | 891 / 4 | −4 |

Banks 101, 102 and 104 cleared the joint 41-payload margin against both comparators. Bank 103 gained 40 against linear. The candidate passed positive net gains and expected exact gains on all four. Its BER worsened on banks 103 and 104. The worst net change for any key broke the two-loss guard on banks 101, 103 and 104. Only 102 met all its within-bank mechanism guards. The earlier hardest key actually improved on *every* root (below). Other keys supplied the disqualifying adverse changes, including key 21 on 101, key 5 on 103 and keys 1 and 3 on 104. A guard on the minimum score alone would have hidden them.

| Bank | Earlier hardest key ID | Earlier → squared /64 | All keys below 58 after squaring |
|---|---:|---:|---|
| 101 | 26 | 33 → 39 | 4, 6, 18, 20, 26, 28, 29, 30 |
| 102 | 28 | 12 → 28 | 11, 12, 17, 23, 28, 29 |
| 103 | 27 | 35 → 47 | 2, 6, 15, 16, 19, 27 |
| 104 | 26 | 16 → 27 | 1, 21, 26, 27, 31 |

The complete 32-key rows for each rule, previous sub-58 keys and their complements, paired repair/loss and both-wrong counts for each key/contrast, and the 16 output-coordinate errors are in the compact results. [Four bank records](outcomes.json)

**Tie and interference diagnostics.** Squaring reduced zero output coordinates from 57, 58, 36 and 34 to 14, 10, 8 and 7. Expected exact probability conditional on the existing votes and independent fair tie coins rose from .8870/.8904/.9303/.9255 to .9255/.9329/.9495/.9463. Tie-averaged BER also worsened on the final two roots (.00821 → .01074 and .01089 → .01231). On coordinates that were non-tied under both laws, squared weights repaired/broke 129/107, 193/116, 82/169 and 85/132 bits. The failure of the BER guard persists in the larger body of coordinates with determinate signs. The complete evidence separates created, resolved, retained and absent ties and their bit-level repairs and losses for all three contrasts.

Signed contributions show how a relative shift inside one fixed set can flip either way. For bank 103's 82 non-tied bit repairs, the level-11 contribution in target-signed units went from +605 to +6,655 in aggregate. On its 169 non-tied bit losses the same level went from −1,881 to −20,691. On that bank's earlier hardest key alone, 17 previously non-tied bit errors were repaired and five previously correct non-tied bits were lost. These are sums for selected changed coordinates, not independent causal estimates for individual stored identities. [All signed shell strata](outcomes.json)

## 5. Uncertainty and independent-unit counts

The four independent root banks are development units. These are the same arrays and difficult keys that motivated the intervention. All alternative predictions were prospective, but inference is conditional on this prior exposure. Masks, bits, repeated looks at a key, and the three read laws are dependent observations. The rootwise net gains of 40–86 whole payloads coexist with four original usability failures and distinct adverse per-key changes. Four positive signs have two-sided sign-test probability .125 under equal signs. The study supplies neither a general equivalence bound nor a population guarantee for changing weights.

## 6. Learning curves and optimization adequacy

Round two ran no acquisition, optimizer or validation selection. The original native calibration and M8/M16/M32 loading curve remain intact: two native calibration passes, and 4/4, 3/4, 0/4 linear SDM qualifications. The one-pass stores and all 32 clean bindings per bank stayed fixed. A change in masked response here is entirely attributable within this computation to a changed read rule and its sign threshold. That limited attribution does not tell whether another layout, write rule or learned retrieval model could use the observations more efficiently. [Initial reference report](../associative-information-a/report.md)

## 7. Memory, exposure, timing and compute accounting

At M32, 32 independent supervised 16-bit payloads supply 512 nominal ensemble bits given the keys. Reusing 8,192 queries adds no new stored payload information. The SDM has 2,048 bytes of packed addresses and 131,072 bytes of float64 payload counters per bank. The deployed table requires 128 bytes for the 32 packed key/value records. Its visible-key scan is ordinary and has a unique match by the supplied separation-six geometry. It needs neither the target ID nor an external clean-key route.

The analysis used integer-exact shell reductions on cached geometry. Ordinary uncached deployment would need to inspect all 1,024 hard addresses per read; cached postprocessing performed zero fresh geometry scans. All rules read the same positive locations (root means 75.48, 74.58, 74.11 and 75.20, spanning 49–102 across the four banks). The shared shell sums accessed respectively 2,473,328, 2,443,760, 2,428,432 and 2,464,096 counter coordinates once per root. These are 16-counter rows, not single active neural units. The three logical linear combinations use four 16-dimensional shell sums on each query. For computation, archived int8 counters were checked against the previously stored float64 state hash and expanded to int64. Per-root cached shell arrays of shape 2,048×4×16 int32 occupy 524,288 bytes; evaluator weights, votes, coins, labels, controls and Python/NumPy/Torch overhead are additional. The reported runtime measures this cached study and scoring, not deployment latency.

| Supervised job | CPU seconds | Wall seconds | Peak sampled tree bytes |
|---|---:|---:|---:|
| Constructed check | 1.322668 | 2.051459 | 283,230,208 |
| Weight experiment and scoring | 1.536349 | 2.051595 | 301,481,984 |

Internal science high-water RSS was 285,294,592 bytes. The external one-second polling can miss shorter peaks and double-count shared pages. Both jobs stayed within their separate caps. Together their eight canonical files total 493,691 bytes including receipts; the tracked compact outcomes add 90,878 bytes per checkout. Raw predictions and counters were not duplicated into Git. Round two uses none of the four remaining A acquisition opportunities or the verification reserve. [Check receipt](../associative-information-campaign/jobs/AI2-A-CHECK.json) · [Science receipt](../associative-information-campaign/jobs/AI2-A-WEIGHT.json)

## 8. Reproducibility checks and source fingerprints

Generating checkout `634852f8e030239fa8b6e168a9a909c1d2b6fc11`, source fingerprint `92bf62831d96613d1ef52a6e0bbd14cd3210f5abd73694293fdcc3afc66e1209`, Python 3.12.13, NumPy 2.5.4, Torch 2.14.1, CPU deterministic with one intra-op, inter-op and library thread. Science release SHA-256 `7966b081efad8443294d79aecc95ee7d0833e2d71bf551840f32703d0674e10d`. The source, expected checkout, loaded module paths, original 32-key bank/state hashes, tensor dtypes/shapes, ordered identities and paired query/label digests were checked before scoring. The job verified every original linear raw vote and sign, prior per-key scores, pre/post counter and state hashes, and the exact read counts. Every original read had already passed an independent algebraic audit.

The prior source and archive identities are preserved in the compact result. Current outcomes SHA-256 is `5f59fe4969e8f7b7316462403626a00012211ff2a353e6e905cd05596ee7cddb`. Raw file manifest SHA-256 is `764e83f0e38b7ee78135421a2044ec929ef64d299663223536705d0f397b896b`. The four raw NPZ files hold registered alternative votes and hard predictions in flat/square order; the original row order and linear arrays remain in the separate canonical R1 archive. Independent raw reconstruction requires both local archives; a clone contains hashes and compact metrics. [Current raw manifest](raw-manifest.json) · [Initial raw manifest](../associative-information-a/archive-manifest.json) · [Commands](commands-v2.md)

## 9. Strongest alternative explanation

The original multiplicities already exploit useful distance information. Removing their scale with flat weighting sharply reduced whole-payload recovery on all banks. Squaring the same multiplicities amplified rows that helped many query bits but also amplified contamination in some rows; the resulting errors could concentrate on different keys or hit more bits within remaining wrong words. The raw margin flips support both signs of that explanation. Neither the shell sums nor the paired signs identify a unique interfering stored payload. A finite successful change in whole-word accuracy does not imply that further concentration, or a new fitted weighting law, would solve the remaining failures. The table exploits the fact that the visible coordinates already identify one stored key. It recovered the payload reliably without the overlapping counters or their interference.

## 10. Conclusions, limitations and proposed follow-up

Retain the table for this lookup requirement. Ordinary vote concentration on an unchanged support causally raised aggregate exact recall on every previously scored bank, but the frozen guard against harm to difficult keys and the BER guard both failed. Weighted retrieval merits keeping as a diagnostic reference; this final round provides no basis for further exponent tuning on these banks or for advancing it as a usable alternative here. The result isolates the effect of combining stored evidence under this circuit, leaving the identity of individual interfering writes unresolved. The earlier native replication and clean recovery stand. There were no new experiences, actions, learned assemblies, associations or improvements through sensorimotor play. The approved final round ends with this result.

**Publication candidate.** A read rule can recover dozens more whole payloads while causing additional bit errors or making individual keys less reliable. Root 103 captures the distinction: 57 repaired payloads and 17 newly broken, yet total wrong bits rose from 272 to 353, and the most adverse per-key change was −3. The table stayed perfect at 128 live bytes. This example has a direct paired control and a fixed acquired memory, but remains tied to a supplied codebook, four exposed banks and one prespecified weighting change. Before public use, verify the raw alternative votes and original source, include both BER and all-key guard failures, and retain the judge's independent interpretation alongside the neural track. No publication action is authorized. [Sealed results](outcomes.json)
