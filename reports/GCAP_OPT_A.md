# Late Adam decay stabilizes validation loss but misses the paired recall target

November 24, 2026 · SOAM-113 · Paired development screen, round one · Researcher A

**The fixed decay schedule did not deliver the required two-point GATE recall gain on both fresh roots.** Exact recall changed by −0.195 percentage points on root 24112401 and +3.125 points on root 24112402. Worst-pattern recall and best validation BCE improved in both. Late BCE ranges dropped substantially across both roots. GATE missed the usable 32-association target under both schedules. FF and BANK met all four usability guards on both roots.

This is an informative failure of the prespecified development signal. The observed root-to-root variation leaves the population effect unresolved. Stop this decay calibration here. Its smoother curves provide no basis for a gated-capacity claim or a larger size/load sweep. [Frozen design](../docs/GCAP_OPT_TRACK_A.md) · [numeric manifest](gcap-opt-a/manifest.json) · [complete per-root tables](gcap-opt-a/root-tables.md)

## What changed

Each root supplied 32 familiar 16-bit bipolar targets at minimum Hamming distance six. Every query hid four coordinates. Targets and the corruption schedule were supplied for offline training. Evaluation used new masks for the same stored targets. Transient state started afresh for each main query. The target bank was available only to the explicit BANK reference and evaluator. The neural networks received only the partial cue.

All six model families trained for 1,200 Adam updates at batch size 32, with deterministic CPU float64 arithmetic and one Torch/BLAS thread. The constant arm used .01 throughout. Decay retained .01 through update 600 and decreased geometrically to .001 at update 1,200. Each fit used the earliest checkpoint attaining minimum validation BCE among the initial state and 24 post-update checkpoints. Full-target sign decoding, fixed sensory projection, fixed cue, 12-step settling, regularization and clipping were inherited from GCAP-D1. No episode wrote persistent weights. All prespecified controls, both fresh roots, fixture and exact repeat completed with no failed trials, exclusions, retries or scientific method deviations. Round-one fixed-horizon training differs from the original GCAP-D1 plateau stopping rule. [Historical task and controls](../docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md) · [source snapshot](gcap-opt-a/archive/source.json)

## Paired GATE outcome

Values in a pair run from constant to decay. Improvement in exact recall of at least two percentage points and lower best validation BCE were required in each root, with a worst-pattern decrease of at most 1/64 and a BER increase of at most .001.

| Root | Exact recall % | Identity % | BER % | Worst-pattern recall % | Best validation BCE | Late BCE range | Final minus best BCE |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24112401 | 92.920 → 92.725 | 99.219 → 99.316 | 0.974 → 0.934 | 71.875 → 76.562 | .037453 → .031219 | .029113 → .001526 | .000000 → .000144 |
| 24112402 | 85.400 → 88.525 | 98.926 → 99.756 | 1.761 → 1.239 | 54.688 → 68.750 | .053756 → .045717 | .024218 → .001050 | .023066 → .000381 |

All paired nondegradation guards passed. The exact-recall gain requirement failed on root 24112401, where decay produced four fewer correct responses out of 2,048. It produced 64 more on root 24112402. The absolute usability criteria were at least 95% exact and identity recall, at most 1% BER and at least 90% worst-pattern recall. Both decay roots missed the exact and worst-pattern guards, and root 24112402 also exceeded the BER ceiling. GATE's selected updates were 1,200 versus 1,150 and 950 versus 1,050, respectively. Neither GATE schedule reached the historical plateau anywhere on either root. The narrower last-five-checkpoint BCE ranges match the stabilization prediction but the prespecified joint mechanism signature fails. [Per-root guard decisions](gcap-opt-a/paired-results.json)

![Validation BCE over all 1,200 updates for six model families and two roots](gcap-opt-a/validation-curves.png)

The vertical line marks update 600. Both schedules have identical weights, Adam state, validation history, and ordered training cue receipts at that point in all 12 model/root pairs. All subsequent presented cues remain paired. Across 12 fits per schedule, the historical plateau criterion was observed at least once in two constant and four decay fits and at the terminal update in zero and four. A plateau is a description of a local validation window. It cannot establish optimal training or an upper capacity bound.

## Conventional controls and memory costs

Cells give exact recall on root 24112401 / 24112402. The last pair of counts gives roots that met **all** usability guards, constant / decay. The upper estimate of deployment tensor bytes includes persistent tensors, one retained state and declared single-query workspace. All fit under the inherited 196,608-byte ceiling. [Four guards for every row](gcap-opt-a/root-tables.md) · [full per-model memory, timing and diagnostics](gcap-opt-a/root-results.json)

| Method | Constant exact % | Decay exact % | Usable roots | Trainable parameters | Retained scalars | Deployment bytes |
|---|---:|---:|---:|---:|---:|---:|
| GATE | 92.92 / 85.40 | 92.72 / 88.53 | 0 / 0 | 1,584 | 64 | 59,008 |
| MOD | 90.67 / 89.84 | 92.29 / 89.60 | 0 / 0 | 1,584 | 64 | 59,008 |
| FLAT | 97.31 / 96.29 | 96.34 / 95.17 | 1 / 1 | 1,584 | 32 | 58,752 |
| RNN | 90.58 / 90.43 | 92.33 / 92.48 | 0 / 0 | 1,584 | 32 | 25,216 |
| RNN2 | 98.88 / 98.88 | 98.97 / 98.58 | 1 / 1 | 5,200 | 64 | 57,472 |
| FF | 99.22 / 98.44 | 99.12 / 98.54 | 2 / 2 | 5,059 | 0 | 53,336 |
| BANK | 100 / 100 | one reference per root | 2 | 0 | 0 | 13,568 |

RNN matches GATE's parameter count. RNN2 matches its retained scalar count and uses more parameters. FF uses two 41-neuron hidden layers per query and has no ongoing episode state. BANK stores the targets in 4,096 float64-tensor bytes and solves the identifiable distance-separated erasure task exactly. Its packed-pattern storage lower bound is 64 bytes. The two-root tested load demonstrated by FF is 32/82 hidden units (0.390) and 32/53,336 deployment bytes. BANK reaches 32/13,568 deployment bytes. GATE has 32 paired units or 64 retained scalars, but this one-load experiment establishes no new qualifying load or maximum. The historical eight-association result belongs to GCAP-D1.

## Recall behavior and decision value

Clean GATE recall was 100% in both schedules and both roots. Decay gave 1.61% / 1.12% first-step exact recall and 92.72% / 88.53% at settled reset-state recall. Starting from a different pattern's existing final state gave 0.098% / 0% cue-change recall even under decay. After cue withdrawal, decay retained 91.46% / 77.98% exact recall. Mean final gates under decay were .977 / .907. Forcing gates open produced 58.15% / 0.98% exact recall. Disabling content influence at inference produced 88.53% / 85.30%. These disruptive interventions reveal dependence on the operating dynamics, while the separately trained MOD/FLAT controls limit claims about learned graph recruitment. Every checked fixed-input energy trace met the inherited tolerance.

The two independent corpus/training roots supply the experimental units. The GATE paired exact-recall effects span −0.195 to +3.125 percentage points. A two-point within-root effect requires 41 of 2,048 additional correct recalls, and usable worst-pattern recall requires 58 of 64 masks on every pattern. Those counts measure fidelity on the tested banks. A population or equivalence interval of useful precision is unavailable with two roots. Conventional supervised denoising fully explains why an FF can perform well on this supplied task. In this setting its success makes continued tuning of gated reset recall a weak near-term priority unless a distinct mechanism and decision are specified. Generalization to fresh objects, continual acquisition, structure discovery, interactions through executed actions, and play remain open.

## Adversarial review before the scientific screen

Smith et al. found that increasing batch size could reproduce training and test curves obtained with learning-rate decay in their supervised experiments, including Adam. Their result makes a general minibatch-optimization explanation plausible. It leaves open whether a smaller late learning rate improves gated associative recall. The architecture, task, batch-size schedule and objectives differ. [Smith, Kindermans, Ying and Le, ICLR 2018](https://arxiv.org/abs/1711.00489)

On a deterministic loss with persistent gradient and a distant optimum, smaller updates can reduce the range of recent validation losses while delaying improvement. The same apparent stabilization can occur in a saturated gated network. A decreasing range alone would therefore produce a false positive. The protocol requires both lower selected validation loss and higher held-out whole-pattern recall, with explicit hard-pattern and bit-error guardrails. Ordinary RNN, state-matched RNN2, feedforward and lookup controls test whether a conventional model provides better recall with comparable or lower resources. The specific noise explanation remains observational even if all guards pass because decay also changes optimization distance and implicit regularization.

## Inventory, resources and reproducibility

A executed 24 scientific fits, two no-fit BANK evaluations, one 50-update engineering fixture at root 24112491 and one 1,200-update exact GATE decay repeat at root 24112401. The 12 fixed controls were generated once for both researchers, with six fits charged to each. A's 26 physical attempts therefore used 20 of its charged round-one fit slots. A and B's common roots and controls make their results dependent. All 28 archived trial IDs match the frozen inventory. [Per-trial ledger, configuration, seeds and artifact hashes](gcap-opt-a/archive/ledger.json)

The 24 scientific fits made 28,800 updates and 921,600 replay presentations. Every fit visited all 1,056 original practice records, covering 32 targets with 32 corrupted cues and one clean cue per target. Including fixture and repeat gives 30,050 updates and 961,600 presentations. The fixture drew a separate 32-target bank. There was no additional acquisition between repeated presentations. The scientific arm-level training-forward estimates are each 15.24 billion multiply-accumulates using the inherited model estimates plus the observed GATE energy checks. These estimates exclude backpropagation, scalar nonlinearities, validation, evaluation and optimizer work. Per-cell training and evaluation times, energy counts and persistent/optimizer/workspace bytes are archived. The control and decay scientific fits used 25.23 and 25.03 measured in-trial CPU seconds, respectively. Coordinator process-tree timing includes job startup and monitoring.

| Job | Physical fits | CPU seconds | Execution wall seconds | Peak bytes |
|---|---:|---:|---:|---:|
| A fixture, external supervisor | 1 | 1.748 | 2.050 | 315,260,928 |
| A screen, BANKs and repeat, external supervisor | 25 | 57.713 | 57.476 | 341,426,176 |
| Independent scoring, table and figure generation | 0 | 9.52 | 9.66 | 132,579,328 |

The external supervisor samples process-tree RSS at one-second intervals, so instantaneous peaks can differ. Concurrent job times do not establish comparative architecture latency. The track's 13 engineering checks ran without fitting and used 0.73 CPU and wall seconds. Including fixture, screen, reporting and those checks yields 69.71 CPU seconds and 69.92 summed wall seconds for the measured jobs, before apportioning shared controls or campaign-wide costs. The raw archive occupies 31,343,921 bytes across 129 files. The development fit allocation, CPU, wall, memory and artifact caps held. [Analysis receipt](gcap-opt-a/analysis-receipt.txt) · [raw file inventory](gcap-opt-a/archive-sha256.json)

Scientific source was committed at `a7c73c212c7334f0eb1bff4650c4f9cd83d44748`, shared input and implementation fingerprint `f2e977d84199ad89c67db3af8eb5b4609cce079de35b036dfc5771e5b36bea5a`. The source receipt records Python, NumPy, Torch, platform, fixed CPU/float64 settings, all single-thread environment settings and per-file hashes. Frozen protocol roots were 24112401 and 24112402. Each trial includes selected weights, latest checkpoint and optimizer state, every validation point, and all scored prediction tensors. The scientific run and exact repeat match weights, validation history, primary and alternate predictions, scores, exposure digests and checkpoint selection. All inference no-write checks passed. [Scientific source receipt and snapshot](gcap-opt-a/archive/source.json) · [fixture and scientific inventory](gcap-opt-a/archive/ledger.json)

The independent scoring script regenerated each bank in NumPy, checked its hash, recomputed whole-pattern recall, unique nearest-target identity, BER and worst-target recall for all scored prediction arrays, and checked every archived source and trial artifact digest. It verified earliest-minimum validation selection on every scientific fit. The BANK blind stream has no autonomous state and is omitted from blind scoring. To reproduce the postprocessing from the repository root, run `python reports/gcap-opt-a/analyze.py`. The numerical phases used `python -m soam.capacity.opt_a fixture` and `screen` with `--output reports/gcap-opt-a/archive` in the frozen single-thread environment. The archive occupies an existing path and the numerical runner rejects replacement. [Analysis script](gcap-opt-a/analyze.py)

**Follow-up recommendation:** close the late-decay track at this tested cell. The decline in validation variability is reproducible within the roots and occurs alongside a useful whole-pattern gain in only one. Another schedule search on these banks could select a favorable root or transient trajectory without answering the owner's memory question. Future work needs a prospectively specified question and fresh data. This result merits inclusion in the joint blog/report because it separates smoother optimization from usable associative recall on a concrete hard-pattern test.

## Publication candidate

The strongest publishable observation is the mismatch between training-curve stabilization and usable recall. The two fresh developmental roots support the narrow claim that decay reduced GATE's late BCE range by about 95% in both while whole-pattern improvement met the practical margin on one. FF and explicit lookup passed the joint targets on both. The result remains conditional on the supplied well-separated patterns, two roots, one allocation and recall after reset. GATE's failure to plateau leaves optimization adequacy open, and alternative optimization schedules and conventional denoising remain plausible. Before drafting a public numerical claim, independently verify raw paired recall and hard-pattern counts against their stored predictions, reconcile the shared-control resource credits with the campaign ledger, and check wording against the two-root precision limit. No public release has been requested. [Root table](gcap-opt-a/root-tables.md) · [raw prediction hash inventory](gcap-opt-a/archive-sha256.json)
