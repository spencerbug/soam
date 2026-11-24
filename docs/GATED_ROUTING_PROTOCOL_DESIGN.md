# Gated routing protocol design — SOAM-109

November 24, 2026 · working RFC owned by [SOAM-109](../tickets/SOAM-109-gated-assembly-protocol.md)
· baseline `2cdceb9` · **design in progress; no empirical allocation frozen**.

## Question and first mechanism decision

Can a population learn useful content-dependent, multi-step recruitment of sensory
receptiveness under dense fixed input, beyond flat selection or ordinary recurrence?
The first uncertainty is whether two retained fields suffice without an additional
content-to-modulation matrix. The answer below is a constructive mathematical yes
for a local causal path, not evidence that fitting discovers useful assemblies.

Use the dormant-state energy in the [initial theory](GATED_ASSEMBLY_ROUTING_THEORY.md#9-owner-clarification-multiple-entry-graphs-and-possible-dormancy)
as the smallest candidate to investigate. Do not yet select its empirical use.
Let h be content, g modulation, a=g*h a derived signal, s=P_h x, r=P_g x.
P_h and P_g are fixed dense maps. W and V are symmetric; beta is a modulation
bias. There is no L matrix, third retained state, supplied entry subset, or group
membership. With positive temperature T and time constants:

```text
q = W a + s + b
u = g * q
v = V g + r + beta + h * q
tau_h dh/dt = tanh(u) - h
tau_g dg/dt = sigmoid(v/T) - g

E = sum Phi(h) + T sum [g log g + (1-g) log(1-g)]
    - .5 a^T W a - a^T(s+b) - .5 g^T V g - (r+beta)^T g
Phi(h) = .5 [(1+h) log(1+h) + (1-h) log(1-h)]
```

Thus E_h=atanh(h)-u and E_g=T logit(g)-v. Each gradient component
has the opposite sign to its corresponding velocity; dE/dt<=0, with equality
only at a stationary point in the interior. Finite weights and fixed finite
input give inward boundary fields and bounded energy. This is the continuous
fixed-input equilibrium-set argument from SOAM-108; useful recall, uniqueness,
global convergence to one equilibrium, and an adequate discrete integrator do not
follow. A positive-definite joint Hessian is sufficient for local stability.
Separate positive diagonal blocks are insufficient.

## Content can recruit through modulation recurrence

The apparent obstruction in the minimal dormant rule was local: at h_i=0, the
term h_i q_i cannot directly recruit recipient i from somebody else's content.
It does not imply an absence of an indirect causal path. At a state with W=0,
q_A=s_A+b_A != 0, and V_BA,V_CB != 0, change only h_A, keeping x and all g
identical. Then h_A changes the drive of g_A, g_A changes g_B, and g_B changes
g_C. In a synchronous discrete update, the first possible changes are in g_A
at update 1, g_B at update 2, and g_C at update 3 when V_CA=0. In continuous
time the leading effect at C is order t^3, with coefficient

```text
(q_A / tau_g) * (sigma'(v_A/T)/T)
  * (V_BA / tau_g) * (sigma'(v_B/T)/T)
  * (V_CB / tau_g) * (sigma'(v_C/T)/T) / 3!
```

for the derivative with respect to initial h_A. This expression is evaluated
at the initial state; additional paths can contribute in a general network.
There is no hard latency in continuous time. Dense input still reaches every
potential recipient. A recipient with h_C=0 can be recruited through V g;
after g_C rises, its content can respond to its own broadly available s_C.

This path is h_A -> g_A -> g_B -> g_C, not evidence that observations are passed
as packets, and not a claim that content in every intermediate population is
required. The optional L variant supplies a shorter path but adds N^2 weights.
It is unnecessary for this feasibility witness and remains unselected. Zero
q_A, saturation, absent V paths, cancellation, or overly strong inhibition can
eliminate or make the effect useless. These are learning/operating-point risks.

If modulation instead obeys dg/dt=f(g,x) with content-independent initialization,
uniqueness of the same initial-value problem makes its trajectory identical under
an intervention on h with x and stochastic draws fixed. This is the exact
modulation-only null. Removing current content drive *after* content has cued g
does not satisfy that null: earlier content can remain encoded in g. Associative
modulation is still optional and is not established by the witness.

## Memory, leakage, support, and integration

The candidate naturally supports a dormant-recall contract: clamp g_i=0 and
h_i decays with time constant tau_h. Associations stored in W,V do not change
during that decay, but they still must be correctly recalled after reactivation.
An arbitrary episode value erased from both h and g cannot be recovered unless
it is supplied again or was stored elsewhere. No hidden copy is permitted.
Whether a pilot also requires a specifically named live episode value is an
unresolved task choice; it must not silently become a universal retention demand.

For |h_j|<=1, g_i<=epsilon, and finite row sum K_i=sum_j|W_ij|,
|u_i|<=epsilon*(K_i+|s_i+b_i|). Since |tanh u|<=|u|, persistent low
receptiveness gives |h_i(t)|<=exp(-t/tau_h)|h_i(0)| +
epsilon*(K_i+|s_i+b_i|)*(1-exp(-t/tau_h)). This is a leakage bound,
not a useful-memory proof. At exactly zero gates there is no sensory/content
recurrent transmission. Finite sigmoid drives do not provide exact zero gates.
V can still transmit modulation between dormant recipients; this is intended
recruitment and must be counted, not described as total isolation.

Closing sender/recipient gates removes recurrent support. An active fixed point
is preserved only if its gated drive is unchanged; the earlier supporting-edge
counterexample remains relevant. Genuine changes must be able to reopen gates.
All-closed accuracy must be scored against full targets, never against a mask
chosen by the model. A new input changes the energy and contributes external work.

Continuous descent does not settle the discrete choice. Two viable implementation
options are finite backtracking along the joint velocity, or sequential exact
coordinate minimization with zero diagonals in W,V. For the latter, each coordinate
has a strictly convex entropy term plus a linear interaction, and its minimizer
is the stated tanh/sigmoid value holding the other coordinates fixed. A convex
relaxation toward that minimizer decreases energy. A fixed coordinate order could
manufacture apparent recruitment order; random/counterbalanced order and its costs
would need a protocol. Neither integrator is selected before the causal evaluator
and practical cost are resolved. Interventions/clamps change the system and do
not automatically inherit its unforced energy argument.

## Distinct adversarial pass: the first endpoint is insufficient

Consider the proposed endpoint "upstream intervention changes a later recipient;
restoring an intermediate state removes that change." A three-state ordinary
linear chain provides exactly that result:

```text
z_A(k+1)=rho*z_A(k)
z_B(k+1)=rho*z_B(k)+w*z_A(k)
z_C(k+1)=rho*z_C(k)+w*z_B(k),  |rho|<1.
```

Change z_A(0), hold input fixed, and restore B's factual state at each update.
C's counterfactual response disappears even though no state gates sensory access,
no assemblies are learned, and there is no associative memory. A readout from C
makes the intervention task-relevant too. A stronger variant adds saturation or
input-dependent gain. Thus mediation plus task loss alone cannot establish
selective receptiveness or a benefit from the proposed organization. Matching
lesion magnitude is useful but does not remove this counterexample: ordinary
recurrence can have nonuniform causal importance.

The next evaluator must separately establish (1) content-to-modulation causality,
(2) a modulation-mediated change in the recipient's response to *new local sensory
drive*, and (3) useful, selective behavior on fresh contexts. In the candidate,
the instantaneous content-drive derivative with respect to a diagnostic local
sensory input is g_i; the state-velocity derivative also includes tanh operating
gain. Tests must distinguish receptiveness from saturation. A diagnostic drive
is evaluator-only and cannot be counted as extra task evidence. It must be applied
in matched clones with identical factual input and without parameter writes.
Generic recurrent and flat-gating controls need comparable causal probes wherever
defined; an absent modulation field cannot simply be scored as zero evidence.

The strongest simpler explanation is an input-conditioned flat mask plus ordinary
recurrent memory. A second is a larger conventional recurrent network whose
extra state supports the same computation. A third, narrower alternative is
modulation-only recurrence with no content influence. The first two must be
competently fitted under disclosed parameter/state/input/compute budgets. The
third has a provably zero content-intervention effect under the stated null,
yet could still solve the observable task. No positive mechanism score alone
justifies rejecting those explanations.

## Primary-source context and sensorimotor boundary

[Hopfield (1984)](https://www.rctn.org/bruno/public/papers/hopfield84.pdf), especially
the fixed-input symmetric energy derivation, supplies the relevant classical
stability precedent. The coupled derivatives and indirect recruitment witness
above are derived here. They are not a theorem imported from that paper.
[Spratling (2008)](https://www.frontiersin.org/journals/computational-neuroscience/articles/10.3389/neuro.10.004.2008/full)
studies a particular equivalence involving input-targeted inhibition; it does
not validate this learning rule or the proposed graph claim.
[Goyal et al., Recurrent Independent Mechanisms](https://arxiv.org/html/1909.10893v6)
is a close selective-recurrent-computation precedent with supplied groups and
sparse attention-based interaction, unlike the proposed undisclosed neuron roles.
[Driscoll et al. (2024)](https://www.nature.com/articles/s41593-024-01668-6)
provides a serious ordinary-RNN explanation for reusable dynamical motifs.
These are focused primary-source comparisons, not an exhaustive novelty search.
PMC full-text pages were blocked; publisher/author sources were used instead.

A stationary cue-completion/re-cue/change task is the smallest candidate setting.
It could test offline learned associations and transient recruitment after a state
reset, with supplied observation structure. It would not establish rapid persistent
acquisition, action-conditioned prediction, active perception, action selection,
or play. A future task must state exactly which observation facts identify a
genuine change rather than a distractor; observationally identical causes cannot
be distinguished without history, additional evidence, or supplied assumptions.
[E0-HOLD](../reports/STUDY_E0_HOLD_DECISION.md)'s residual zero-input drift and
recovery limitation remain intact. Neither sensory gating nor this algebra fixes
them. Historical AO-1, handover, and shared-population gates are unchanged.

## Finite untrained design audit declaration

Before execution, authorize only the following algebra/counterexample checks.
No task corpus, fitted weights, trajectory search, empirical pilot, or confirmation
data may be generated. This is a fresh allocation, unrelated to AO-1 v1.

<!-- routing-feasibility-config:start -->
```json
{
  "version": 1,
  "seed": 20261124,
  "dimension": 3,
  "samples": 16,
  "temperature": 0.7,
  "step": 0.1,
  "steps": 4,
  "finite_difference_epsilon": 0.000001,
  "tolerance": 0.00000001,
  "cpu_seconds": 60,
  "wall_seconds": 120,
  "rss_bytes": 1073741824,
  "artifact_bytes": 1048576,
  "max_attempts": 2
}
```
<!-- routing-feasibility-config:end -->

For 16 states, sample h uniformly in [-.5,.5], g in [.2,.8], W,V as
.1*(A+A^T) from independent standard normals, and s,r,b,beta as .2 times
standard normal. Compare energy gradients with autograd and centered finite
differences; check continuous dissipation and boundary direction. One supplied
three-unit fixture uses W=0, V_AB=V_BA=V_BC=V_CB=.8 and other entries zero,
s=(1,0,1), r=b=0, beta=(-2,-2,-2), h=0, g=.2, tau_h=tau_g=1.
Change h_A from 0 to .5; use four synchronous Euler steps solely to expose
causal dependency order. Compare factual, changed, B-gate-restored, and
content-independent modulation conditions. This Euler witness is not the selected
integrator or a numerical convergence test. An ordinary chain with rho=.5,w=.8
and z_A(0)=.5 provides the evaluator false-positive witness over four steps.

Save complete states, all failures, source/config hashes, commit/dirty status,
versions, dtype, device/threads, actual CPU/wall/RSS, exact exposure and zero
optimizer updates. Refuse overwrite. At most one defect correction/retry within
the cumulative limits; preserve both attempts. No parameter adjustment to obtain
a preferred result. The script must distinguish expected counterexamples from
failed equation checks. This audit does not calibrate model-fitting resources or
the statistical power of a recruitment evaluator.

## Outstanding decision work

Mechanism feasibility is no longer blocked on an L matrix. The smallest useful
next step is to finish the causal-access evaluator before committing to a task,
training rule, integration scheme or resource budget. The ordinary-chain
counterexample makes freezing a mediation-only endpoint premature.

Still required under SOAM-109: one observable task and memory contract; exact
offline objective/optimizer and organization pressure; matched controls and
initialization/readouts; locked route discovery independent of confirmation;
new-drive access probes and evaluator false-positive fixtures; primary practical
margin and all usability guards; independent-unit/interval-width/resource
preflight; finite development inventory, fresh streams and stopping rules; then
proceed/revise/stop and the necessary implementation handoff. None is implicitly
accepted by this working RFC or the untrained checks. No implementation ticket is
activated and no empirical allocation is inherited from SOAM-104.
