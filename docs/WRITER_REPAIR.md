# WR1: can a different writer repair both twins without changing their codes?

SOAM-136; selected by the [November 26 owner request](requests/writer_repair_2026_11_26.md).
This protocol specifies one development comparison on the four already exposed
PB1 banks. It changes only the learned symmetric cue weights. Freeze this text,
the manifest and generating source before numerical execution. Fresh allocation
is required; the [ledger](../reports/writer-repair/ledger.json) initially denies
execution. CPU float64, one thread, serial jobs, Qwen/GPU off.

## Question, competing explanations and scope

Can a competent error-correcting writer give **both** similar memories clean
stability and strict one-symbol restoration under the existing representation
and dynamics? [CB1](../reports/CUE_BASIN_DIAGNOSTIC.md) found distinguishing defects
in 28/32 pairs; four passed local checks. A successful new writer would establish
that those defects are avoidable without moving codes. Failure within a finite
optimization budget cannot establish that the representation is impossible.

Compare three explanations: (1) co-occurrence interference is avoidable through
corrective weight learning; (2) the fixed symmetric/zero-block constraints or the
chosen optimizer prevent the requested storage; (3) local restoration is repaired
but free recovery remains inadequate. Preserve the competent simpler reference:
exact compatibility with the acquired keys supplies an information-sufficiency
check, with its exemplar storage explicitly counted. It is not a recurrent writer.

This is offline acquisition from the same sixteen complete keys per bank, followed
by reset, read-only recall. It adds replay/optimization but no new grounded sensory
exposures, actions, feature targets or twin labels to fitting. It does not test
online acquisition, consolidation, learned organization, capacity scaling or play.
The initial sensory projection, categorical codes, state size, symmetry, zero
within-group blocks and update rule remain fixed. No encoder/readout is learned.
Only the cue store is evaluated; PB1's feature receiver and routing are not changed
or claimed to improve. Trajectory-based computation remains an unselected idea.

## Inputs and fixed dynamics

Load archived `reports/passive-branch-campaign/shared/PB1-fixture` and
`PB1-bank01` through `PB1-bank04` through their original receipt/release hashes.
Reuse clean keys, twin mapping and saved co-occurrence W. Do not regenerate a bank
or rebuild the baseline. Preserve the original source hashes for the imported
`soam/passive_branch_lanes.py` and its custody dependencies. The fixture is only
engineering evidence. Roots/seeds and prior exposure remain those recorded by PB1;
there is no new random stream or claim of fresh confirmation.

Each key is sixteen groups of four one-hot symbols. An erased group is all zero.
For a visited group the inactive field is zero. Change to an active symbol only
when its field is the unique active maximum, positive and strictly above the
current field. Otherwise preserve the current symbol, including zero. Use exact
float64 comparisons, two full sweeps, ascending and descending group orders.
No early inference stopping, new tie rule, damping, threshold or candidate seed.
The CB1 unseeded trajectory implementation supplies the frozen update; the fixture
also compares it with an independently implemented categorical update.

## Writer and analytical preflight

Let `w` contain the 1,920 independent upper-triangle cross-group weights. Mirror
them to obtain symmetric 64 by 64 W with zero 4 by 4 group blocks. For each clean
key x, group g and competitor c (three wrong active symbols and inactive zero),
write the restoring inequality

`a[x,g,c] dot w = field(true | x_-g) - field(c | x_-g) >= 1`.

The inactive competitor has zero field. Each constraint row has fifteen nonzero
entries for inactive and thirty for an active competitor, all +1 or -1. There are
16 × 16 × 4 = 1,024 inequalities. Their field interpretation is independently
checked before fitting. The fit function receives only clean keys; no twin IDs,
evaluation masks, task labels, traces or scores enter its interface.

Start `w=0`. Visit constraints in fixed key-index, group-index, competitor-code
order (inactive 0 first). For a violated inequality, project onto its half-space:

`w <- w + max(0, 1 - a dot w) / (a dot a) * a`.

At each full epoch record the minimum margin, maximum violation, violated count,
weight norm, checks and corrections. Stop after the first epoch with all margins
at least `1 - 1e-10`, or 1,024 epochs, or raw `||w||_2 > 1e6`. Always retain the
terminal iterate; do not select a checkpoint using evaluation performance. A
resource interruption is a partial/invalid attempt, not an unsuccessful bank.
No learning-rate sweep, alternate ordering, second writer or outcome-driven retry.

This is cyclic projection onto linear constraints, a perceptron-like corrective
writer; it is not claimed to be the published MinOver algorithm or a maximum-margin
solution. For one projection, `a dot w_new` is exactly one in exact arithmetic.
The symmetric parameterization preserves reciprocity rather than training each
row independently. Classical work connects corrective learning and stability:
[Krauth and Mezard (1987)](https://www.marcmezard.fr/wp-content/uploads/2019/01/87_MK_JPA.pdf).
Its guarantees for other network models do not certify feasibility here.

After fitting, scale W to the baseline's Frobenius norm and round once to the
nearest multiple of `2^-20`, with ties-to-even. This is part of the fixed writer,
not a change in dynamics. Positive scaling alone preserves every categorical
decision; quantization may alter a close comparison and must be evaluated. It
keeps field/energy arithmetic exactly dyadic, as in PB1. With fifteen other active
groups, rounding can change a true-versus-active margin by at most `15 * 2^-20`
and a true-versus-inactive margin by half that. Report pre/post quantization margins,
scaling factor, Frobenius norms and maximum rounding error. Do not refine the grid
after seeing results. Norm matching plus rounding has Frobenius error at most
`sqrt(3840) * 2^-21`. A zero terminal weight is an unqualified output, not rescaled.

Identical weights/codes/dynamics imply identical inference resources. The new writer
has more acquisition work: up to 16,384 clean-pattern presentations and 1,048,576
constraint visits per fit, versus the baseline co-occurrence build. Publish actual
work; do not claim equal training cost or biological locality. Both inference
stores are 4,096 float64 entries = 32 KiB, with 1,920 independent parameters. Clean
replay uses 8 KiB; a dense 1,024 by 1,920 constraint matrix uses 15 MiB during fitting.
Include auxiliary arrays, evaluator exemplars and all saved copies in accounting.

## Frozen evaluation and criteria

Evaluate baseline and quantized corrective W identically. Per bank and arm:

1. CB1's clean all-free tests and every singleton erasure with the other fifteen
   groups clamped: 32 clean trajectories, 256 singleton trajectories and 256 static
   fields, totaling 1,792 group-field reads. A pair passes only if both clean keys
   never change and both restore **all 16/16 groups strictly**. A tie-preserved
   symbol is not a restored erased symbol. Report all 32 pair outcomes, margins,
   distinguishing/shared coordinates and baseline-to-candidate repairs/losses.
2. Free singleton recovery: erase each of sixteen groups of every key, release
   **all** groups, and run both orders for two sweeps. This gives 512 trajectories
   and 16,384 group-field reads. Report exact two-sweep recovery per member, all
   initially correct symbols disturbed, and unchanged last sweep. This is a finite
   neighborhood, not a basin-volume or long-run convergence claim.
3. The same CB1 distinguishing and hash-selected shared erasure masks, both orders,
   with visible coordinates clamped: 960 trajectories and 4,096 group-field reads.
   Report curves for one/two/three erased distinguishing groups and matched shared
   controls. Four erased distinguishing groups are genuinely ambiguous. Preserve
   identical-observation/identical-trajectory checks and report unsupported twin
   commitments separately; never score them as unique recovery. Exact-compatible
   lookup validates information sufficiency without supplying a key to recurrence.

Total = 22,272 group-field reads per arm, 44,544 per root comparison. Fitting-field
arithmetic and independent verification are additionally charged. No ordinary
candidate/feature-stage comparison is needed to answer this storage question.

Primary finite-bank success requires **32/32 pairs in 4/4 banks** to pass criterion
1 under the candidate. A single defect prevents the universal claim. Report partial
repair rather than converting a majority into success. The stronger claim of free
singleton recovery requires **512/512 trajectories in every bank** under criterion
2. It is secondary and does not replace primary storage failure or success.
Larger-erasure results remain descriptive; local success does not certify them.

Primary success establishes representational feasibility for these stored keys
under this writer, not generalization to unseen memories. The training inequalities
directly target singleton support; disclose that overlap. Free trajectories and
multi-group erasures are not fitted. These previously exposed banks are development
units; coordinates, masks and orders are correlated. Report all banks and pair-level
exceptions, no population confidence interval or precision claim. Exact census
thresholds need no interval-width estimate. No aggregate gain hides a lost baseline
pair or a shared-symbol regression.

Decision: if primary succeeds, the original writer's local failure was avoidable
without a representation change. If local success coexists with free-recovery
failure, retain a mixed storage/access diagnosis. If primary fails, report whether
the optimizer reached its margin target, hit its finite limits, or quantization
removed support. Do not infer representational impossibility or automatically
activate representation/trajectory research. Select any successor separately.

## Adversarial review and execution contract

The strongest simpler explanation of a pass is direct optimization of the scored
constraints; that still answers the intended feasibility question, but not useful
ordinary recall. The free and multi-group tests expose this limitation. A symmetric
matrix with favorable individual fields can still redirect a perturbed whole state.
An exact-key lookup can already resolve these noiseless identifiable observations;
this study earns no superiority claim over it. Arbitrary norm growth, tie handling,
test-label leakage, selective checkpoints and discarded failed fits are prohibited.

Prospective ceiling, **pending owner approval**: 8 writer-fit attempts, 600 CPU
seconds, 1,200 summed job-wall seconds, 2 GiB aggregate experimental RSS, 128 MiB new
artifacts. Six planned fits: archived fixture, four banks, exact bank01 repeat.
Two fits are reserved for reviewed engineering recovery, never additional tuning.
Tests use hand-constructed tensor/field examples with no acquired-store fitting.
Serial supervised jobs use the existing `scripts/gcap_opt_job.py`; 90 CPU/180 wall
seconds and 1 GiB per fit job, additionally bounded by the cumulative ledger.
Reserve 60 CPU/120 wall seconds for tests, reductions and independent checks; six
planned fit jobs at 60 CPU/120 wall plus two recovery jobs at 90/180 sum to the
600/1,200 ceiling. No unused prior allocation transfers. Runtime is an unmeasured
ceiling, not a timing prediction; stop rather than extend it silently.

At most eight full root comparisons = 356,352 field reads; allow a further 4,096
synthetic/independent field checks. Reuse existing archived diagnostics for baseline
cross-checks. Fit outputs, input hashes, immutable release, source commit/fingerprint,
software versions, CPU settings, telemetry, actual iterations and all failures are
saved per attempt. Check archived files before and after work. Exact repeat compares
weight arrays, epoch history and evaluation arrays, excluding timing/provenance.

Do not execute numerical tests before allocation. Existing project implementation
is not modified; only new study scripts/tests and documentation are added. The full
historical suite contains fits outside this inventory, so run the named invariant
tests and archived zero-fit custody tests after approval. If an existing code change
becomes necessary, first resolve the full-suite allocation requirement rather than
silently bypassing `uv run pytest`. Static syntax/lint/ticket checks are permitted.

After validation, run fixture, inspect invariants, then four banks in fixed order,
then repeat and a separate independent calculation of the first consequential
local-field outcome. Lock raw outputs before synthesis. Stop dependent inference
on custody, symmetry/block, clamp, rule, fit-budget, no-write, replay or accounting
failure. Preserve failures; corrections require a new source identity and consume
the two reserved attempts. Deliver a concise report, complete pair map, erasure
curves, field trace and measured resources. No publication or remote push is implied.
