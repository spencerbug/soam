# Sparse modulation capacity campaign — frozen initial contract v1

November 25, 2026 · [SOAM-117](../tickets/SOAM-117-sparse-modulation-campaign.md)

**Initial methods frozen; additive implementation released.** The owner approved
90 fresh fits on November 25. The exact method contracts are
[A reviewed v1](../reports/sparse-modulation-a/reviewed-protocol-v1.md) with
[initializers](../reports/sparse-modulation-a/preimplementation-contract.md), and
[B reviewed v1](../reports/sparse-modulation-b/reviewed-protocol-v1.md) with
[release interfaces](../reports/sparse-modulation-b/release-notes-v1.md).
Their earlier prospective/no-allocation wording records the design history; this
common freeze now adopts those methods. Scientific fitting remains unreleased
until source, invariant tests and measured fixture preflight pass.

## Question and selected design work

Can a larger mostly inactive recurrent reservoir recover more usable associations
at the same active-neuron budget than a compact ordinary network, and does learned
modulation or competitive allocation improve over ordinary sparse recurrence in
the same reservoir? The tested benefit is capacity at declared fidelity and cue
tolerance. Total reservoir neurons, parameters, routing metadata, controller work,
readout, state, workspace and actual operations remain counted separately.

The [judge's shared opening brief](../reports/sparse-modulation-campaign/judge-opening-brief.md)
preceded independent proposal commits A `c873dd6` and B `679d842`. Researcher A
proposes cue-dependent learned addressing plus modulation within the selected
recurrent support. Researcher B proposes competitively allocated overlapping
supports from training observations, contrasted with independently allocated
supports at the same sparsity. These are distinct explanatory tracks. Reciprocal
critique is complete; original proposals remain preserved. The two approaches
remain distinct: learned cue-addressed multiplicative modulation versus
training-derived competitive support allocation.

The current common design agreement is64 selectable content indices and20 active
memory/controller units per query, with nested loads8/24 and two fresh paired
corpus/training roots. A proposes10 controller plus10 active content units
(74 physical units); B proposes4 controller plus16 active content units
(68 physical units). Equal active totals do not make the content/controller split
or total neurons equal. Both charge all stored reservoir weights and actual
controller/readout operations; no small nonzero state is omitted by post-hoc
thresholding. Shared compact RNN20, FF20 and explicit BANK controls may be reused
only with exactly identical source/configuration/data/scoring contracts. Each
track also has its own same-reservoir ordinary sparse comparator and routing
controls. FF participation and common output units are reported explicitly;
they are not silently folded into the recurrent denominator.

Supplied address geometry, controller specialization and code/slot scaffolding
must remain labeled. No supplied memory ID or full target enters inference.
These are prerequisite sparse-memory tests, not a demonstrated learned population
graph or complete discovery of organization. Controller-only and address/recurrence
diagnostics must exclude an uncredited bypass of the content reservoir.

The agent learns offline recovery of supplied familiar patterns through supervised
observations. Fixed sensory maps, erasure process, readout/target format, scheduling
and activity constraints are scaffolding. Online acquisition, grid codes, learned
reference frames, action selection, active sensing and play remain untested.
Their roadmap branches are not activated.

## Fresh allocation approved

The owner approved cumulative ceilings of **90 fitting attempts,7,200 CPU seconds,14,400 summed
execution-wall seconds,2 GiB aggregate experimental memory and1 GiB new artifacts**,
over at most **two paired rounds/four branch experiments**. Qwen stays off; no GPU
workload is selected. Reserve9 fits,720 CPU seconds,1,440 wall seconds and102.4 MiB
for verification/adjudication. Split remaining opportunity equally; do not require
equal use. Each track receives40.5 charged-fit opportunity (shared controls can
give half-fit credits),3,240 CPU seconds,6,480 wall seconds and460.8 MiB artifacts.

The initial round reserves exactly **50 physical fitting attempts**. A executes
24: twelve sparse-policy fits, two controller-only fits, eight shared compact fits,
one 50-update engineering fixture and one full exact repeat. B executes26:
fourteen scientific neural fits, one 50-update neural fixture, one full neural
repeat, eight scientific compiler fits, one fixture compiler and one repeat
compiler. Shared compact fits are executed once by A, charged four per track;
A has20 charged fits and B30. Four BANK evaluations do not fit parameters.
No historical control result is reused as a fresh comparison. Reuse requires
identical source/configuration/initialization, data hashes and evaluation artifacts.

The remaining31 unreserved fits and9 verification fits are ceilings, not execution
entitlements. Proposed follow-ups in the track documents are not activated: the
judge assesses the locked pair, offers a public next-competition brief, and the
coordinator routes only a smallest useful prospective follow-up. At most two rounds
and four branch experiments in total. Preserve equal40.5 charged opportunity per
researcher; unused capacity does not automatically transfer. New fitting/tuning
is never factual clarification. A stopped or failed invocation counts in full.
A compiler deriving persistent routing from observations is a fit even without
an optimizer. Pure fixed-matrix algebra tests are not fits. No test may call a
training or data-derived compiler path outside the recorded inventory.

Both researchers plan additive modules/tests with verified historical code imported
read-only. Existing-code modification is not planned. The [static baseline audit](../reports/sparse-modulation-a/baseline-inventory.md)
found108 expected fitting calls in a full regression suite. Those calls have not
run and are not needed simply to reread unchanged historical code. Reuse verified
context and run the relevant new checks/fixtures, charging all actual fitting.
If an existing-code edit becomes necessary, AGENTS.md requires `uv run pytest`
before that edit; its108-fit cost would exceed this approved entire allocation.
Stop and revise the implementation scope or obtain a specific resource decision
before taking that route. Do not evade the requirement with a partial suite or
silently omit its cost.

Use CPU float64, deterministic operations and one Torch intra/inter-op and
BLAS/OpenMP thread per simulation, no data-loader workers, one workload per
researcher. Concurrent simulations have at most1 GiB each within the shared2 GiB
envelope. The14-core/36-GiB hardware remains present, but startup load averages
were6.70/11.68/15.32; recheck load, memory and available thermal indicators before
release. No loaded local model or simulation was found. Thread limits do not
provide core isolation or equal throughput. Both jobs must pass measured fixture
preflight, including the controller, compiled routing, descendants, disk copies
and artifact retention, before concurrent release.

## Frozen comparison and finite execution

Use scientific roots25112501/02, A fixture25112591, B fixture25112592 and fixed
projection seed25112599. Reserve25112503/04 unexposed. New streams use the
`sm-cap-v1` SHA256 namespace in A's initialization supplement; inherited corpus
utilities retain their declared original namespace. Record both, not a renamed
historical stream. Generate a24-target bank then prefix8, 16 bipolar coordinates,
minimum Hamming distance6, exactly4 erased coordinates. Training has clean plus32
masked records/target; validation32 distinct masks; screen64 distinct masks.
Mask partitions600/600/620 retain the inherited separation. No screen feedback
selects checkpoints. Adam/validation/initializers and per-track equations are
frozen in the linked methods. Exactly1200 updates (fixtures50), batch32, validation
at0 and every50, earliest lowest validation BCE checkpoint; no plateau extension.

Primary outcomes are per-root exact recall, identity recall, BER and worst-target
exact recall; report numerator/denominator and full per-target aligned errors.
Qualify only with exact/identity>=.95, BER<=.01, every target>=58/64.
A capacity benefit requires candidate qualification at8/24, compact RNN20 and
own ordinary sparse qualification at8 and failure at24 on each root, high-load
exact benefit>=.02 versus both with no worse BER/worst-target performance.
The2-point margin is31 of1536 high-load cues; prefix-8 loss guard<=.02 allows
at most10 net lost of512. The guard is a separate between-fit interference
interpretation, not sequential acquisition. Route-specific mechanism guards in
the method contracts are additional and cannot rescue a failed capacity claim.

These are two independent bank/training roots, shared across tracks; load/cue
observations are correlated. Report both root values/ranges, paired differences,
per-target distributions and every guard. No population confidence or equivalence
claim from two roots; no precision-qualified confirmation is attempted. Threshold
crossings are development evidence only. Two tested loads give lower bounds/right
censoring rather than the true capacity. Neither agreement among agents nor shared
roots supplies independent replication. No concurrent timing becomes uncontended
latency; report summed execution time and elapsed campaign time separately.

Finite evaluations: each neural fit's25 validation evaluations (fixtures2), one
ordinary64-mask/target screen from the selected checkpoint, trained artifact and
curves. BANK has four screen cells. A candidates additionally have content-clamp,
readout-only suppression and cyclic target/ordinal route reassignment at each
root/load; Jaccard uses all unordered within-target mask pairs and all cross-target
pairs, averaged equally over targets/target pairs. B candidates have precisely
code-only, controller-input-only and code-shift screens per root/load. No new
optimization under these probes. Full same-target masks, routes and logits are
sealed before evaluator-only reassignment. Repeat one high-load candidate per
track at root25112501 from scratch; B recompiles its table as a counted fit.
Compare every persisted model/table tensor, validation curve and ordinary screen
output exactly, excluding timing. No reruns for favorable seeds. Summaries and
no-write/hash/activity audits over existing artifacts do not create new trials,
but all numerical job time is charged. Additional judge verification is finite,
prospectively reserved, at most two substantive clarification rounds.

## Implementation, recovery and judging release

A owns additive `soam/sparse_modulation/__init__.py`, `common.py`, `track_a.py`,
common/A tests and its records. B owns additive `track_b.py`, `compiler_b.py`,
`tests/test_sparse_modulation_b.py` and B records. Worktrees are isolated. Exchange
only committed sources; coordinator integrates sequentially, then freezes one
shared revision/source roster before concurrent simulations. Unique IDs use
`SM1-A-<policy>-<root>-M<load>` / `SM1-B-...`; compiler IDs include `compile`,
fixture/repeat IDs explicitly say so. The full machine inventory is fixed before
fixture release. The common runner must reject duplicate IDs, wrong cached table
hashes, missing provenance and accidental implicit compiler rebuilds.

Engineering checks cover fixed projection, data separation, reset/no-write
inference, strict inactive support, serviced/nonzero activity, parameter/state/
truth separation, deterministic initialization and compiler feasibility/optimality
on constructed algebraic matrices. No-fit tests have a bounded recorded resource
reservation. Measured fixtures use only their reserved roots and50 updates.
Project the finite remaining fitting/evaluation inventory at twice measured
representative cost; scientific release requires it to fit within75% of remaining
track CPU/wall/artifact ceilings and within1 GiB per concurrent job. If not, reduce
scope prospectively or stop for a resource decision; do not spend the reserve by
habit. No model/hyperparameter adjustment follows fixture quality scores.

Monitor each process tree with existing `scripts/gcap_opt_job.py`, one workload
per researcher, explicit fit/CPU/wall/RSS reservation and one-second sampling.
Include tests/evaluation/compilation/repeats, descendants and raw/copy artifact
bytes. Sampling can miss peaks and double-count shared pages. Stop on resource
limit, nonfinite numerical results, inference writes, split leak, hash mismatch,
missing required control or unauthorized source change. Preserve partials and
charge costs. A reviewed engineering correction may use at most two recovery
attempts per track from its remaining unreserved opportunity, after a recorded
source/version change; it cannot silently redefine a method or resume an old fit.
No scientific claim from invalid execution. No automatic retry.

Reports use the same headings: frozen hypothesis/predictions; exact method and
deviations; complete inventory including failures; baselines/outcomes/guards;
independent units/uncertainty; learning curves/optimization adequacy;
memory/exposure/time/compute; reproducibility/source fingerprints; strongest
alternative; conclusions/limitations/follow-up; publication candidate. Track
artifacts and reports must be committed and hashed/locked before joint delivery
to the judge. The judge evaluates execution validity, evidence for claim,
comparison competence/fairness, decision value/north-star relevance, efficiency,
and reproducibility/honest limits, each track separately before comparison.
It independently chooses a consequential raw verification for each. Supported
scoped benefit, informative negative, inconclusive, invalid and no justified
preference are all permitted. Judge conclusions cannot be voted away.

Keep all completed protocols, results/exposure and gate decisions intact. This
study learns familiar-pattern recovery offline after transient reset. Supplied
addresses/slot/code geometry and training targets are declared scaffolding;
persistent integration/differentiation/reorganization, learned world geometry,
action selection and play remain untested. Whether sparse allocation earns
another substrate experiment is the decision this pair can change.
