# Execution preflight checkpoint

SOAM-122, November 25, 2026. Scope and budget approved; numerical release pending.
This record supports the owning protocol and ledger, not an additional approval layer.

- Independent designs and reciprocal method review: A7350aa7/Bd89f58e, integrated.
- Protocol v1/initial54-trial inventory:02626b3; owner budget approval:e4227c9.
- Allocation AI-72-2026-11-25:72 attempts,1800 CPU seconds,3600 summed job-wall seconds,
  2GiB aggregate experimental memory,512MiB new artifacts;8 attempts and10% other
  resources reserved. Initial physical A32/B22; charged A28/B26.
- Numerical consumption so far:0 fits,0 numerical jobs,0 exposed scientific banks.
- Historical source is unchanged. Full regression suite is not rerun (108 expected
  fits); additive tests must have their own finite reviewed inventory. Historical
  passing checks are reused only for unchanged code, not claimed as current reruns.
- Hardware refresh at14:02 CST:14 cores/36GiB; load1.83/2.34/2.47; memory_pressure
  reported90% free capacity; no thermal/performance warning;566GiB disk available.
  No simulation or loaded local inference process observed. Idle Qwen connector
  servers remain but no local model is called. Qwen and GPU execution stay disabled.
- Existing supervisor scripts/gcap_opt_job.py includes process-tree RSS/CPU snapshots,
  elapsed wall timeout, terminal status and actual process+descendant CPU. On this
  machine ps is sandbox restricted; authorized execution needs sandbox escalation.
  Supervisor polls each second and may miss peaks; RSS can double-count shared pages.
  One job per researcher,1GiB process-tree cap each, one numerical thread each. This
  does not provide exclusive cores, equal throughput or uncontended latency.
- No numerical command has been launched. Pending: final additive source, finite
  constructed-test calls, reciprocal engineering review, integrated source hashes and
  explicit module-path custody, then command-specific reservations. Fixtures precede
  measured2x projections; native reference gate precedes common scientific exposure.
- Resource monitoring: coordinator retains every job receipt, charges CPU/wall including
  failed/stopped runs and audit work, samples combined memory/pressure/disk, and stops
  dependent work if limits or validity are threatened. No automatic retries.
- Artifact accounting at phase boundaries includes retained archives/copies in main and
  both worktrees, new source/tests/docs/tickets and attributable Git objects. Byte sizes
  and filesystem allocation are reported separately where relevant. Copies are not
  dismissed as free. No existing artifact is deleted to hide cost or exposure.

## Source milestone

A ed749c6 and B dd151ca are locked and integrated sequentially. Shared source
fingerprint is bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e. Exact roster is source-freeze-v1.json.
Reciprocal review and coordinator static review found no remaining release blocker.
Ruff, ticket validator (125 tickets) and diff checks pass. The two initial check
releases each reserve0 fits,30 CPU seconds,60 wall seconds,1GiB memory and8MiB
artifacts; concurrent aggregate remains2GiB. These are reservations, not measured
consumption. A has8 constructed tests; B5 tests/5 model forwards/98 examples.
No scientific root has been generated. Existing source remains unchanged.

## Constructed checks

Both registered jobs completed successfully: A8/B5 tests;0 fits;2.554528 CPU
seconds and4.114304 summed wall seconds. Sampled peak RSS sum588,087,296 bytes
(about0.55GiB), conservative sum of individual sampled peaks rather than an exact
simultaneous peak. B stable/cue batch32 constructed forward timing ratio1.2446
is used only for conservative cost forecasting, with a predeclared minimum1.5.
This is not a performance claim. Engineering exposure is recorded in the ledger.
One fixture per track now reserved: A15CPU/30wall seconds, B60CPU/120wall; each
1GiB process-tree cap, one thread. Tests/fixture consumption uses initial research
allocation and does not draw on the adjudication reserve.

## Counted fixtures

Both fixtures completed: A1 acquisition/16 writes/16 reads/one dense oracle; B1fit/50 updates/1600 practice presentations/1024 validation examples/2080 scored calls. A no-write and dense-vote identity pass; B exact route/activity/gain/no-write checks pass with complete counters. Total campaign2 fits,6.199992CPU seconds and9.251219 summed wall seconds.

A measured2x remaining projection95.172 CPU seconds/95.379 wall seconds and40,684,544 archive bytes. Counting three physical archive equivalents gives122,053,632 bytes, below its conservative75% remaining artifact guard. B2x projection230.994 CPU/234.176wall and113,719,840 singlearchive bytes. Its multi-copy/Git forecast remains unresolved; no common scientific release. The six native A calibration cells are reserved30CPU/60wall seconds,1GiB memory,8MiB artifacts,6fits.

## Native gate and physical artifact custody

All six native cells complete,6 fits. Root111 exact at radii43/49/55 is10/85/0;
root112 is9/90/0. Every independent vote identity is exact. Frozen qualitative
and practical gates pass. Cumulative8 fits,7.516490CPU/11.304645 summed wall seconds.

Before any common-bank outcome, coordinator resolves physical retention using the
existing README178 convention: tracked compact results in reports/, bulky arrays
in ignored runs/. One raw copy, no bulky Git blobs or duplicate raw main checkout.
After lock, same-volume rename plus complete SHA256 verification preserves raw data;
source/reports/compact receipts/full byte/hash manifest remain in Git. Original paths
may get untracked aliases. This keeps all evidence available locally but Git clone
alone lacks raw arrays, an explicit reproducibility/archival limitation.

A2x archive40,684,544B plus12MiB small tracked copies/Git and8MiB scratch is61,656,064B.
B2x archive113,719,840B plus the same overhead is134,691,360B. Both fit their original
conservative75% remaining artifact guards. No science, criteria, footprint denominator
or budget changed; redundant physical copies are avoided prospectively.

Common reservations: A25 acquisitions,150CPU/300wall seconds/32MiB new raw artifacts;
B21 fits,300CPU/600wall/80MiB. Each1GiB process tree, concurrent aggregate2GiB, one
Torch/BLAS thread. All prerequisites pass; common seeds remain unexposed until launch.
