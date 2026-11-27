# WR2: does repaired writing improve ordinary two-glimpse retrieval?

SOAM-137, selected November 27 following [WR1](../reports/WRITER_REPAIR.md) and the
[owner's next-experiment request](requests/writer_retrieval_2026_11_27.md).
Freeze protocol, manifest and source hashes before inspecting WR2 outcomes.
The [ledger](../reports/writer-retrieval/ledger.json) initially denies execution.
CPU float64, one thread, serial jobs; Qwen/GPU off. Zero fits or acquired-store builds.

## Question and decision value

WR1 proved local storage feasible in fixed codes: both members of all 32 twin
pairs became reconstructive. The next uncertainty is whether ordinary cues can
reach those memories and deliver correct features. Replace only cue W, comparing
archived co-occurrence versus archived WR1 corrective weights. Cross each with
PB1 retain and restart policies. Restart is the prespecified primary policy,
selected by PB1's prior result; do not choose the better policy after looking.

Serious alternatives: the old writer was the dominant ordinary-retrieval bottleneck;
candidate initialization or lane selection still misses competent memories;
or correct/useful cue candidates are damaged by feature dynamics or mixing.
Exact-compatible lookup through the same feature receiver is the competent simpler
reference. Stage-wise traces distinguish these explanations without supplying truth
to inference. Retention versus restart is secondary and cannot rescue a failed
primary writer contrast by post-hoc policy selection.

No new sensorimotor learning occurs: prior offline acquisition is reused, transient
state resets between episodes, and inference cannot change persistent parameters.
Both glimpses concern the same item in supplied aligned coordinates. This is an
explicit limitation, not a solution to deciding whether successive observations
belong together. Prototype assembly, action selection, online writing, compression
and biological plausibility remain untested/unselected.

## Frozen inputs, algorithms and information boundaries

Use PB1-fixture and PB1-bank01–04 with their original receipt hashes and namespaces.
Use corrective W from WR1-F and WR1-D1–D4 respectively, locked at `4b65a5c`.
Verify W against WR1 result hashes and all consumed files against a prospective
byte manifest. No re-fitting or rebuilding of W, D, either context's R, or the
lookup store. Four banks are exposed development units; there is no new random
stream or fresh confirmation.

Reuse unchanged `first`, `second`, `lanes` and `feature_read` from PB1. For each W,
recompute G1 from its ten observed groups, ordinary top-two pivot seeds, opposite
visit orders, and two sweeps. Route each lane through the fixed D and four updates
of the fixed feature recurrence; equally mix at G1. Share the G1 prefix physically
between retain and restart, but charge it to each policy for comparisons.

At G2 both policies receive the same observed union and two newly observed groups.
Retain starts from its own W's G1 terminals; restart starts from raw observations.
Both overwrite observations, recompute/reseed the same ordinary pivot rule, run
two cue sweeps and use PB1's held-out-observation support scores to select or tie-mix
the two feature trajectories. The receiver remains `tanh(2*(u + .5*R*f))`, four
updates from zero. Sign at zero is positive; accept only if every magnitude is
at least .5. No truth-assisted initialization, label input or confidence retuning.

Seal prefix and final trace arrays before loading evaluator clean keys, identities,
twin mapping or payloads. Retain the exact parent/index mapping, observed cues,
pivot, seeds, preseed states, every field/state/energy, support scores, lane weights,
feature drive and all four feature updates. Save PB1's DAG template for each policy
with distinct W/prefix/terminal source paths. The evaluator enters scoring only.
Candidate inclusion and error attribution never alter ordinary predictions.

Recomputed baseline arrays must equal every corresponding archived PB1 prefix and
retain/restart terminal array exactly. Raw-observation and exact-compatible-lookup
controls are read from the unchanged parent archive, not claimed as newly executed.
Their original acquisition/inference costs remain disclosed in PB1. Verify their
hashes, clean-cue ceiling, information sufficiency and ambiguity separately.

## Frozen endpoints and decision criteria

Per bank, resolving G2 has 128 sensory rows × two contexts = 256 decisions; the
ambiguous stratum has another 256. Evaluate both writers and both policies.

Primary: paired change in exact final 16-bit reconstruction for **restart**,
corrective minus co-occurrence. A practically meaningful writer improvement
requires at least 13 additional correct decisions in at least three banks, positive
net improvement in the fourth, no increase in resolving bit errors in any bank,
and no member losing more than one of its sixteen resolving responses. These are
the prior PB1 practical effect/guard values applied to the prespecified writer
contrast, not a revised PB1 conclusion. Publish all repairs and losses.

Separately, practical reliability requires at least 231/256 accepted resolving
responses and at most 12/256 accepted-wrong responses in each final stratum,
in every bank. A writer-effect pass cannot hide failure of the ambiguity guard.
If effect passes but reliability fails, report useful improvement with unresolved
practical retrieval. If effect fails, distinguish positive subthreshold effect,
mixed/negative effect and invalid execution; do not call a finite-bank threshold
failure statistical equivalence. No population CI or precision claim is made.

Secondary: retained-minus-restart under corrective W, using the same +13/three-bank,
fourth-positive, bit-error and member guards, reported as a separate contrast.
Also report the writer effect under retention without selecting it as primary.
For every arm publish G1/G2 exact-cue inclusion, duplicate lanes, selected/mixed
cue exactness, exact features, per-member/context counts, feature-bit errors,
accepted/accepted-wrong counts and conditional error rates (undefined if none
accepted), first-versus-fourth feature outcomes, and available headroom to lookup.

Identical full observation histories must produce byte-identical traces and
confidence decisions. Ambiguous forced exact counts receive no identified-recall
credit. Balanced incompatible twins impose at most half forced exact and at least
half accepted responses wrong. Audit these bounds. Do not interpret a complete
cue or high output magnitude as evidence that ambiguity was resolved.

For every accepted-wrong response record candidate absence, presence but exclusion,
tie mixing, and feature first-to-last damage where observed. These flags need not
be mutually exclusive; distinguish computation provenance from causal intervention.
The representative trace is the first corrective-restart resolving accepted-wrong
case in bank/row/context order; if none, first resolving wrong response, then the
first baseline error repaired, then weakest accepted resolving success. Report the
same case under both writers and both policies, without changing evaluation.

Four exposed banks and correlated masks support an exact development census only.
The 13/256 gain is just over five percentage points; 231/256 is just over 90% coverage;
12/256 is below 5% accepted-wrong rate. These are operational thresholds, not confidence
bounds. Publish all four bank results and leave-one-bank-out descriptions. No claim
of generalization to new prototypes, misassociated observations or new banks.

## Analytical preflight and adversarial pass

Equal inference work: per G1 row, six pivot fields +24 cue-update fields, two D
projections and sixteen context-specific feature-vector updates. Per G2 row,
four pivot +16 update +four support fields, two D projections and sixteen feature
updates. Per physical root comparison (two W, shared G1 within W, both policies):
32,256 cue group fields, 2,560 D projections and 20,480 feature-vector updates.
Trace reads and scoring are additional work; no latency advantage is claimed.
Retention adds 1,024 carried-state bytes per episode; both retain original evidence.
Each arm has identical 32 KiB W plus unchanged D/R; count runtime/archive copies,
evaluator keys and lookup storage. The WR1 acquisition cost is historical, not free
when comparing complete learning systems; this experiment evaluates frozen recall.

Strongest false-success route: optimizing storage inequalities could improve
cue completion while ambiguity confidence remains unsafe. Separate effect and
reliability decisions. Another confound is accidentally retaining the old W's
prefix with the new W: recompute each prefix and bind its hash into both policies.
Exact baseline replay tests wrapper fidelity. A correct candidate need not be
chosen or preserve its feature signs, hence the recorded stage-wise diagnostics.
The primary-source associative-memory precedent remains
[Hopfield (1982)](https://authors.library.caltech.edu/records/w41x7-8bn13);
it does not certify this grouped seeded algorithm or its uncertainty decisions.

## Allocation, validation and stopping

Proposed fresh ceiling: **0 fits/builds, 300 CPU seconds, 600 summed job-wall
seconds, 2 GiB aggregate RSS, 128 MiB new artifacts**. No previous budget transfers.
Six planned root comparisons: fixture, four banks, exact bank01 repeat. One full
root-equivalent engineering recovery is reserved, not a new variant or tuning.
Seven comparisons cap fields at 225,792, D projections at 17,920 and feature updates
at 143,360. Allow a further 2,048 cue fields and 1,024 feature-vector updates for
synthetic tests/independent verification. Failed attempts count.

Use serial `scripts/gcap_opt_job.py` supervision. Six regular comparisons reserve
30 CPU/60 wall seconds each; invariant tests, independent verification and reduction
reserve 20/40 each; one reviewed recovery reserves 60/120. This sums to 300/600.
Each tree is capped at 1 GiB; one-second RSS samples can miss short peaks. Timing
caps are conservative ceilings, not measured forecasts. No full fitting test suite.
Add only standalone study scripts; existing project implementation remains unchanged.
Static checks precede allocation; numerical tests begin only after it is approved.

Verify custody, no-write inference, clamp/rule fidelity, separate W prefixes,
matched work, baseline replay, clean feature ceiling, identifiability and paired
ambiguity. Fixture first; then four banks in fixed order; then exact repeat and
an independently implemented cue/feature replay of up to eight selected final
paths (at most 432 cue fields and 256 feature updates if all prefixes are replayed).
Require exact categorical state/field equality and feature absolute error at most
1e-12 (zero relative tolerance); the archived repeat itself must remain exact.
Preserve errors and stop dependent work on invalidity; one reviewed recovery only.
Freeze source hashes anew for an engineering correction and retain the old identity.
Lock raw outcomes before synthesis. Deliver per-bank effects, all-pair recovery,
reliability, controls, one trace, provenance and actual resource accounting.
No extra agent, external publication or remote push is requested.
