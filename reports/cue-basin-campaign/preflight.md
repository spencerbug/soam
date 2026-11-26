# CB1 prospective resources and execution inventory

**The owner approved these ceilings on November 26.** The initial freeze preceded
all CB1 probes; the execution ledger records subsequent tests and attempts. Design/source review uses no empirical outcomes beyond the already
published PB1 report. Historical allocations transfer zero resources.

Proposed cumulative ceiling: **0 fits, 0 acquired-store builds, 300 CPU seconds,
600 summed execution-wall seconds, 2 GiB aggregate experimental RSS, 128 MiB new
artifacts**. One diagnostic round, two researcher tracks, one fresh judge. CPU
float64; one compute thread per researcher process tree, no data-loader workers,
at most one numerical job per researcher. Qwen/GPU off. No full fitting suite.

Reserve 30 CPU seconds, 60 summed wall seconds and 13 MiB artifacts for integrated
verification and independent adjudication. Each researcher has 135 CPU seconds,
270 summed wall seconds, at most 1 GiB per process tree and 57.5 MiB artifact
opportunity, including its share of custody/protocol work. These are ceilings,
not performance forecasts. Approximate hardware check at preparation: 14 physical
and logical cores, 36 GiB RAM, 89% free reported by memory_pressure, approximately
564 GiB available disk, load averages 1.51/1.74/1.89, no recorded thermal warning.
Recheck load before launch. Sparse worktrees initially occupy about 9.5 MiB each;
include copies and new Git objects in final storage accounting.

| Per-researcher job family | CPU cap (s) | Summed wall cap (s) |
| --- | ---: | ---: |
| Archived fixture and targeted zero-fit tests | 15 | 30 |
| Four archived bank probes | 70 | 140 |
| Read-only report reductions | 10 | 20 |
| Declared researcher verification | 20 | 40 |
| At most one bank-equivalent engineering recovery | 20 | 40 |
| Total per researcher | 135 | 270 |

Use the existing `scripts/gcap_opt_job.py` supervisor with zero fit reservation,
source/input hashes and unique receipts. Launches are centrally reserved. Split
family caps across subprocesses; unused caps do not license extra probes. A failed
process counts, even if it produced no result. Stop on invalid custody/counts,
resource limit or unsafe pressure. Sampled process-tree RSS can miss short peaks
and shared pages can be counted twice; report this limitation. CPU/thread caps are
not core isolation. Experimental execution costs exclude Astra deliberation and
ordinary text/source inspection; elapsed campaign time is recorded separately.

## Exact finite numerical inventory

A first pass per root: 256 static group-field evaluations; 32 clean two-sweep
trajectories (1,024 visits); 256 singleton two-sweep trajectories (512 visits),
total **1,792 group-field evaluations**. One fixture plus four exposed banks uses
8,960. Permit one identical five-root verification (8,960), at most one failed or
corrective root-equivalent (1,792), and at most 1,024 synthetic predicate/field test
evaluations. A ceiling: **20,736** group-field-equivalent checks. Identical singleton
itineraries are recorded once, with no fabricated second physical execution.

B first pass per root: 480 erasure inputs in two orders, **960 trajectories and
3,840 visits**; 128 resolving rows × (two ordinary + four privileged two-lane
calls), **1,536 trajectories, 12,288 visits, 3,072 pivot fields and 3,072 support
fields**. Per root total: **2,496 trajectories and 16,128 update visits**. Five
first-pass roots: **12,480 trajectories, 80,640 visits**, plus 15,360 pivot and
15,360 support fields. Allow at most one further root-equivalent for fixture/helper
verification and one for failed/corrective execution. B ceiling: **17,472
trajectories, 112,896 update visits, 21,504 pivot and 21,504 support fields**.
Any helper replay or numerical test debits these reserves; it is not free. Permit
at most 1,024 additional synthetic predicate/field checks, if needed. No unbounded
read-evaluate loop or follow-up branch.

Judge/integrated reserve: hashes and deterministic reductions of locked outputs,
at most 16 chosen A local probes and 16 chosen B erasure/access cases, with a
combined ceiling of **24,576 group-field evaluations**. This permits independent
implementation of a consequential check per track and the representative failure
trace. All attempts count. At most two clarification rounds within the same cap.
No full extra bank, store build or fit. The judge remains outside design and only
receives the jointly locked evidence. No need to consume the reserve if smaller
checks suffice.

Shared-group masks are chosen by the protocol's hash rule before scoring.
Generating code must be committed before probes. Freeze source and archive
fingerprints, exact software settings, custody and write boundaries in each
reservation. Persist immutable numeric arrays and concise tabular reductions;
do not duplicate the entire PB1 archive in each new report.

## Inventory correction after the archived fixture, before bank probes

CB1-B-F stopped at its final census check. The original sum of erasure visits was
incorrect: the sizes of the fifteen nonempty subsets of four groups sum to 32,
so 16 members × 2 erasure types × 2 orders × 2 sweeps × 32 = **4,096**,
not 3,840. B's actual per-root update inventory is **16,384**, not 16,128.
This is an accounting correction, with no change to dynamics, criteria, masks,
privilege or exposed banks. The failed fixture is preserved and charged in full.

Keep the originally approved ceilings, including 112,896 B update visits and
17,472 trajectories. One failed fixture, one corrected fixture, four bank probes
and both fixture helper passes total **106,496 update visits and 16,000
trajectories**, including **18,432 pivot and 18,432 support fields**. Therefore
at most 6,400 update visits remain for partial B verification, also bounded by
the remaining trajectory, field and CPU allowances. A further full B root is
not released. The correction consumes the one designated recovery opportunity.
The initial incorrect inventory remains above as historical preflight evidence.
