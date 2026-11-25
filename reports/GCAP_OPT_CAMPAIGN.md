# Four optimization interventions leave gated recall unresolved

November 24, 2026 · SOAM-112–116 · Completed development campaign

**Close this campaign without advancing a gated optimizer.** All four bounded
interventions failed their frozen two-bank joint rules at N=32/M=32. GATE never
qualified for usable reset recall. Feedforward (FF) and explicit BANK qualified on
all four fresh banks under the evaluated policies. Both rounds were valid,
independently adjudicated and reproducible. Optimization adequacy and maximum
gated capacity remain unresolved; this is not evidence of an optimal capacity
ceiling or a general failure of gated memory.

The [owning checkpoint](../tickets/SOAM-112-paired-optimization-campaign.md),
[first contract](../docs/GCAP_OPT_CAMPAIGN.md), [final-round contract](../docs/GCAP_OPT_ROUND2.md)
and [cumulative ledger](gcap-opt-campaign/ledger.json) own scope, prospective rules
and execution. Completed GCAP-D1, its exposure and all historical gate decisions
remain unchanged. No confirmation, architectural change, roadmap integration,
publication or further numerical work is selected.

## Hypotheses, outcomes and decisions

Exact-recall changes below are percentage points relative to paired constant-.01
GATE controls. Each round used two fresh corpus/training roots, with 2,048 paired
evaluation cues per root. Roots, not correlated cues, are the independent units.
Both roots had to gain at least .02 (41 exact responses), lower selected validation
BCE, lose at most 1/64 at the worst association and increase BER by at most .001.
Usability separately required exact/identity recall >=.95, BER <=.01 and every
association >=58/64. Two developmental roots do not establish population precision,
equivalence or confirmation. Sharing roots and controls does not replicate a result.

| Round / track | Frozen explanation and intervention | Exact change, first / second root | Decision-relevant outcome |
| --- | --- | ---: | --- |
| 1 / A | Late Adam steps destabilize learning; decay .01 to .001 after update 600 | −0.195 / +3.125 | Late loss variation and best BCE improved, but one bank lost four exact responses; no reliable recall rescue. |
| 1 / B | Restricted practice masks impair generalization; expand the practice pool from 32 to 600 | −2.539 / +4.688 | More cue coverage and a smaller practice–validation gap did not ensure better recall; the first bank lost 52 responses. |
| 2 / A | Opposing visible/missing-bit gradients hinder repair; norm-matched projection with a pre-Adam alignment veto | −0.195 / −0.537 | Hard-subset gains were offset elsewhere; erased-bit errors rose on both banks. The specific rotation/repair signature failed. |
| 2 / B | Uneven minibatch target representation hinders repair; reorder identical records within each 50-update block | +0.195 / +2.734 | Predicted hard-subset counts improved on both banks; only the second passed the common rule. No usable GATE. |

Each experiment addresses whether a specified optimization defect explains part
of the recall deficit before investing in capacity scaling or memory mechanisms.
R1 could have retained a simple decay or coverage calibration; it retained neither.
R2 could have supported reliable repair of the same difficult associations; the
full-bank and complement results prevented that conclusion. The different
explanations stayed distinct: late-step stabilization, cue generalization,
gradient conflict and minibatch composition. No unsuccessful method was silently
replaced, combined or retuned.

Individual locked reports include all controls, curves, guardrails, complete
inventories, exposure, uncertainty and source/memory accounting:
[decay](GCAP_OPT_A.md), [coverage](GCAP_OPT_B.md),
[gradient projection](GCAP_OPT_R2_A.md), [balanced replay](GCAP_OPT_R2_B.md).
Factual limitations were preserved separately in the
[decay addendum](gcap-opt-a/adjudication-addendum.md),
[coverage addendum](GCAP_OPT_B_ADDENDUM.md), and
[projection attribution addendum](gcap-opt-r2-a/attribution-addendum.md).
In particular, the coverage report's signed gap reduction is not its absolute
gap-magnitude reduction. Projection's split floating-point reductions can alter
trajectories even without an accepted rotation; the complete-policy comparison
does not isolate the causal effect of the rotations alone.

## Independent judge and useful collaboration

Two separate gpt-6.2-astra researchers designed and committed independent proposals
before reciprocal critique. A separate fresh-context gpt-6.2-astra judge received
both locks together. The coordinator allocated resources, checked prerequisites
and integrated evidence; it did not run a third competing research track.

The [first judgment](gcap-opt-campaign/judge-round1.md) assessed A and B separately:
both valid, both informative negative evidence for their frozen joint rules,
population benefits and optimization adequacy inconclusive, no justified treatment
preference. The judge independently replayed all 36 neural primary prediction
arrays and both BANK results, checked streams and guards, and used zero fits.

Following the owner's clarification, the judge supplied the same
[between-round competition brief](gcap-opt-campaign/judge-round2-brief.md) to both
researchers: distinguish aligned repair from exchanging errors. It then withdrew
from method design, implementation and tuning. Independent R2 proposals and
reciprocal critique preceded the fresh frozen protocol and release.

The [final judgment](gcap-opt-campaign/judge-round2.md) finds:

- **A:** valid, informative negative for both the declared policy and mechanism
  signature. Whole-bank repairs/losses were 108/112 and 103/114. Only 54/57
  rotations occurred, below the 60-per-root requirement; erased errors increased.
- **B:** valid, supported changes in minibatch composition and anchor-ranked
  hard-target counts, informative negative for the joint rule. Whole-bank
  repairs/losses were 142/138 and 170/114. First-bank worst-target recall fell
  six cues and selected BCE worsened despite the hard-subset improvement.
- **Comparison:** B has stronger scoped behavioral evidence. Neither earns a
  deployment preference or usable GATE claim. FF and BANK remain competent
  practical references for this supplied reset-recall task.

The judge independently reproduced all 26 R2 neural primary arrays, selected
validation correctness/ranks, both BANKs and the complete balanced-record schedule;
it checked projection traces and aligned repairs/losses. These checks used zero
fits and no additional empirical roots. Neither adjudication required a substantive
clarification round. Agreement among the agents is not empirical replication.

Collaboration supplied consequential safeguards: A provided shared fitting,
scoring and baseline execution; B supplied and checked cue/schedule samplers.
Reciprocal critique preserved original exposure multisets, made the gradient
prioritization alternative explicit and exposed an antiparallel-gradient
counterexample before fitting. That prompted the prospective alignment veto,
whose guarantee ends before Adam. The judge's common brief prompted aligned
association identities, complement counts and candidate-ranked mirrors. Both
mirrors reversed the apparent hard-subset advantage. No track tuned against the
other track's held-out outcomes.

## What was learned, supplied and still untested

In every experiment, neural weights learned offline to reconstruct supplied
familiar 16-bit patterns from partial observations and full supervised targets.
Persistent weights survived transient-state reset; evaluation performed no writes.
The bank, minimum-distance constraint, four-bit erasures, sensory projection,
objective, checkpoint rule, reset and training schedule were supplied. B's final
target grouping was additional offline scaffolding, absent from neural inference.
The expanded-cue track received more distinct synthetic observations despite equal
presentation counts. These differences are disclosed, not perfect matching claims.

The common controls were GATE, MOD, FLAT, parameter-matched RNN, state-matched RNN2,
FF and BANK. Deployment tensor upper counts were GATE/MOD 59,008 bytes, FLAT
58,752, RNN 25,216, RNN2 57,472, FF 53,336 and BANK 13,568. GATE has 1,584
trainable parameters and 64 retained scalars; FF has 5,059 parameters and no
retained episode state. BANK includes its explicit supplied target store. Larger
parameter counts, state differences, workspace, offline replay and fitting are
counted in the track reports. These are costs at one tested load, not scaling laws.

No agent executed an action. Persistent incremental acquisition, discovery of
identities, integration, differentiation, compositional reuse, reorganization,
self-directed play and useful continuous state remain untested. The
[north star](../docs/NORTH_STAR.md) makes these capabilities central. This campaign
reduces uncertainty about four prerequisite optimization ideas and exposes
misleading recall summaries; it does not demonstrate learned organization. A
useful conventional agent and evidence for a SOAM mechanism remain distinct goals.

## Inventory, exposure, resources and verification

The campaign completed two rounds and four branch experiments, with no failed,
restarted, excluded or stopped scientific trials. Four exact repeats passed.
There are **179 fitting attempts of the authorized 200**: 109 baseline regression
attempts, 62 scientific fits, four 50-update fixtures and four 1,200-update exact
repeats. Four BANK evaluations required no fitting. Each researcher was charged
89.5 attempts including half of shared overhead; actual execution differed because
A ran the shared controls. Twenty reserved verification fits and one unreserved
slot remain unused. Unused allocation does not authorize a third round.

Fresh scientific roots were 24112401/24112402 in R1 and 24112403/24112404 in R2;
fixture roots were 24112491–24112494. Each bank had 32 supplied associations. All
experimental fits together made 79,400 updates and 2,540,800 training
presentations, including fixtures/repeats; regression-test exposure is separate.
Validation selected checkpoints and development screens assessed outcomes.
Previously inspected GCAP-D1 data were not treated as fresh or resumed. Every
trial ledger retains named seeds, streams, configurations and exposure receipts.

Recorded numerical, reporting, audit and verification components sum to about
**240.4 CPU seconds and 258.3 summed execution-wall seconds**, against 7,200 and
14,400 ceilings. The [ledger](gcap-opt-campaign/ledger.json) itemizes measured
components; final administrative checks are separately recorded in
[final resource audit](gcap-opt-campaign/final-resource-audit.json). These are
measured subtotals: some startup, collection-only and read-only work lacked
complete telemetry. Inner fit times are not added again to outer job times.
Elapsed campaign time was roughly one hour from the minute-resolution first
hardware observation; the final receipt records its endpoint. Overlap reduces
elapsed time, not summed job consumption. Concurrent timings are not uncontended
latency comparisons.

The 14-core, 36-GiB laptop ran CPU float64, deterministic Torch, one Torch
intra/inter-op thread and one BLAS/OpenMP thread per workload, no data-loader
subprocesses. Both scientific jobs overlapped in each round. Thread limits are
neither core isolation nor equal throughput. The largest sum of concurrent jobs'
sampled RSS maxima was **686,178,304 bytes (0.639 GiB)**. Each stayed below its
1-GiB allowance. One-second process-tree sampling can miss short peaks; this is
not a guaranteed bound on unsampled memory. Final inspection found no simulation
or loaded local model, 87% memory free and no recorded thermal/performance warning;
direct temperature telemetry was unavailable.

The four unique raw archives total **93,469,789 bytes**; keeping them both in
researcher worktrees and the integrated checkout doubles that raw storage to
186,939,578 bytes. The final audit additionally charges reports/plots, test
temporary artifacts (10,381,797 bytes), caches and conservatively all current
Git objects, including preexisting objects. Its conservative charge, including a 10-MiB closing-metadata allowance, is
329,038,309 bytes (0.306 GiB), below the 1-GiB ceiling. The exact inventory and
limitations are preserved in the receipt.

Qwen's initial extraction failed after 156.33 seconds. Its reported resident model
was 25 GB on GPU, not within the later experimental memory envelope; complete
process telemetry was unavailable. The owner disabled it before any scientific
simulation. The model was unloaded, local inference stayed off and there were no
GPU experiments. This prior footprint is disclosed separately rather than hidden
inside a claim that the whole session used less than 2 GiB.

The mandatory baseline suite exposed a coordinator accounting error: its profiling
guard raised at attempt 61, Python disabled profiling and pytest continued to 108
attempts. The owner explicitly raised only the fit ceiling from 120 to 200. One
targeted correction added the 109th attempt. All 358 baseline cases passed across
the original run and correction; this was not one clean full-suite pass. The
original 357 passes/one instrumentation-induced setup error, receipts and cost
remain preserved. No scientific result depends on that instrumentation.

Relevant checks included 16 R1 no-fit invariant checks and eight R2 checks,
fixture resource/scientific preflight, source/stream/no-write checks, exact repeats,
full independent judge replays, integrated artifact/source hash audits, Ruff and
ticket validation. A full suite was not repeated after fitting: doing so would
consume the allocation on unchanged historical fixtures. Integrated scientific
source identities match those verified and executed in the worktrees.

## Source custody and local commits

| Evidence | Generating source commit | Locked submission commit |
| --- | --- | --- |
| R1 A | `a7c73c212c7334f0eb1bff4650c4f9cd83d44748` | `57750a954099f794da0b2aa6d0299383cdc8f0e3` |
| R1 B | `75167845251fbcdc3e6f39cea459cf65fd356691` | `ecc9c2aaf79e22d3f7b07c0678d892ec14578e19` |
| R2 A | `7c31efe4cd607567074a723ff5facfe963aeedd7` | `c813896008cd6dedb0b6998fc44b97245b1bf6a3` |
| R2 B | `680a82bbb42b9e5cbcc41aa74f17410b5a3bbb8b` | `269022f4d4673117701fda74cdee83cc8f3a31eb` |

R1's 19-file scientific fingerprint is
`f2e977d84199ad89c67db3af8eb5b4609cce079de35b036dfc5771e5b36bea5a`;
R2's 29-file fingerprint is
`d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8`.
R2 preserved every R1 scientific file. Python 3.12.13, PyTorch 2.14.1 and NumPy
2.5.4 with arm64 macOS settings are archived with each source snapshot.

Coordinator branch `codex/gcap-opt-campaign` sequentially integrated R1 at
`e48ab79` then `0ff9645`, R2 at `d823ffe` then `05b2b23`, and the final attribution
addendum at `9846f9f`. Researcher branches/worktrees `codex/gcap-opt-a` and
`codex/gcap-opt-b` retain their independent commits and artifacts. The
[R1 hash audit](gcap-opt-campaign/integration-hash-audit.json) and
[R2 hash audit](gcap-opt-campaign/integration-r2-hash-audit.json) verify custody.
No push, deployment or publication occurred.

## Publication candidate

**Proposed takeaway:** smoother optimization, a smaller generalization gap and
improved recall on a baseline's hardest memories can all coexist with inadequate
overall retrieval. The especially concrete final-round example is B's first bank:
the hard eight gained 46 exact responses while the other 24 lost 42, yielding only
four net gains against a margin of 41. Both candidate-ranked hard subsets had
negative nets. This matters for evaluating memory interventions without allowing
an attractive subset or proxy to replace usable recall.

Supporting evidence is the locked reports, full learning curves, aligned raw
counts and independent judgments above. Limitations include two roots per round,
supplied targets and identities, finite optimization, selection-dependent hard
sets, floating-point/Adam trajectory effects and successful simpler controls.
The judge has independently verified the consequential signs and denominators.
Before publication, review the integrated figures and wording against the addenda,
preserve every unfavorable result and obtain separate publication authorization.
A broad population or capacity claim would need a new appropriately designed
study. No full blog post has been prepared.

## Recommended next decision

**Historical November 24 recommendation; superseded by the
[November 25 owner clarification](../docs/requests/substrate_first_2026_11_25.md).**
The owner prioritizes control over storage and organization through modulation
before sensing tasks. The original judge's recommendation below remains preserved;
it was not activated. Measured results and adjudication are unchanged.

Authorize or decline a fresh competition asking whether retained history improves
identification or prediction **after an executed observation-gathering action**
when the current observation alone is ambiguous. Include competent conventional
recurrence and explicit history memory with comparable histories and training.
This follows the judge's evidential gap and is more relevant to the north star
than another reset-recall tuning cycle. It changes the task and requires owner
direction; this campaign activates no successor.
