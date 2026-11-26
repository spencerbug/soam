# WR1: corrective writing repairs both twins with unchanged codes and dynamics

**Yes for the tested local storage and free-singleton criteria.** Replacing the
centered co-occurrence writer with a symmetric corrective writer made all 64
memories clean-fixed and gave both members of every one of the 32 pairs strict
restoring support at every group. Every one-group erasure also recovered when
all sixteen groups could move. Codes, population size, symmetric zero-block
structure and inference updates were unchanged. The old writer's local failure
was therefore avoidable without changing representation on these four banks.

The [protocol](../docs/WRITER_REPAIR.md), manifest and generating source froze at
`eb6f074` before allocation or numerical execution. The owner approved the fresh
eight-attempt ceiling; source/allocation custody locked at `a10fef9`. All raw
results and independent verification locked at `4b65a5c` before this synthesis.
[Complete pair map](writer-repair/pair-map.md) · [Machine-readable summary](writer-repair/summary.json)

## Storage and freely evolving single erasures

| PB1 bank | Baseline robust pairs /8 | Corrective robust pairs /8 | Baseline free singleton /512 | Corrective free singleton /512 | Corrective minimum margin |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01 | 0 | 8 | 126 | 512 | 0.519883 |
| 02 | 3 | 8 | 209 | 512 | 0.559186 |
| 03 | 0 | 8 | 51 | 512 | 0.536826 |
| 04 | 1 | 8 | 156 | 512 | 0.545545 |

A robust pair requires both clean states unchanged and 16/16 strict singleton
restorations per member with the other fifteen groups clamped. The primary result
is **4/32 to 32/32 robust pairs**, with no lost baseline pair. Across all groups,
strict singleton repair increased from 953/1,024 to 1,024/1,024. All 64 corrective
clean memories were fixed, compared with the baseline's 18/64.

The separate free-singleton test released every group, rather than clamping the
fifteen initially correct ones. Exact two-sweep recovery increased from **542/2,048
to 2,048/2,048 trajectories**. Both visit orders and every erased group were tested.
These are correlated deterministic cases within four banks, not 2,048 independent
replicates. Both preregistered finite-bank criteria passed. This does not estimate
basin volumes or performance on arbitrary corruptions.

## Larger erasures and genuine ambiguity

The same distinguishing masks and preselected shared masks from CB1 were used.
Visible coordinates remained clamped in these tests. Counts pool four banks,
with ascending/descending visit orders shown separately.

| Distinguishing groups erased | Baseline ascending | Baseline descending | Corrective ascending | Corrective descending |
| --- | ---: | ---: | ---: | ---: |
| 1 | 186/256 | 186/256 | 256/256 | 256/256 |
| 2 | 191/384 | 189/384 | 384/384 | 384/384 |
| 3 | 81/256 | 75/256 | 254/256 | 253/256 |

All selected shared-group erasures of sizes one through four recovered in both
arms/orders. These cover the same four hash-selected shared groups per pair,
not all combinations of twelve shared groups. The separate all-group singleton
evaluation includes CB1's one shared-coordinate defect and shows it repaired.

Five corrective three-distinction trajectories still missed the exact key:

| Bank | Member | Erased groups (zero-based) | Order | Last sweep unchanged |
| --- | ---: | --- | --- | --- |
| 01 | 6 | 3, 5, 12 | descending | yes |
| 03 | 9 | 2, 14, 15 | descending | yes |
| 04 | 0 | 8, 12, 13 | descending | yes |
| 04 | 4 | 8, 12, 15 | ascending | no |
| 04 | 14 | 0, 2, 7 | ascending | yes |

Four had an unchanged final sweep under their specified clamps; one was still
changing at the horizon. No extra sweeps or post-hoc tuning were performed.
Saved starts, sweep states and endpoints are in each bank's `corrective.json.gz`.

Erasing all four distinguishing groups makes both twins compatible. The new
writer completed all 64 member-labelled cases per order to a compatible twin,
split 32 designated-target and 32 other-twin outcomes. The baseline completed
22/64 to a compatible twin, with 42 neither. **These choices do not count as
unique recovery.** Identical observations produced identical trajectories. Better
storage did not supply missing information or create an abstention mechanism.

## A repaired failure traced to its fields

The predeclared witness is CB1's bank01, pair 0/7, member7, group6, true symbol3.
All other groups are correct. Fields below include inactive zero and symbols1–4:

| Writer | Inactive | Symbol1 | Symbol2 | True symbol3 | Symbol4 | True margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Co-occurrence | 0 | −0.421875 | 0.125000 | 0.140625 | 0.156250 | −0.015625 |
| Corrective | 0 | −0.132358551 | 0.413454056 | 0.933340073 | 0.413454056 | +0.519886017 |

The original erased state follows `0 → 4 → 4`; the corrective state follows
`0 → 3 → 3` under the same update. This is changed restoring support, not a
different encoder or tie policy. [Independent scalar verification and full witness](writer-repair/verification.json)
· [Verifier source](writer-repair/verify.py)

## What changed, and what the result establishes

The corrective writer starts from zero and repeatedly corrects violated local
field inequalities using projections in the space of 1,920 symmetric cross-group
weights. It fits only complete acquired keys, with no twin IDs, evaluation masks,
feature labels or test trajectories. No inference-time persistent writes occur.
The training objective deliberately targets clean stability/singleton support;
its success establishes storage feasibility, not held-out memory generalization.
Free and multi-group trajectories were not fitted.

All four scientific fits reached the predetermined margin target in 78, 70, 66
and 90 epochs respectively, below the 1,024 cap. They used 4,778, 3,615, 4,455 and
5,343 correction updates. Each epoch replays the same sixteen complete keys.
There are more acquisition computations and replay presentations than the original
one-pass writer, but no additional distinct grounded observations. This is an
offline corrective learner, not demonstrated local biological plasticity or
continuous sensorimotor acquisition.

Weights were scaled to the archived matrix's Frobenius norm, then rounded once
to the fixed `2^-20` grid. Positive scaling preserves categorical decisions;
quantization was evaluated rather than assumed harmless. Final norms differ from
their matched baselines by less than 0.000001, and all final minimum margins are
positive. Both runtime stores remain 64×64 float64 = 32 KiB, with identical state
and update budgets. Training additionally uses the 8 KiB clean replay array,
15 MiB constraint matrix and temporary arrays; these are not hidden inference
stores. Evaluator exemplars/metadata, full traces, repeats and Git copies are also
counted in resource accounting.

The conclusion is restricted to four previously exposed PB1 banks. Exact-compatible
lookup remains a competent simpler reference on their noiseless identifiable
cues. This result does not establish superior capacity, ordinary candidate access,
feature reconstruction, online retention, learned organization or embodied control.
It does establish that a representation redesign is unnecessary to fix the measured
local defect here. Ordinary cue access and ambiguous-observation handling remain
separate questions. **No successor experiment is activated.**

## Validation, provenance and resources

Eight named tensor/rule/custody tests passed. Baseline local results matched CB1
for fixture, all four banks and the repeat. Bank01's fitted arrays, complete epoch
history and evaluation results reproduced exactly. A separate scalar categorical
implementation checked 2,048 group fields across both writers/all four banks and
replayed the witness. This independent calculation verifies the same evidence;
it is not independent empirical replication or a fresh judge's opinion.

Run sequence: `python3 reports/writer-repair/launch.py launch JOB`, where JOB is
`WR1-T`, `WR1-F`, `WR1-D1`–`WR1-D4`, `WR1-V`, `WR1-Q`, `WR1-RED` in that order.
The launcher preserves immutable releases and refuses consumed IDs; reproduce
from a new explicitly allocated copy instead of overwriting these artifacts.
The underlying exact commands and settings are in the job receipts. No existing
project implementation was edited; the historical full fitting suite was outside
this allocation. Static Ruff/format/whitespace checks passed, as did the repository
ticket validator (137 tickets and two GitHub templates).

**Six fits, nine supervised jobs, zero failures/recoveries: 11.243267 CPU seconds
and 15.389093 summed job-wall seconds.** Peak sampled process-tree RSS was
359,923,712 bytes; one-second sampling can miss transient peaks. All jobs were
serial, CPU float64/one thread; Qwen and GPU remained disabled. The ceilings were
eight fit attempts, 600 CPU seconds, 1,200 summed wall seconds, 2 GiB aggregate RSS
and 128 MiB new artifacts. Unused allocation closes with this study.
The conservative artifact account is 5.10 MiB including new Git objects and a
1 MiB closing-record reserve. All 40 frozen parent files and 27 frozen source/input
references remained unchanged at closure.
[Ledger](writer-repair/ledger.json) · [Frozen source/input hashes](writer-repair/freeze.json)
· [Preflight review](writer-repair/preflight.md) · [Example source/software/job provenance](writer-repair/raw/WR1-D1/attempt.json)

The decision value is a direct separation of writer inadequacy from representational
inability on the selected task. The controls caught two overclaim opportunities:
trained local support is not general basin coverage, and perfect compatible-twin
completion on ambiguous observations is not identified recall. The owner's
correction narrowed exploration to this one discriminating comparison; no further
scope correction was needed during execution.

## Publication candidate

This is a substantive measured follow-up to CB1: unchanged codes and update rules
can go from overwriting distinctions to preserving every tested memory when the
writer explicitly corrects interference. The remaining larger-erasure failures and
unsupported ambiguous completions must accompany that result. The owner is informed;
no blog post, external message, publication or remote push is performed here.
