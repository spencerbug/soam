# GCAP-D1: bounded gated-memory capacity development screen

November 24, 2026 · [SOAM-109](../tickets/SOAM-109-gated-assembly-protocol.md)
· [numeric manifest](protocols/gated_capacity_dev_v1.json)

## Owner question, scope, and decision

The owner clarified and accepted usable association capacity as the goal, then
requested experimentation. Measure distinguishable stored associations per network
size and per counted memory byte, at declared recall accuracy and cue tolerance,
after competent training. Learned graph recruitment is a mechanism hypothesis,
not the primary success criterion. This supersedes SOAM-109's earlier plan to
postpone capacity. AO-1 v1, the initial routing derivations, all empirical outcomes,
and integration gates remain preserved.

**Proceed with this development screen only.** It is the smallest selected experiment
that compares whether the candidate can learn reliable recall at two loads and two
sizes, and whether optimization has plateaued. It does not establish maximum capacity,
optimal training time, a scaling law, learned assemblies, or a confirmed advantage.
SOAM-110 implements/verifies this contract; SOAM-111 executes it only after the
resource preflight passes. No confirmation allocation or additional experimental
fork is activated. A later confirmation protocol needs fresh corpus roots and
prespecified precision rules. Old numerical allocations do not transfer.

## Observable task and information boundary

Each independent root creates 32 distinct bipolar patterns of length 16, accepting
uniform random proposals only when Hamming distance from every accepted pattern
is at least six. Stop invalid if 100,000 proposals do not supply the bank. Use
prefixes of size 8 and 32; the same bank is paired across models and network sizes.
This supplied distance constraint changes the pattern ensemble; it is not a result
of learning or an estimate for arbitrary random associations.

The cue erases exactly four coordinates to zero (25% erasure). Minimum distance
six means no two stored patterns agree on all twelve visible coordinates, avoiding
an information-theoretically ambiguous recall task. Missingness is observable as
zero among bipolar values. Full unmasked targets are available only to offline
training and scoring. Every trial resets transient state; networks do not receive
an association ID or the pattern bank during inference. The BANK reference explicitly
stores its bank and is charged for it. The network readout produces 16 logits;
decoding uses their sign, with zero treated as +1. Scoring must not repair outputs
using the bank. Nearest-bank identity is an evaluator metric only, with ties wrong.

Enumerate all 1,820 four-coordinate masks. Per root/pattern, deterministically
permute them and reserve the first 600 for training, the next 600 for validation,
and the remaining 620 for the held-out development screen. Separate named RNG
streams select 32 masks from each training/validation pool and 64 from the screen
pool, without replacement. Training also includes one clean cue per association.
The complete pattern is one distinct acquired target; repeated corruptions and
optimizer presentations are replay/exposure, not new independently acquired memories.
No held-out screen cue chooses a checkpoint, learning rate, architecture, or stopping
time. The screen itself is still development evidence, not fresh confirmation.

Inputs are scaled by 1/sqrt(16). Two fixed dense N-by-16 QR projections, each
scaled by 1/sqrt(2), provide s and r; their concatenation preserves input norm and
has rank 16. N is 16 or 32. Projection generation is fixed per size and shared
across roots/models; results are conditional on those projections. No input row,
entry population, assembly membership, or routing graph is supplied to a neural model.

The selected memory contract is persistent offline association storage, recalled
after a complete transient reset. No requirement to preserve arbitrary live state
while all gates close is imposed. A cue-change probe starts from the final state
for one pattern and applies another pattern's cue; score the new target. Blind
continuation after cue withdrawal is a diagnostic, not a capacity criterion.
There are no actions; action-conditioned prediction, action selection, play,
online acquisition, and unobserved-association generalization remain untested.

## Exact models, dynamics, and training

All neural models use float64, CPU, one Torch thread, deterministic operations,
a learned linear 16-output readout, and the same offline target/cue inventory.
Readout logits are used directly for binary cross entropy. The continuous decoded
value for diagnostic error is 2*sigmoid(logit)-1. No output masking is allowed.

GATE uses the two-field equations derived in the [working RFC](GATED_ROUTING_PROTOCOL_DESIGN.md):

```text
a = g*h; q = W*a + 4*s + b
u = g*q
v = V*g + 4*r + beta + h*q
f_h = tanh(u)-h; f_g = sigmoid(v/0.7)-g
E = sum Phi(h) + .7 sum [g log g + (1-g)log(1-g)]
    - .5 a^T W a - a^T(4*s+b) - .5 g^T V g - (4*r+beta)^T g
```

W,V are symmetric with zero diagonals, represented by independent upper-triangle
parameters and expanded for operations. b initializes to zero, beta to -1.
All states initialize h=0,g=.5. Random weight standard deviation is .5/sqrt(N);
readout weight standard deviation is 1/sqrt(readout input width), bias zero.
No extra cross matrix L, hysteresis, or hidden copy is present.

Each of 12 joint settling steps starts with alpha=.5. For each sample independently,
try alpha/2^j, j=0,...,12, accepting the first step satisfying
E(z+alpha*f)<=E(z)+1e-4*alpha*gradient(E).f+1e-12. Reject the run if no trial
is accepted. Count every attempted energy evaluation. The step is a convex
combination with bounded tanh/sigmoid targets, preserving the state box. Step
selection is detached; differentiation follows the selected, piecewise smooth
trajectory. The continuous monotonicity proof supplies a descent direction, but
the finite backtracking budget is a numerical constraint that can fail.

Mandatory controls, with no architecture selection from screen outcomes:

- MOD: same state, weights, readout and gate recurrence, but v=V*g+4*r+beta,
  with no content influence, including initialization. Fixed .5 Euler relaxation;
  bounded states, no claim of the GATE joint-energy guarantee.
- FLAT: same W and a symmetric zero-diagonal V, with g=sigmoid((V*r+4*r+beta)/.7)
  computed from current observation only. Twelve .5 content relaxation steps.
  This is a trained flat selection control, not a supplied oracle gate.
- RNN: N tanh states, full directed A, b, fixed input 4*sqrt(2)*s, twelve
  .5 leaky updates. Its trainable count equals GATE's N^2+17N+16.
- RNN2: 2N tanh states with full directed A, b, fixed input 4*[s;r], twelve
  .5 updates. It matches GATE's retained scalar count and has more parameters.
- FF: two tanh hidden layers, fixed input 4*[s;r], then the linear output.
  Select the largest integer width whose trainable count is at most RNN2's.
  This competent feedforward alternative has no retained episode state.
- BANK: stores the M complete float64 patterns and returns the unique pattern
  minimizing squared discrepancy on visible cue coordinates. No fit. A packed
  binary storage lower bound is also reported, without claiming that implementation.

MOD/FLAT share GATE initialization where parameters correspond. All models see
the same training presentations. Adam lr=.01, betas=(.9,.999), eps=1e-8,
no weight decay; loss is mean binary cross entropy plus 1e-4 times the mean
squared trainable parameter. Clip total gradient norm to 1. No activity penalty
or prescribed gate targets: organization must help the recall objective. This
is persistent offline fitting; E governs transient state settling, not weight
training. Sparsity alone is not a storage reduction in a dense implementation.

Batch size 32, sampling with replacement from the fixed training corpus. Validate
every 50 updates, after at least 200 and at most 1,200 updates. Stop at a validation
plateau when the last three checkpoints have loss range <=max(1e-4,.01*minimum loss)
and exact-recall range <=.01. Save/select the lowest validation loss, ties earliest.
Report the complete learning curve and whether plateau was reached; exhausting
the cap without plateau is optimization-limited, not proof of limited capacity.
Only the epoch budget varies by this declared rule; no learning-rate adjustment,
architecture change, extra seed, or additional tuning is permitted in this version.

## Endpoints, uncertainty, and resource preflight

For each model/size/load/root report overall exact-bit recall, nearest-association
identity accuracy, mean bit error, minimum per-association exact recall, clean-cue
recall, cue-change recall, and first-step versus settled recall. A development cell
qualifies only if exact and identity recall are >=.95, mean bit error <=.01, and
minimum association recall >=.90. These are declared starting design targets,
not user-specified constants or confirmed population guarantees. Changing them
later requires a new protocol and must preserve these results.

Report largest *tested* qualifying load, C/N, C/(2N) for GATE, and C/counted bytes.
Require both roots to qualify for a size/load summary. A pass at the largest tested
load is right-censored. Failure at the lowest load means no tested qualifying load,
not zero true capacity. Do not interpolate, assume monotonic learning, or declare
a maximum from only two tested loads. Relative improvement is descriptive; a
capacity claim must compare controls under the same cue/accuracy/resource criteria.
Report BANK even if it dominates every neural model. It tests recall-evaluator
competence and supplies a simple storage reference, not a neural-size denominator.

Two independent corpus/training roots provide a low-cost development check, not
adequate precision for a confirmed capacity advantage. Cues within a root are
correlated. Report both roots and ranges, without treating individual cues as
independent experimental replicates. For illustration, a two-root t interval has
full width 2*12.706*SD/sqrt(2)=17.97*SD; even root SD .05 gives width .90.
Directional results cannot satisfy an unprovided confirmation precision cap.
No supported-benefit/equivalence claim or historical gate change is allowed.

Deployment tensor budgets are 65,536 bytes at N=16 and 196,608 at N=32, including
stored parameters, both projections, readout, bank if any, one retained state,
and a conservative declared single-query forward workspace. Report components,
independent parameter counts and actual stored scalars separately. RNN2 receives
more parameters than GATE within the common cap; this is a ceiling comparison,
not exact byte matching. Diagnostic clones/traces are evaluator resources, counted
separately. Training optimizer/gradient/activation memory is also recorded, with
the whole process constrained to 2 GiB RSS. Framework/code overhead is covered by
RSS, not hidden in the deployment tensor denominator.

The numeric manifest owns the finite inventory: 48 scientific fits, eight BANK
evaluations, one exact scientific repeat, and six 12-update fixture fits with a
separate root. Total maximum optimizer updates: 58,872. All are new allocation.
Expected scientific cost before calibration is unresolved; permit at most 1,800
CPU seconds, 3,600 execution-wall seconds, 2 GiB RSS and 256 MiB artifacts,
cumulatively including fixtures and repeat. Fixture timing must project the full
remaining maximum-update inventory at <=75% of the residual CPU/wall ceiling,
using at least 2x measured per-model update time plus separately measured evaluation
cost. Otherwise stop before scientific fits and report resource infeasibility.
No budget extension is implied. Reserve 10% for final reporting/checks.

## Diagnostic controls and adversarial review

The strongest simpler explanation is flat selection or ordinary recurrence; FF
also tests whether repeated inference is needed. BANK exposes the possibility
that explicit storage is more economical for this task. Independent stored patterns
and strict recall prevent counting arbitrary labels or duplicate associations as
capacity. The distance-constrained task is deliberately scaffolded; no claim about
natural sensorimotor association distributions follows.

Energy descent can converge to a wrong or averaged memory. A gate can succeed by
copying visible bits while failing the missing bits, so score complete targets
and exact identity. Multiple masks are not independent corpus replicates. A larger
readout or extra modulation state is not free. A training cap is not optimality.
The first-step comparison, matched RNN/RNN2, and learning curves address these
confounds without proving graph organization.

For GATE, record fixed-input energy traces, all-open gate-clamp recall, removal of
the h*q term at inference, and mean gate/activity levels. These interventions
are diagnostics with changed dynamics, not independent fitted baselines or proof
of a learned graph. MOD is the properly fitted content-independent alternative.
The earlier ordinary-chain counterexample still invalidates mediation-only claims.
No route discovery or graph target is supplied; successful capacity would motivate
a later locked causal-access study, not pass it automatically. If capacity fails
with continuing improvement, optimization remains unresolved. If all methods pass
the ceiling, the tested range is insufficient. If GATE loses after plateau, retain
that negative scoped evidence and the simpler reference. No outcome automatically
activates another branch.

Primary-source context remains the [SOAM-109 working RFC](GATED_ROUTING_PROTOCOL_DESIGN.md)
and [Ramsauer et al.](https://arxiv.org/abs/2008.02217), whose distinct types of
energy minima motivate evaluating correct identity rather than energy alone.
The candidate's coupled derivatives are project derivations, not imported capacity
theorems. The owner was notified that usable capacity is a substantive change in
the eventual joint blog/report question; no publication is authorized.

## Execution, reproducibility, and worker procedure

Entrypoint: `uv run python -m soam.capacity.runner fixture|screen|report --output
runs/gcap-dev-v1`. A writable UV_CACHE_DIR may be supplied; it changes no experiment.
Commit scientific sources before the screen and preserve their exact snapshot,
config/source/data fingerprints, versions, precision, thread settings, and source
commit. Fixtures may use a dirty source snapshot and must disclose it. Screen
requires the same scientific source fingerprint as its successful fixture.

Enumerate every ID before execution, checkpoint models and trial status atomically,
and refuse source/config-mismatched resume or overwrite. Bound resources in code
at every optimizer step and evaluation batch. Stop affected work on nonfinite
values, no-write violation, exhausted line search, insufficient patterns, mismatched
repeat, or resource exhaustion. Preserve partial/failed results; never replace
them with a favorable rerun. A defect correction requires a new source identity,
fresh reviewed fixture, and an explicit compatibility decision before any restart;
there are no automatic scientific retries in v1. Cancelled/interrupted executions
still consume their recorded resources.

Qwen may inspect the manifest, select only the next enumerated unfinished trial,
and summarize logs/acceptance checks. It may not change hypotheses, metrics,
models, budgets, stopping rules, or invoke autonomous trials. The primary agent
reviews any proposed command/diff and invokes deterministic bounded code. Use a
direct primary-agent fallback if Qwen fails, recording the failure. Full screen
completion includes the prescribed repeat, all controls, report and archive hashes.
