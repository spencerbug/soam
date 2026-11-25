# SOAM-118 · Sparse modulation at matched active population

**Decision from A's frozen screen. Stop A's proposed fresh-bank follow-up.** With 20 participating neurons per single-query settling step, A recovered every 8-association cue on both banks. At 24 associations it recovered 780 and 941 of 1,536 cues. Compact RNN20 recovered 1,255 and 1,326. Multiplicative modulation improved the matched sparse architecture on both banks, but the larger reservoir delivered no additional qualified load under this fitting protocol. The continual improvement in validation curves leaves the architectural ceiling unresolved.

## Frozen hypothesis and predictions

Cue-specific hard admission of 10 of 64 content neurons, plus 10 controller neurons, would allow 24 associations to qualify where compact RNN20 and otherwise identical ordinary sparse recurrence qualified only at 8. Qualification requires exact and unique-nearest identity accuracy each ≥.95, BER ≤.01, and every target ≥58 exact responses per 64 cues. On **each bank**, the high-load candidate also had to exceed each comparator by ≥31 exact responses with no worse BER or worst-target recall. The learned-routing interpretation added independently fitted address and controller alternatives, two finite causal tests and a ≥.10 route-similarity excess. Prefix retention allowed at most 10 net losses of 512 matched cues. [Prospective criteria](reviewed-protocol-v1.md)

## Exact method and deviations

Every recall starts with a reset. A takes the fixed dense Q projection of the 16-coordinate cue, computes ten learned scalar address means and sequentially decodes ten distinct lexical indices. The initial ten controller states are tanh of those means. The ten content states start at zero. A gathers the selected P projection rows and four active recurrent blocks, then makes 12 simultaneous half-relaxation updates. The controller modulates each selected content drive multiplicatively. Learned linear readouts of both fields produce 16 logits. Support is fixed across each episode. Distinct, preassigned controller/content roles, lexical ordering and episode duration are supplied. There is no target-label input, stored target-index map or autonomous graph growth in A.

The ordinary sparse arm removes the multiplicative sigmoid and learns its own address policy. The frozen-address arm holds its discrete policy at initialization while training the continuous pathways. The controller-only arm learns its own 10-unit solution. All neural arms get the same 1,200-update Adam protocol, batch 32, learning rate .01, mean-square penalty .0001 and norm clip 1. Validation occurs at zero and every 50 updates. Selection takes the earliest lowest validation BCE. On 25% of presentations in addressed arms, training perturbs one slot with Gaussian noise, SD .35. The learned discrete policy uses a score-function gradient with detached mean of the other 31 reconstruction errors as baseline. Exact output uses sign after 2 sigmoid(logit) − 1, with zero decoded as +1. Unique nearest clean target measures identity separately. [Initializers](preimplementation-contract.md) · [Scoring](scoring-and-implementation.md)

**Telemetry deviation.** The proposal requested actual sigmoid gate values. The archive retains serviced and nonzero states at each step, support IDs, predictions and intervention outcomes, but omits the individual gate amplitudes. The half-relaxation and tanh bound the controller state to [−1,1], hence each multiplier to approximately [.269,.731]. This is an analytic bound only. The omission limits interpretation of gate strength or saturation. The archived strict support follows directly from indexed gather operations and served counts. No model rerun filled the missing values. No method, criterion, data, initializer or fitting budget changed during execution.

## Complete inventory including failures

All 28 physical rows completed. The 22 scientific neural fits comprise 12 sparse fits (three policies × two roots × both loads), two high-load controller-only fits and eight shared RNN20/FF20 fits. There are four shared no-fit BANK rows, one candidate fixture and one full candidate repeat. There were zero failed, stopped, restarted, excluded or additionally tuned trials. The fixture was a separate 50-update, 1,600-presentation exposure at root 25112591, with 674 distinct records from its 792-record bank and 1,536 queries per probe. The exact repeat at 25112501/M24 consumed a full 1,200-update fit. Neither contributes a third scientific replicate. Scientific A/B share exactly the same eight trained compact and four BANK control artifacts. A physically executed 24 fitting attempts and receives 20 charged fits after sharing. All IDs, phase, CPU, wall time and artifact sizes are in the inventory. [Inventory](inventory.tsv) · [Original ledger](archive/ledger.json)

## Baselines, outcomes and guards

Roots 01 and 02 denote 25112501 and 25112502 throughout. Each row lists exact responses in paired-root order. High-load error columns count erased/visible bit errors on each root. Per root, 6,144 erased and 18,432 visible coordinates were scored at high load. Low-load candidate, compact RNN20, ordinary sparse, frozen address and FF20 all qualified on both roots. No trained model qualified at high load. Explicit BANK returned every full pattern at both loads and both roots.

| Method | M8 exact /512 | M24 exact /1,536 | M24 identity /1,536 | M24 worst /64 | M24 BER, % | M24 erased/visible by root |
|---|---|---|---|---|---|---|
| Modulated | 512, 512 | 780, 941 | 1,514, 1,506 | 19, 22 | 5.22, 4.01 | 666/616, 458/528 |
| Ordinary sparse | 508, 511 | 733, 725 | 1,488, 1,497 | 8, 10 | 5.91, 5.66 | 731/721, 658/732 |
| Frozen address | 509, 501 | 777, 858 | 1,495, 1,508 | 21, 21 | 5.58, 4.96 | 631/741, 603/617 |
| Controller only | Unrun | 816, 1,108 | 1,515, 1,498 | 1, 24 | 4.96, 3.52 | 672/547, 494/371 |
| Compact RNN20 | 511, 509 | 1,255, 1,326 | 1,524, 1,518 | 43, 42 | 2.11, 1.97 | 371/147, 333/152 |
| Compact FF20 | 512, 512 | 1,269, 1,306 | 1,536, 1,536 | 41, 44 | 1.31, 1.11 | 311/11, 264/8 |
| Explicit BANK | 512, 512 | 1,536, 1,536 | 1,536, 1,536 | 64, 64 | 0, 0 | 0/0, 0/0 |

The candidate passed only the high-load identity guard among the four ordinary metrics. All 24 targets fell below 58/64 on root 01 and 23 on root 02. Target 13 on root 01 and target 11 on root 02 were the hardest, with 19 and 22 correct. All tested matched 20-unit neural arms qualified at 8 (.4 associations per active neuron). None qualified at 24 (1.2 per active neuron). Loads between 8 and 24 remain unmeasured. The joint primary result is an informative negative for this training budget. [All scores, hardest IDs and target distributions](scores.tsv)

**Aligned high-load cues.** Against ordinary sparse, modulation repaired 377 while losing 330 on root 01, and repaired 458 while losing 242 on root 02. Net gains 47 and 216 both exceeded 31, and BER and worst-target recall improved both times. Against compact RNN20, the corresponding counts were 137 repaired/612 lost and 114/499. Candidate BER and worst-target recall deteriorated on both. Against FF20 the two nets were −489 and −365. Each comparison used identical target and mask IDs. [Paired repairs, losses and per-target counts](paired-cues.tsv)

**Prefix retention.** Separate M24 fits recovered 249 and 357 of the same 512 prefix queries that M8 recovered perfectly. Net losses 263 and 155 substantially exceed 10. Compact RNN20 lost net 76 and 75, and FF20 lost 84 and 69. Only BANK passed both. This is cross-load sensitivity under refitting from scratch. It provides no estimate of sequential forgetting after adding patterns to a trained system. [Paired prefix evidence](prefix.tsv)

**Learned-route and content tests.** Each M24 threshold on absolute performance differences requires ≥31 extra exact responses.

| Criterion | Root 01 | Root 02 | Joint |
|---|---:|---:|---|
| Advantage over fitted frozen address | +3 | +83 | Fail |
| Advantage over fitted controller only | −36 | −167 | Fail |
| Ordinary minus all-step content clamp | +630 | +660 | Pass |
| Ordinary minus cyclic route derangement | +387 | +379 | Pass |
| Within-minus-between-target Jaccard ≥.10 | .02082 | .01623 | Fail |
| Ordinary minus readout-only suppression, descriptive | +620 | +685 | No threshold |

Both derangements changed every selected set while preserving their multiset, 10 serviced contents and 10 serviced controllers per step. The clamp preserved routing and reduced content nonzero count to zero throughout. The fitted model uses its content and cue-specific routes. A controller trained on its own nevertheless recovered more high-load exact patterns. At high load within/other-target Jaccards were .13856/.11774 and .13443/.11820, giving little target-specific excess. At low load the excess was .05617 and .04994. Root 01 versus frozen address repaired 376 and lost 373, including 35 more erased-bit errors despite 125 fewer visible-bit errors. This rules out reading an aggregate improvement as uniformly better completion. [Probe outcomes](mechanisms.tsv) · [Aligned differences](paired-cues.tsv)

## Independent units and uncertainty

There were two independent bank roots. Mask responses from the same target, targets within a fitted bank, repeated checkpoints, and the exact-repeat run share data or weights. Conditional high-load exact recall ranged from 50.8% to 61.3% across the two candidate fits. The ordinary-sparse advantage spanned +47 to +216 responses, while the compact-RNN deficit spanned 385 to 475. These are observed paired ranges. No precision-qualified population estimate or equivalence inference follows. Pairing strengthens within-bank contrasts. The primary failure occurs independently under the predeclared rule on each bank.

## Learning curves and optimization adequacy

High-load candidate validation BCE continued to fall, with terminal checkpoints selected on both roots. Values below show BCE and exact validation recall, with 768 held-validation cues per root. The full 577 validation checkpoints include all controls, fixture and repeat. Every neural fit had false terminal plateau; no fit reached even the descriptive historical criterion at an earlier checkpoint. The exposed endpoints support a budget-specific routing decision and leave asymptotic optimization and representation capacity unresolved.

| Update | Root 01 BCE / exact | Root 02 BCE / exact |
|---:|---:|---:|
| 0 | .7811 / .0000 | .7498 / .0013 |
| 200 | .3307 / .1133 | .3211 / .1237 |
| 600 | .2175 / .2643 | .1749 / .4349 |
| 1,000 | .1621 / .4297 | .1314 / .5755 |
| 1,200 | .1487 / .5065 | .1148 / .6172 |

Compact FF20 also selected the horizon on both high-load banks, with BCE .04050 and .03600. Compact RNN20 selected updates 950 and 1,200, with BCE .07156 and .05266. Both compact controls were stronger on held-out exact completion than A. Selecting by validation preceded the screen. A mean-gradient from noisy discrete admission may be harder to fit than a continuous dense map; these trajectories do not identify the cause. [All curves](curves.tsv) · [Selected endpoints, plateau and optimizer receipts](fits.tsv)

## Memory, exposure, time and compute

At admission A evaluates the fixed 16×16 Q transform and 10 affine address outputs. It sequentially ranks ten distinct lexical IDs, reads ten 16-element rows from a stored 64×16 P matrix, and applies four 10×10 recurrent blocks per settling step. The monitored single-query reads served and had nonzero values in exactly 10 of 64 content indices and all 10 controllers on every ordinary step. The 54 unselected content indices were absent. Sixteen decoded output coordinates are serviced separately. The total installed neuronal population is 74. Inference retained 20 float64 state scalars and 10 int64 route indices. Admission starts with ten nonzero-eligible controller states and zero content. FF20 has a single hidden step.

| Method | Trainable scalars | Persistent bytes incl. fixed maps | Retained runtime state/route bytes | Estimated deployment bytes | Base MACs per ordinary query |
|---|---:|---:|---:|---:|---:|
| A / ordinary sparse | 6,920 | 65,600 | 240 | 78,640 | 5,696 |
| Frozen address | 6,920 | 66,960 | 240 | 80,000 | 5,856 |
| Controller only | 456 | 5,696 | 80 | 7,216 | 1,776 |
| RNN20 | 756 | 8,608 | 160 | 10,368 | 5,440 |
| FF20 | 676 | 7,456 | 0 retained | 8,416 | 896 |
| BANK at 8 / 24 | 0 | 1,024 / 3,072 | 0 retained | 3,776 / 10,304 | 96 / 288 visible comparisons |

A's 12,800-byte analytical single-query workspace allowance includes gathered matrices and intermediates. The MAC estimate excludes nonlinearities, rank comparisons, loads, Python overhead and observation instrumentation. Ordinary M24 retrieval used 91,175 and 91,356 rank comparisons across the 1,536 queries. BANK's packed target-only lower bounds are 16 and 48 bytes; the implemented model stores full float64 patterns and scans all candidates. Projector, readout, estimated deployment and Adam/gradient memory are separately itemized. [Resource inventory](model-resources.json)

Storage used parallel 32-query batches. At high load, candidate content-union sizes ranged 41–55 (mean 49.252) and 40–57 (mean 48.490). With the 10 controllers these exceed the single-query active budget. Storage touched 59 and 58 content indices across its trajectory; ordinary screen unions were 57 and 58. Validation batches of up to 128 reached 56 and 55 distinct contents. Single-query effective states, aggregated per original training forward, had min=max=10 for both serviced and actual nonzero content and controller. Adam/gradient tensors cost an additional 166,080 bytes by scalar accounting, plus gradient clipping, dense penalty scans, snapshots and the charged score estimator. Its training intermediates include 32 per-example BCEs, the detached leave-one-out baselines, flags, sampled slot/noise and log probabilities. On the two high-load runs 9,727/9,531 exploratory flags yielded 8,671/8,470 changed supports. Each 38,400-presentation trajectory also counted more than 2.27 million diagnostic mean-route comparisons, as well as its actual admission work. Archive instrumentation captures all per-example support IDs; each stored int64 training-index array contains 38,400 entries and its uint8 route array contains ten entries per presentation. At high load there were 2,641,859 of 8,295,515 and 2,758,220 of 8,293,688 observed parameter-element changes outside the physical batch's content union. Adam/regularization therefore afforded no write protection there. [Training participation and writes](fits.tsv)

Patterns were 16 bipolar coordinates with pairwise Hamming distance ≥6. Each target supplied 32 fixed training corruptions plus one clean example, 32 validation masks and 64 screen masks, across disjoint pools of 600/600/620 four-erasure masks. A full fit at loads 8/24 saw all 264/792 training records through 38,400 replay presentations. At M24 the stored training/validation corpora use 215,424/208,896 bytes. This represents 24 clean target associations under artificial masking on each high-load bank. It provides neither new world observations on replay nor action-derived learning. All 24 fits including fixture and repeat used a total 884,800 presentations. The A physical archive is 22,242,600 bytes. Concurrent external monitor measurements:

| Phase | Physical fits | CPU s | Wall s | Peak sampled tree bytes |
|---|---:|---:|---:|---:|
| A fixture | 1 | 3.743212 | 4.135894 | 344,686,592 |
| A screen, including repeat and BANK | 23 | 68.675433 | 67.906043 | 348,553,216 |
| A archive-only analysis | 0 | .150279 | 1.029524 | 24,543,232 |

The paired tracks overlapped in wall time. A's summed phase wall time is 73.0715 s, including analysis. The shared controls' model-level 6.333894 CPU s and 6.337778 wall s split evenly between A and B; these are already included in A's physical screen. Shared tests and coordinator verification are tracked separately in the campaign ledger. Sampled process-tree RSS can miss peaks and double-count shared pages. These timings include diagnostics and concurrent activity; they do not establish energy or isolated latency gains. [Analysis receipt](analysis-receipt.json) · [Campaign audit](../sparse-modulation-campaign/initial-audit.json)

## Reproducibility and source fingerprints

Generating commit 091170747736c2d9e92b65dc723bde7a431cde36; common 26-path SHA-256 fingerprint dc659e6916287b00ad8101994b0305b36ea604625f35b2f4324f74311e57f317. Source files and per-path digests are archived. Python 3.12.13, Torch 2.14.1, NumPy 2.5.4, arm64 macOS 26.6.2, float64/deterministic CPU, one Torch/interop/BLAS thread. Scientific roots 25112501/02, projector seed 25112599; per-matrix, presentation and corruption streams and actual exposure hashes are recorded by trial. The full root-01 high-load repeat reproduced checkpoint/optimizer/selected tensors, every saved numerical array, curve and ordinary/probe metric exactly apart from timing. The initial coordinator audit verified paired source and artifact hashes. The separate pre-registered zero-fit analysis verified every per-trial file hash and reconstructed the scientific exact, unique-nearest identity, error partitions and per-target counts from archived predictions and recorded BANK targets. Fixture metric checks used its stored counts, without reconstructing a fixture bank. [Source and versions](archive/source.json) · [Analysis command](analysis-command.txt) · [Machine evidence](scores.tsv)

## Strongest alternative

The fixed lexical rank decoder converts small changes in the same cue's ten continuous means into different gathered weights. Scarce correlated experience per selected submatrix and noisy score gradients could hurt ordinary reconstruction even when trained retrieval depends causally on its chosen support. The controller-only and compact alternatives are serious on the observed data. A continuous FF20 using the same 20-unit peak and under one sixth the base MACs recovered hundreds more high-load cues, qualifying fully on identity while still failing worst-target and BER guards. A trained controller alone exceeded A's exact scores on both banks while every subtype had imperfect high-load qualification. Large clamp/derangement effects therefore establish dependence within an already-trained solution and do not identify a capacity benefit. Other explanations include reduced useful content width from allocating half the budget to controllers, coupled learning of discrete addresses and continuous drives, and insufficient optimization. The comparison cannot disentangle them.

## Conclusions, limitations and follow-up

Keep the bounded positive observation that modulation beat the otherwise matched sparse model on both roots. Preserve explicit lookup and compact dense controls. A's conditional fresh-bank transport experiment required a complete positive primary signature, which failed. Stop this A branch's proposed second-round fit request. This is a decision about the tested implementation under the frozen protocol. Architecturally different modulation or a different training rule would need a fresh prioritization decision.

The trained behavior is supervised recall of familiar patterns after reset. It does not identify learned spatial compartments, discover entry neurons/topology, preserve active ongoing state, acquire persistently during inference, choose or learn actions, or demonstrate online exploration, grid codes or play. The strongest north-star constraint is that matching hard active counts alone did not offset the cost and accuracy loss against competent dense alternatives. How sparse compartmentalization might arise from shared graph dynamics remains open.

## Publication candidate

One possible research-note finding is that strict sparse participation and causal reliance on routed content can coexist with worse usable recall at equal active population. Both the scope and counterexample matter: the sparse modulated system beat its matched ungated sparse alternative by 47 and 216 exact recalls at load 24, yet lost 475 and 385 to compact RNN20. The same-target overlap criterion failed, the ten-unit controller alone produced more exact responses, and neither high-load candidate reached an optimization plateau. Any publication would need independent verification against locked arrays, clear labeling of supplied address geometry and missing gate-amplitude telemetry, and a precise distinction between tested-load failure and architectural capacity. Two synthetic banks cannot support a broader population, energy or biological claim. Publication remains an owner decision.
