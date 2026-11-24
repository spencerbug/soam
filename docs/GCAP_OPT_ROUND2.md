# GCAP-OPT round two: aligned repair or error exchange

November 24, 2026. This is the final authorized round of
[SOAM-112](../tickets/SOAM-112-paired-optimization-campaign.md), following the
[independent first judgment](../reports/gcap-opt-campaign/judge-round1.md) and
[public competition brief](../reports/gcap-opt-campaign/judge-round2-brief.md).

## Selection before implementation

The owner clarified that the impartial judge should help suggest the next
competition between iterations. The judge supplied a common question and evidence
constraints, then withdrew. A and B independently committed proposals before
conference: A `b6f1767`, B `195e6d5`; reciprocal critique is recorded in A `92b9dae`
and B `ae4c185`. The coordinator selects these distinct optimizer-level hypotheses
for design/engineering and, conditionally on preflight, the finite inventory below.

A tests opposing visible/missing-bit gradient contributions using a one-sided,
norm-matched projection. A prospective veto requires positive alignment with both
the original data gradient and the regularized gradient before Adam; otherwise
use the ordinary gradient. The scalar full-target BCE and regularizer, architecture,
data and memory contract remain unchanged. The update direction is intentionally
modified: it is not the original gradient, and implicit missing-bit prioritization
is a serious alternative. Adam moment history prevents a per-step descent guarantee.
The antiparallel counterexample and veto were recorded before any fit.

B tests uneven target representation in minibatches. It cyclically redistributes
each original 1,600-record, 50-update block into 50 batches of 32 by target group,
with stable within-batch order. Every validation boundary has the same record
multiset, including duplicates, targets, masks and clean records. It changes
gradient order and batch composition, not total exposure. Group identities are
supplied offline replay scaffolding and never enter neural inference. Counts are
not gradient magnitudes. Generic noise/Adam history and error exchange remain
serious alternatives.

This preserves the offline learning and no-write inference boundaries. It introduces
no new acquisition, persistent-memory or architecture contract. Neither method is
a third research track or a combination of the failed first-round policies.
The exact algorithms and their distinct predictions are owned by the immutable
track protocols/manifests, frozen before fitting. No screen-dependent adjustment.

## Decision and common evidence

Can another specified optimization trajectory repair the same missed familiar
associations reliably enough to change the preference for conventional retrieval?
Offline weights learn reset recall from supplied, distance-separated bipolar
patterns and synthetic erasures. No actions occur; the projection, corruption,
objective, bank and reset are supplied. Online acquisition, integration,
differentiation, reuse, reorganization, continuous switching and play are untested.
This is an optimization prerequisite, not the north star itself.

Keep the original task, six neural families, BANK, numerical settings, full-target
scoring, 1,200 updates of 32 records, validation every 50, earliest minimum
validation BCE selection, fixed projections and no-write checks. Both methods use
the original 32-mask practice pool, not expanded coverage or LR decay. Fresh paired
scientific roots are 24112403 and 24112404. Fixture roots are 24112493 (A) and
24112494 (B). All are distinct from exposed first-round roots. Record each named
bank, mask, initialization and presentation stream separately; shared roots do not
constitute independent researcher replications.

On each root the common GATE directional rule remains at least .02 exact-recall
gain (41 of 2,048 cues), lower selected BCE, worst-association decrease at most
1/64, and BER increase at most .001. Separately require exact/identity >=.95,
BER <=.01 and every association >=58/64 for usable recall on both roots.
Both roots must satisfy the relevant conjunction. Report both independently;
no population precision or capacity ceiling is inferred. A qualified anchor
removes the premise of rescue for that bank.

The anchor's selected-state validation ranks identify the eight hardest targets,
ties by target index. These IDs are evaluator-only and cannot alter training.
Selection can favor anchor-specific weaknesses despite distinct screen masks;
report the candidate-ranked mirror and full-bank/complement results descriptively.
Per association save aligned (root, target, mask) IDs, exact counts, wrong-to-right
repairs, right-to-wrong losses, both-wrong intersection, visible/erased errors,
failure-type repair/loss classes and crossings of 58/64. Check net exact change
equals repairs minus losses. The marginal-conditioned overlap reference ab/64 is
descriptive, not a cue-independence test.

A's specific prediction requires >=5/8 hard targets with positive net repairs,
>=16 net hard-set exact repairs, >=16 net hard-set missing-only repairs, strictly
fewer whole-bank erased-bit errors, and >=60 genuinely accepted gradient rotations
per fit, on both roots. Log proposals, vetoes, degeneracies, norms/angles and
pre-/post-Adam directional limits. B requires >=6/8 positive hard-target changes
and >=16 net hard-set repairs per root, plus verified batching/multiset constraints.
An insufficient error opportunity makes the specific repair claim inconclusive;
the full-bank endpoints remain available. These counts are prospective mechanism
signatures, not unique causal identification. Stronger simpler explanations remain.

If usable recall and practical/mechanism criteria pass, retain the method only as
a development candidate at this load and compare its full cost with controls. If
only optimization improvements pass, retain that scoped contribution and the
remaining deficit. Reversals/error exchange or persistent failures close this
campaign without an optimal-capacity conclusion. Ambiguity permits no preference.
No outcome activates confirmation, scaling or an unrelated roadmap branch.

## Finite inventory and resource release

Use 30 new fits: 12 candidate fits per track (six families times two roots), two
shared fresh GATE anchors executed by A, one 50-update fixture and one exact
1,200-update GATE candidate repeat on root 24112403 per track. A physically runs
16 fits, B 14; shared-anchor cost gives each 15 charged fits. A executes BANK once
per root. Common controls may be reused only with identical effective source,
configuration, data, initialization and evaluation contracts. Only GATE has a fresh
fixed-policy delta. Other families provide absolute qualification and paired
between-policy comparisons, not intervention-versus-fixed effects. No old root or
old fit fills a missing comparison.

Campaign use before round two is 149 of the owner-revised 200 fit cap. This round
raises scheduled consumption to 179, leaving 20 reserved verification fits and one
unreserved slot with no automatic recovery entitlement. No fit-based engineering
test is allowed outside this inventory. The original campaign ceilings of 7,200
CPU seconds, 14,400 summed job-wall seconds, 2 GiB aggregate experimental memory
and 1 GiB new artifacts remain. Keep actual use and measurement gaps visible.

Each concurrent workload is limited to one CPU/float64 Torch/interop/BLAS thread
and <=1 GiB process tree, with no data-loader subprocesses, GPU or Qwen. Before
each fixture reserve one fit, <=120 CPU / 240 wall seconds. A passing fixture must
project the entire remaining inventory at <=75% of its reserved screen cost and
artifact allowance, using at least twice the measured update/evaluation cost.
Provisional screen reservations are <=600 CPU /1,200 wall seconds per track;
these are ceilings, not expected use or uncontended latency. Final limits, sources,
protocol hashes and commands belong in the coordinator release receipt.

Keep first-round source/evidence immutable. Implement in new second-round modules,
with common infrastructure synchronized before concurrent execution. Freeze source
commits/fingerprints and finite IDs before scientific fitting. Finite evaluation,
audits and reporting are counted; no additional training probes. Stop on nonfinite
values, source/data/multiset mismatch, line-search or no-write failure, exhausted
resource limits, or failed exact repeat. Preserve failures and costs; never resume
or silently retry. Correcting a defect requires a reviewed source/version and a
prospective reservation; it may be infeasible within the residual allocation.

Both reports use the first-round common format and lock together. The same judge
independently checks raw evidence and assesses each before comparison under the
same rubric. At most two substantive clarification rounds; no new fitting disguised
as clarification. After this round the campaign ends with a recommendation and
publication-candidate notes. Publishing, more experiments and material changes
require a separate owner direction.
