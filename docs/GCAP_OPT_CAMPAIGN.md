# GCAP-OPT: paired optimization development campaign

Owner selection, November 24, 2026. Owning record: [SOAM-112](../tickets/SOAM-112-paired-optimization-campaign.md).

## Question and authorization

Can a controlled optimization correction resolve GATE's unreliable N=32/M=32
recall before a capacity interpretation is warranted? This is a prerequisite to
useful persistent memory, not a replacement for the [north star](NORTH_STAR.md).
The owner authorizes two distinct development tracks, then at most one follow-up
per track, under the cumulative ceilings below. No confirmation, architecture or
memory-contract change, online organization, play or integration is authorized.
GCAP-D1, AO-1, E0-HYS, and all historical gates remain unchanged.

Both tracks fit persistent parameters offline on supplied distance-separated
bipolar patterns and synthetic erased observations. No executed actions occur.
The representation, erasure distribution, readout, training objective, reset and
selection rules are supplied. Recall may improve; learned organization, reuse,
differentiation, online acquisition and action selection remain untested. Ordinary
recurrent, feedforward and explicit storage systems are serious alternatives.

## Selection before implementation or fitting

A independently proposed late learning-rate decay: .01 through update 600, then
geometric decay to .001 by 1200, against constant .01. B independently proposed
insufficient training-mask coverage: uniform replacement sampling over 600 legal
training masks versus the existing 32-mask subset, with constant .01 learning rate.
B's recorded independent version removes an initially discussed cycling policy,
avoiding a coverage/order confound. No results motivated these choices.

A's independent proposal commit is `392ba19`; B's is `b2f6148`, with reciprocal
critique recorded in `8ac492b`. Both use fresh common roots 24112401/24112402;
24112491/24112492 are separate A/B fixtures. Roots 24112403/24112404 are reserved,
unexposed, for prospectively selected follow-ups. Shared roots are paired units,
not independent replications by researchers.

Consequential transfers: B requested A test absolute validation and recall benefit
rather than mechanical smoothing, and exact equality through update 600. A
requested B separate pattern/clean-slot/mask fingerprints and disclose additional
distinct synthetic cue exposure. Both agreed to reuse exact common controls only
after common source/configuration/evaluation identity is verified.

## Common frozen comparison contract

The inherited task, model equations, fixed projections, initializations, all six
neural controls (GATE, MOD, FLAT, RNN, RNN2, FF), BANK, full-target scoring, no-write
inference, diagnostics and memory denominators remain [GCAP-D1](GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md).
Both new arms train exactly 1200 updates, batch32, validate every50, and select
minimum validation BCE with earliest ties. Historical early stopping is diagnostic
only in this fresh experiment; no completed training is resumed. CPU/float64,
one Torch thread, deterministic operations and one BLAS/OpenMP thread are retained.

The common primary development signal is >=.02 paired GATE exact-recall improvement
on each of two roots plus lower selected validation BCE. Common nondegradation
guards are worst-association recall decrease <=1/64 and BER increase <=.001 on
each root. Separately, usable recall requires every inherited guard on both roots:
exact/identity >=.95, BER <=.01, worst association >=.90. Mechanism-specific
diagnostics are specified in each frozen track protocol; passing a recall signal
without its mechanism evidence does not identify the explanation.

These are development routing criteria, not population confidence or capacity
claims. Report each root and ranges; correlated cues are not independent units.
Two concordant signs have one-sided sign probability1/4; a two-root t interval
has width17.97 times root SD. No confirmation precision promise is made. A two-point
recall margin requires at least41/2048 additional exact cues, and .90 worst recall
requires58/64 correct cues for every association. Smoother losses or a plateau
alone cannot establish optimization adequacy. Report all controls even if they win.

No tuning, extra seed, model change, adaptive stopping, or invisible replacement is
permitted in round1. Nonfinite values, line-search/no-write/source failures or a
resource limit stop dependent interpretation. Preserve failed/partial artifacts
and charge their costs. Recovery requires a reviewed new source identity and a
prospective counted reservation; no automatic retries.

## Resources and execution

Campaign ceilings:200 total fits (owner raised the original120 on November24 after the baseline accounting incident; no other ceiling changed), (including fixtures, failures, restarts, repeats
and fitting tests),7200 CPU seconds,14400 summed job-wall seconds,2GiB aggregate
experimental process-tree memory,1GiB new artifacts. Reserve20 fits,720CPU seconds,
1440wall seconds and102.4MiB for verification/adjudication. Remaining opportunity
is split equally,90 fits/3240CPU seconds/6480wall seconds/460.8MiB per researcher,
including half of shared overhead. These are ceilings, not targets.

The baseline full regression suite is reserved at <=60 conservative fitting calls,
600CPU seconds/1200wall seconds/2GiB while alone/10MiB artifacts. Its actual consumption was108 attempts; the instrumentation-induced failed test was rerun once and passed, totaling109. This was reconciled before scientific execution. The owner prospectively raised only the total fit ceiling to200. Proposed first
round uses12 shared constant/fixed controls plus12 interventions per researcher,
one fixture and one exact repeat each:40 unique fits,20 charged to each track.
Any fitting test must be declared and counted. Non-fitting diagnostics, scoring,
audits and resource monitoring also consume compute/time/artifact allocation.

Hardware inspection found14 CPU cores,36GiB physical memory, low load and ample
disk. Concurrent runs each have <=1GiB process-tree allowance, one active workload,
no data-loader workers and one Torch/BLAS thread (hard ceiling six per researcher).
Limits are not core isolation or equal throughput. Measure aggregate descendants,
RSS/pressure, disk growth and available load/thermal signals; pause on pressure.
Shared physical memory is one pool. No concurrent timing is uncontended latency.
No GPU jobs are selected. Any future GPU requirement needs an exclusive lease and
a fresh justified contract within scope; no local GPU inference may overlap it.

Qwen's bounded context extraction failed at its output limit after156.33 seconds;
the coordinator checked relevant source passages directly. The owner subsequently
disabled Qwen for this campaign. Its resident model was reported as25GB/100%GPU;
`ollama stop qwen3.6-local:latest` succeeded and `ollama ps` became empty. No
scientific fitting was concurrent with it. No further Qwen invocation is allowed
unless the owner changes this instruction. Supporting inference time is disclosed
separately; it is not numerical experiment time. Full process-memory telemetry for
that already-completed extraction was not captured.

## Roles, locking and adjudication

Exactly two Astra researchers own hypotheses, isolated code, provenance and commits.
The coordinator owns allocation, shared records and sequential integration; it is
not a third researcher. The fresh-context Astra judge is available, outside design
discussions, and receives both locked reports/manifests together. Commit source
before trials and preserve source snapshots/fingerprints. Common infrastructure
must match before simultaneous execution; reuse controls only for identical
source/configuration/data/evaluation contracts, with costs allocated once.

Each report includes frozen hypothesis/predictions; exact method/deviations;
complete inventory including failures; all baselines/outcomes/guards; uncertainty
and units; curves/optimization adequacy; memory/exposure/timing/compute; repeat and
source checks; strongest alternative; limitations and follow-up. The judge assesses
each separately before comparing execution validity, claim evidence, comparison
competence/fairness, north-star decision value, efficiency and reproducibility.
No forced scalar winner. Outcomes may be scoped support, informative negative,
inconclusive, invalid or no justified preference. The judge independently selects
at least one consequential raw-evidence check per track. At most two substantive
clarification rounds; new fitting/tuning is prospective follow-up, not clarification.

After adjudication select only follow-ups that could change a decision, at most
two more branch experiments. Freeze new contracts before execution. No useful
in-scope follow-up means stop. Account unavailability preserves checkpoint and
submissions; it does not waive adjudication. Agent agreement is not replication.

## Required pre-run release

Independent proposals and reciprocal critique are complete. Before scientific
execution the coordinator must verify: frozen track manifests; analytical checks;
baseline regression pass; reviewed shared implementation and invariant tests;
fixture resource projection; exact source identity; finite trial reservation;
fresh root separation; process and memory availability. Current phase is design
and engineering preflight, with no scientific run released.
