# GCAP-D1: recall works, but this screen shows no gated-capacity advantage

November 24, 2026 · SOAM-109–111 · **completed development screen**.

The gated candidate reliably recalls eight stored associations from cues with 25% of bits erased at both tested sizes. It does not pass the joint recall criteria at 32 associations. At the larger size, a state-matched ordinary RNN and a feedforward control pass 32 associations in both roots. An explicit lookup bank passes every tested cell. **No capacity advantage is observed for the tested gated candidate.**

This is not a measured optimal-capacity limit or a confirmed negative result about modulation generally: 28 of 48 neural fits exhausted the training cap without the declared plateau. Several curves improve and others fluctuate. The exact scientific repeat passes. All 48 screen fits, eight BANK evaluations, six engineering fixtures and the repeat are complete; no exclusion or retry occurred.

## What was measured

[Protocol](../docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md) · [manifest](../docs/protocols/gated_capacity_dev_v1.json) · [all root tables](gcap-dev/raw_tables.md) · [machine-readable results](gcap-dev/results.json).

The task stores distinct 16-bit bipolar patterns, with supplied pairwise Hamming distance at least six. Each query erases four bits, so the complete bank remains identifiable from the visible coordinates. Training, validation and screen corruption masks are disjoint. Recall starts from a reset transient state and holds the partial cue fixed for twelve settling steps. This is offline learned, cue-supported autoassociative recall; it is not online acquisition, action prediction, or a general sensorimotor memory test.

The development targets were >=95% exact-bit and identity recall, <=1% mean bit error, and >=90% exact recall for the worst association. They were fixed before fitting as provisional development targets. Passing average accuracy alone is insufficient. The two independent corpus/training roots are the experimental units; no cue-level confidence claim is made.

## Larger-size results at 32 stored associations

Here base N=32: GATE has 32 paired units / 64 retained scalars. RNN has 32 ordinary states; RNN2 has 64. FF has two 41-unit hidden layers and no retained episode state. Values below are the two root results, not confidence limits.

| Model | Exact recall, roots 1 / 2 | Worst-association recall, roots 1 / 2 | Both roots qualify? | Deployment tensor allowance used |
| --- | ---: | ---: | --- | ---: |
| GATE | 92.72% / 93.51% | 73.44% / 81.25% | False | 59,008 bytes |
| MOD | 90.72% / 92.63% | 75.00% / 73.44% | False | 59,008 bytes |
| FLAT | 97.27% / 96.00% | 87.50% / 85.94% | False | 58,752 bytes |
| RNN | 88.87% / 93.02% | 71.88% / 81.25% | False | 25,216 bytes |
| RNN2 | 98.44% / 98.73% | 90.62% / 90.62% | True | 57,472 bytes |
| FF | 98.88% / 99.17% | 95.31% / 95.31% | True | 53,336 bytes |
| BANK | 100.00% / 100.00% | 100.00% / 100.00% | True | 13,568 bytes |

FLAT clears the overall 95% target but fails the worst-association guard in both roots. GATE misses the overall target and the worst-association guard; the first root also exceeds 1% bit error. RNN2 and FF pass all frozen guards despite not reaching a plateau. Their passing load is therefore a demonstrated tested load, not an estimated maximum.

The deployment figures include stored tensors, one retained state and a conservative single-query workspace estimate. They are implementation-dependent upper accounting, not measurements of exact peak live tensor usage. All methods are below the common 196,608-byte ceiling. RNN2 has 5,200 trainable parameters versus GATE’s 1,584; RNN is the equal-parameter control. It is not possible to call these simultaneously exact parameter, state, byte and compute matches. BANK uses 4,096 bytes for its float64 patterns; the 64-byte packed-pattern figure is a storage lower bound, not the implemented reference.

## Capacity ratios and censoring

For GATE the largest tested qualifying load is eight at both N=16 and N=32: C/N is .50 and .25, and C/(2N retained scalars) is .25 and .125. This does **not** establish that larger networks have lower capacity density: loads between eight and 32 were not tested, and training was not established as adequate. No interpolation or maximum-capacity claim is justified.

At base N=32, RNN2 qualifies at 32 associations: 32/64 ordinary recurrent units = .50. FF qualifies at 32 with 82 hidden units: 32/82 = .3902; it has no persistent episode state. Both are right-censored at the tested ceiling. BANK has no neural-size denominator. For these qualifying loads, GATE, RNN2, FF and BANK have respectively 8/59,008, 32/57,472, 32/53,336 and 32/13,568 associations per counted deployment byte.

**Normalization clarification:** the frozen runner’s raw C/N column uses the common *base N* setting. It is not an actual-unit normalization for RNN2 or FF. The [independent audit](gcap-dev/audit.json) adds actual indexed/hidden-unit and retained-scalar counts without changing any raw score or criterion. Use the explicit denominators above for architectural comparisons.

![Recall means and two-root ranges](gcap-dev/recall.png)

Lines connect tested points only; intermediate loads are unmeasured. The dashed line is only the average-recall target, not the complete joint criterion.

## Mechanism and usability diagnostics

GATE’s mean gate values across the eight screen fits range from .9225 to .99985. This objective generally produces mostly-open activity rather than the candidate mostly-dark regime. That does not mean every gate is irrelevant: at N=32/M=32, forcing all gates open changes exact recall from 93.51% to 49.90% in root 2, while root 1 changes from 92.72% to 93.36%. Removing content-to-modulation drive yields 92.72% and 90.14%. These are disruptive inference diagnostics with changed dynamics, not isolated evidence of a learned graph; MOD is the separately fitted content-independent control.

Fresh-reset recall and updating an ongoing state differ sharply. At N=32/M=32, GATE cue-change recall is .049% and .146%: the old active memory usually persists when another partial cue arrives. RNN2 cue-change recall also fails (see machine-readable results); FF and BANK respond correctly. GATE blind continuation retains 89.31% and 82.03% exact recall in the same cells. This exposes a retention/update tradeoff that the reset-only training objective does not resolve. Cue-change was a prespecified diagnostic, so its failure is not retrospectively added to the capacity gate.

Fixed-input energy did not increase in the measured traces, and all no-write checks passed. Neither fact establishes correct memory selection, practical basin width beyond the tested cues, or learned graph recruitment. Ordinary recurrence can explain much of the observed behavior.

## What decision this clarifies

The candidate is trainable and performs useful reset-state recall, but current evidence does not favor its capacity over the simpler controls. The main unresolved issue before claiming capacity is optimization adequacy: 28/48 fits do not plateau, and some late validation losses fluctuate substantially. Simply expanding the load/size sweep would confound architecture with training.

**Essential next recommendation, not activated:** one fresh bounded optimization calibration at the difficult N=32/M=32 cell, comparing a fixed decaying-learning-rate schedule against the current schedule with the same candidate and mandatory controls. Select settings on development only, then use fresh roots for later capacity confirmation. Do not silently continue these completed fits or treat their screen cues as unseen. Cue-change training and structured/reusable association distributions are future capabilities requiring their own selection. No confirmation study, general scaling campaign or integration gate is activated.

This is worth a joint blog/report discussion because the first actual capacity screen separates reliable recall from capacity advantage, exposes mostly-open gates and the retention/update tradeoff, and shows why both total memory and training adequacy matter. These are bounded development findings, not a proof against gated memory. No publication is authorized.

## Validation, exposure, resources and provenance

Scientific source commit: `a207ffac07f944914dfdb67f35fe644231273b24`; fingerprint `24dacaed28355cfad83b6d0e4d0efa5b729aa8127238fdee944d11681e6b608a`. [Source receipt](gcap-dev/source.json), [ledger](gcap-dev/ledger.json), [independent audit method](gcap-dev/audit.py), [audit results](gcap-dev/audit.json).

The audit independently recomputed 1,320 scalar metric fields and 264 prediction arrays in NumPy, verified all 63 trial records/artifact hashes, source snapshots, selected weights and persistent tensor counts. The prescribed GATE repeat matches selected weights, validation history, metrics and all prediction arrays exactly. No empirical software failure, exclusion or retry occurred.

Total optimizer updates including fixtures and repeat: 52,172; training presentations: 1,669,504. There are two scientific banks of 32 associations, plus a separate fixture bank. Each fit’s distinct target/cue records and replay presentations are recorded; repeated presentations are not new acquisitions. No confirmation data was used.

Fixture, screen and report used 79.820847 CPU seconds and 89.201567 execution-wall seconds. The independent audit added 0.944487 CPU / 0.436962 wall seconds. Peak measured RSS was 323,665,920 bytes. The final run inventory contains 255 files totaling 44,098,977 bytes; compact report artifacts add 774,267 bytes. All remain well within the 1,800 CPU / 3,600 wall seconds, 2 GiB RSS and 256 MiB artifact ceilings; unspent allocation is not permission for more trials.

Checks: 358 tests passed (one existing TorchScript deprecation warning); 10 new scientific-invariant tests; Ruff, ticket and local-link checks. Final verification matched all 255 archived file hashes and 11 frozen source hashes, and checked 637 local links in changed documents. The earlier cache permission failure was resolved with a writable temporary uv cache. The local worker’s aborted draft produced no code; primary-agent verification corrected an extraction error about untracked-source coverage. All scientific implementation and interpretation were reviewed directly.

Commands: `UV_CACHE_DIR=/private/tmp/soam-uv-cache uv run --offline python -m soam.capacity.runner fixture --output runs/gcap-dev-v1`; the same entrypoint with `screen`, then `report` (with a writable MPLCONFIGDIR); `uv run python reports/gcap-dev/audit.py`. The complete local archive remains in `runs/gcap-dev-v1`; committed compact artifacts and its [hash inventory](gcap-dev/archive_sha256.json) preserve traceability.
