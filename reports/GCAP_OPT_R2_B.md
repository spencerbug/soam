# Balanced replay repaired hard associations and displaced errors onto others

**Locked final-round development result, November 24, 2026.** Redistributing the same training records across minibatches helped six of the eight anchor-defined hard associations on root 24112403 and all eight on root 24112404. Yet on the first bank, the remaining 24 associations lost 42 net exact responses, leaving only **4 additional correct cues out of 2,048**. The second bank gained **56 out of 2,048**. The frozen requirement was at least 41 on each bank, plus validation and nondegradation guards. Balanced replay therefore failed the prespecified two-root rule. GATE did not qualify at 32 associations under either policy. FF and BANK qualified on both roots. [Protocol](../docs/GCAP_OPT_R2_TRACK_B.md) · [manifest](gcap-opt-r2-b/manifest.json) · [all guard results](gcap-opt-r2-b/cell_outcomes.md)

## Fixed exposure, changed batch composition

Each bank contained 32 supplied, separated 16-bit targets. The learner practiced the same 32 partial views plus a clean cue per target, using a frozen projection and full-target BCE. Adam used .01 and the same initialization for each GATE pair. Each fit received 38,400 presentations. Every 50 updates, B redistributed the anchor’s 1,600 sampled records by target, dealing their original positions cyclically into 50 batches of 32 and restoring original source order within each batch. Each emitted block had the **exact same record multiset** as its anchor block, including duplicate cues and clean slots. These identities organize offline replay. The neural model never saw an association ID or target bank during inference. The lowest validation BCE across 25 checks selected the checkpoint, with ties resolved in favor of the earlier update.

| Exposure | Root 24112403, anchor → balanced | Root 24112404, anchor → balanced |
| --- | ---: | ---: |
| Mean distinct targets per minibatch | 20.40 → 30.25 | 20.42 → 30.15 |
| Minimum distinct targets per minibatch | 15 → 25 | 15 → 24 |
| Longest target omission, consecutive updates | 11 → 18 | 8 → 23 |
| Total presentations per target, range | 1,127–1,247 in both | 1,108–1,318 in both |
| Clean presentations | 1,220 in both | 1,167 in both |

Every target's 50 within-block counts differed by at most one across balanced batches. The **longest omission streak increased** on both roots. A target appearing fewer than 50 times in a block can have consecutive empty batches under cyclic dealing. Greater mean representation per batch therefore coexisted with longer gaps for some targets. The manipulation changes the sequence of gradients and Adam's moment history together. Target counts alone cannot establish per-target gradient influence. All 24 block checks per fit, full ordered arrays, diversity histograms and per-target omission lengths are archived. [Exposure records and source streams](gcap-opt-r2-b/paired_results.json)

## Gated retrieval on the same cues

Each root provided one paired training realization and 2,048 distinct screen queries. Every association had 64 queries, matched across policies by its mask ID.

| GATE measure | Root 24112403, anchor → balanced | Root 24112404, anchor → balanced |
| --- | ---: | ---: |
| Exact responses | 1,833 → 1,837 (+0.20 pp) | 1,823 → 1,879 (+2.73 pp) |
| Identity accuracy | 98.63 → 98.93% | 98.58 → 99.32% |
| BER | 1.453 → 1.318% | 1.355 → 1.047% |
| Minimum correct per target | 44 (ID 9) → 38 (ID 9) | 45 (ID 28) → 44 (ID 0) |
| Selected BCE | .042126 → .048541 | .044418 → .033397 |
| Selected update | 1,000 → 950 | 850 → 950 |
| Erased-bit errors out of 8,192 | 323 → 291 | 307 → 237 |
| Visible-bit errors out of 24,576 | 153 → 141 | 137 → 106 |

The common signal required ≥2 points more exact recall, strictly lower selected BCE, ≤1/64 decline in minimum target recall, and ≤.001 increase in BER on **each** root. Root 24112403 passed only the BER guard. Root 24112404 passed all four. Absolute usability required ≥95% exact and identity recall, ≤1% BER, and ≥58/64 exact for each association. Each GATE arm met only the identity guard on both banks. The two independent exact-recall changes range from +0.20 to +2.73 points. The study provides an informative negative for its declared rule, with insufficient roots for a population effect, confirmed equivalence, optimal training time or maximum capacity.

## Aligned repairs and losses

The hard set consists of the eight lowest validation exact counts for the anchor at its selected checkpoint. Ties used ascending target ID. Screen masks were disjoint from validation masks. All eight targets had anchor errors on each bank, giving 103 and 91 opportunities for repair. The method-specific count prediction required ≥6/8 targets with positive net change and ≥16 net repairs in the hard set. These component thresholds passed on both banks; the joint test also required the whole-bank criteria above.

| Selected group | Root 24112403, repairs / losses (net) | Root 24112404, repairs / losses (net) |
| --- | ---: | ---: |
| All 32 targets | 142 / 138 (+4) | 170 / 114 (+56) |
| Eight ranked hardest for anchor | 72 / 26 (+46), 6 improved | 65 / 11 (+54), 8 improved |
| Other 24 | 70 / 112 (−42) | 105 / 103 (+2) |
| Eight ranked hardest for balanced fit | 32 / 73 (−41), 2 improved | 38 / 48 (−10), 4 improved |

On the first bank, the anchor's hard IDs in rank order were 14, 20, 9, 21, 25, 8, 5, 15. On the second they were 31, 29, 5, 7, 8, 14, 30, 6. The two rankings for the same bank shared three and two IDs respectively. Both arms had ties at the eighth/ninth boundary on both roots. Reversing which arm supplied the ranking reversed the sign of the eight-target net effect on both banks. The hard-set result is conditional on selecting weaknesses of one particular fit. The cue alignment establishes actual repairs. It cannot identify intrinsic target difficulty or establish that more balanced target counts uniquely caused that pattern. [All 64 target rows, ranks, aligned counts, and threshold crossings](gcap-opt-r2-b/association_counts.md)

In root order, balanced replay brought 6 and 10 targets up to the 58/64 guard, while 6 and 6 others fell below it. Respectively 73 and 55 identical cues remained wrong for both arms. Summing the per-target reference E(anchor)×E(balanced)/64 gives 28.98 and 18.97 shared errors under random within-target placement at the observed margins. Shared cue difficulty and substantial error exchange can coexist. This comparison is descriptive. It treats no individual cue as independent experimental evidence. Failure classes separating missing-only, visible-only and mixed errors appear for every association in the machine-readable pairs. [Paired scores and group totals](gcap-opt-r2-b/paired_results.json)

![Cue-by-cue repairs and losses by named association](gcap-opt-r2-b/aligned_repairs.png)

## Conventional references and optimization

| Model | Balanced exact, roots 3 / 4 | Balanced worst, roots 3 / 4 | Qualifies 3 / 4 | Deployment bytes |
| --- | ---: | ---: | --- | ---: |
| GATE | 89.70 / 91.75% | 59.38 / 68.75% | no / no | 59,008 |
| MOD | 89.70 / 91.06% | 60.94 / 70.31% | no / no | 59,008 |
| FLAT | 96.24 / 97.17% | 87.50 / 89.06% | no / no | 58,752 |
| RNN | 90.92 / 91.89% | 64.06 / 81.25% | no / no | 25,216 |
| RNN2 | 97.56 / 99.32% | 87.50 / 95.31% | no / yes | 57,472 |
| FF | 98.97 / 99.32% | 95.31 / 90.62% | yes / yes | 53,336 |
| BANK, explicit no-fit reference | 100 / 100% | 100 / 100% | yes / yes | 13,568 |

Only GATE had a fresh fixed-policy anchor, so the other neural families support absolute qualification comparisons under balanced replay. No fresh intervention-versus-fixed effect was measured for them. FF stored the tested 32 associations with 82 hidden units and 53,336 counted deployment bytes. BANK stored the patterns in 4,096 persistent float64 bytes, with 13,568 counted deployment bytes including query workspace. These denominators apply at one tested load. GATE's 32 paired units have 64 retained scalars, 1,584 trainable parameters, 28,800 persistent tensor bytes, 512 state bytes and 29,696 bytes of query workspace. RNN matches its parameter count; RNN2 matches its retained scalar count with 5,200 trainable parameters. The qualifying conventional models remain the practical references.

![Complete validation histories for the six neural families](gcap-opt-r2-b/learning_curves.png)

No GATE fit reached the inherited three-checkpoint plateau. Across the 12 balanced fits and two GATE anchors only RNN2 on root 24112404 reached a plateau, including at the terminal check. The curves and selected checkpoints leave optimization adequacy unresolved. Both balanced GATE fits scored 100% on clean cues, but changing the cue without resetting yielded 3.86% and 0% exact recall. Their mean gate values were .9686 and .9965. Forcing all gates open changed exact recall to 12.99% and 91.31%; removing the content-to-modulation contribution gave 89.70% and 91.89%. These are altered-dynamics diagnostics. The experiment does not establish learned assemblies or a causal benefit of gate recruitment.

## Verification, resources and provenance

B completed 12 scientific fits, one 50-update fixture (root 24112494), and one exact 1,200-update balanced GATE repeat of root 24112403. All 14 physical fits succeeded, with no exclusions or retries. B’s share of two GATE anchors brought the charge to 15. A also supplied both no-fit BANK references and implemented the shared runner/evaluator. B owned the deterministic sampler and independent audit. B’s physical work used 15,650 updates and 500,800 presentations. Inference hashes and energy guards passed. The GATE repeat matched selected weights, optimizer checkpoint, aligned errors, predictions, and both presentation arrays byte-for-byte. [B ledger and artifact receipts](gcap-opt-r2-b/archive/ledger.json) · [shared reference ledger](gcap-opt-r2-a/archive/ledger.json)

An original and delivered 1,200×32 int64 schedule each occupies 307,200 bytes, or **614,400 training-only bytes per scientific fit** before temporary reordering/diagnostic arrays. Each full 1,600-position work array occupies 12,800 bytes. No schedule persists in deployment. The fixed practice inventory has 1,056 target/cue pairs including clean records. Separate cue and target tensors occupy 270,336 bytes, plus 16,896 bytes for training identities and mask IDs. For GATE, Adam moments and gradients cost 38,016 bytes; actual peaks include activations, evaluation and framework overhead. Each balanced GATE training run counted 921,600 energy evaluations, with 26,112 base forward MACs per cue and a further 2,048 MACs per energy evaluation. Backward work and scalar nonlinear operations are outside that estimate.

B’s source commit was `680a82bbb42b9e5cbcc41aa74f17410b5a3bbb8b`. Both track source rosters had fingerprint `d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8`, with deterministic CPU float64, Python 3.12.13, Torch 2.14.1, NumPy 2.5.4 and one Torch intra/inter-op and BLAS thread. Effective run configurations matched after excluding the separate fixture roots 24112493 and 24112494, unused by the scientific cells. The track manifests select different policies. Within each GATE pair the bank, initialized weights, mask partitions, practice/validation/screen inventories and source presentation stream matched. The independent audit verified all 16 cell artifact receipts and re-scored all primary endpoints from original prediction arrays. It regenerated the source slots, reproduced every delivered position with a second implementation, and checked the ordered per-fit cue/target/mask digests and exact multiset for every 50-update block. [Source, seeds and numerical provenance](gcap-opt-r2-b/archive/source.json) · [audit and exact computation](gcap-opt-r2-b/audit.py)

The supervisor measured **2.095 CPU / 3.078 wall seconds** for the fixture and **33.829 CPU / 33.898 wall seconds** for the screen and repeat. Peak sampled process-tree RSS was 342,376,448 bytes. The raw archive has 115 files totaling 19,975,879 bytes. Training ran concurrently with A, so these wall times include contention. Five sampler invariant tests used .13 CPU / .15 wall seconds with no fits. The independent audit, two figure/table render invocations and cross-check against the common scorer used 1.89 CPU / 1.93 wall seconds combined. All 64 named-association comparisons and eight group summaries agreed across the independent and common calculations. Source reading and report writing were outside those numerical timings. [Frozen file hashes](gcap-opt-r2-b/artifact_sha256.json) · [rendering script](gcap-opt-r2-b/render.py)

## Decision and publication candidate

Close this training-policy branch. The manipulation reliably redistributed experience, and the same named anchor-weak associations improved on separate screen masks. It did not repair enough of the bank on both roots to recommend GATE at this load. A conventional feedforward system reliably recovered the supplied memories from partial input under this policy, and BANK remained exact. The tested agent performed offline acquisition and read-only reset recall. It took no actions; it did not discover, differentiate, reuse or reorganize its targets through play.

The public-facing candidate is the first bank's **72 repairs and 26 losses among eight anchor-weak targets, alongside 70 repairs and 112 losses elsewhere**. Showing those four counts makes the difference between hard-group repair and usable memory visible. Mirror rankings and shared-error counts qualify the interpretation. Before publication, the judge should independently replay the agreed mask-ID pairs, validate the ranking tie-break and confirm cross-root counts. These are bounded development results. No additional fitting, gate change or publication is proposed within the campaign.
