# November 25: storage and organization before active sensing

## Owner clarification

The owner questioned the recommendation to move from GCAP-OPT to retrieval across
an executed observation-gathering action:

> We haven't yet figured out how to organize information with an information
> modulating network.

> But the very first step is how do we get more control over how information is
> stored and organized. Thats multiple levels below active sensing

The intended direction is to work toward Thousand Brains-like reference-frame
world modelling from recurrent dynamics, building the substrate from the ground
up. The aim is a substrate that could support future scaling while addressing
limitations of existing approaches. The owner did not specify a list of those
limitations here; neither their removal nor scalability has been demonstrated.
Reference-frame world modelling is the longer-term motivation, not authorization
to install a reference-frame architecture or start active sensing now.

## Consequence for current selection

The [final judge's sensing proposal](../../reports/gcap-opt-campaign/judge-round2.md)
was a recommendation requiring owner direction. It was never activated. This
clarification supersedes it as the current next-direction recommendation, without
changing the independent judgment, measured results or historical gate outcomes.
GCAP-OPT remains complete; no fits, allocations or rounds are renewed.

The coordinator's recommendation advanced to a higher-level use of memory before
establishing the owner's intended control over storage and organization. A task
can be closer to the eventual sensorimotor application while still bypassing the
specific substrate uncertainty being investigated. The next design discussion
must stay with information modulation and memory organization.

A prescribed observation-gathering action would test memory across an externally
chosen sensing action; it would not establish learned action selection. If the
agent selected the action to obtain useful information, the test would involve
active sensing in the decision-making sense. Either version is ahead of the
currently selected foundational question. Terminology does not remove that gap.

## What current evidence does and does not establish

The [gated-routing theory](../GATED_ASSEMBLY_ROUTING_THEORY.md) distinguishes
sensory access, recurrent exchange, dormant recall, active-state preservation and
persistent learning. Its two content/modulation fields do not require two
physically separate stores or a supplied assembly graph.

The [capacity protocol](../GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md) trained
reconstruction of supplied patterns after transient reset. In
`soam/capacity/models.py`, modulation changes effective recurrent participation
and sensory influence. In `soam/capacity/engine.py`, supervised optimization fits
persistent parameters through those trajectories. Modulation can therefore affect
learning indirectly through gradients, but these studies did not demonstrate
learned selective allocation of persistent updates, useful discovered sharing or
reorganization. Good recall alone would not have established those capabilities;
the measured GATE failures do not establish that all information-modulating
substrates are incapable of them.

For design purposes keep three questions distinct:

- **Participation:** can modulation control which information influences which
  recurrent states, with the intended isolation or exchange?
- **Storage and revision:** how does that control affect what persistent changes
  are made when information is stored or revised, and what prior information survives?
- **Organization:** can learning discover useful sharing and meaningful separation,
  rather than merely obey supplied partitions or redistribute retrieval errors?

These are distinctions for framing a small discriminating study, not an activated
three-stage roadmap or a requirement for a particular plasticity rule. A causal
relationship between modulation and useful storage behavior must be tested;
gate variation, sparse activity, a lower loss or higher recall alone cannot stand
in for learned organization. Conventional recurrent, structured and hybrid
alternatives remain serious comparators. Full parameter/state/storage/compute
accounting remains necessary before any scalability claim.

## Boundary and next action

Formulate the smallest storage-and-organization question that could determine
whether the modulation mechanism is useful. Explicitly separate control of
transient information flow from control of persistent learning, and state what
organization is supplied versus learned. No particular new learning rule,
architecture, experiment, numerical allocation or confirmation study is selected
by this note. Actions, active sensing, reference-frame integration and play remain
future capabilities.

For future paired campaigns the judge should suggest the next competition at the
owner's selected level of the problem. Closeness to the long-term application does
not justify bypassing an unresolved substrate question. The reusable prompt now
makes that constraint explicit.

Documentation-only clarification: no new fitting, simulation or data exposure;
Qwen remains disabled. Completed protocols, locked submissions, raw artifacts,
judge reports and resource consumption remain intact.

## Evidence review: compartmentalization, capacity and biology

The owner subsequently asked whether a modulation network should segment content
populations into useful memory groups, why it did not outperform a similarly sized
ordinary network, and whether content-addressable geometry on recurrent dynamics
is biologically plausible. The following is coordinator analysis, not a new owner
instruction, frozen mechanism or empirical result.

**Measured comparison.** In [GCAP-D1](../../reports/STUDY_GCAP_DEV.md), N=32/M=32
GATE had 32 content/modulation pairs, 64 retained scalars and 1,584 trainable
parameters; it failed the joint recall guards on both roots. The ordinary 64-state
RNN2 passed both with 5,200 trainable parameters. Counted deployment tensor upper
bytes were 59,008 versus 57,472. The equal-parameter 32-state RNN also failed both.
Thus there was no observed practical advantage for allocating the additional
state to modulation, but this was not simultaneously an exact parameter/state/
compute match. Optimization adequacy and maximum capacity remain unresolved.

**Mechanism gaps, not proven causes of failure.** The measured GATE mean openness
was .9225–.99985 over the initial screen. This is not evidence of the proposed
selective compartmentalization, though a mean alone cannot establish gate
irrelevance. The implementation's effective content coupling is
`diag(g) W diag(g)`: two open groups still exchange through their cross weights;
closing a group attenuates its internal supporting recurrence too. Context-specific
subnetwork selection remains possible, but independent compartment boundaries
among simultaneously open units are not supplied by that factor alone.

Supervised recall training did not explicitly test selective persistent updates
or learned protection under sequential acquisition. Gates influence gradients
indirectly, so it would be wrong to claim they cannot affect storage. The random,
distance-separated pattern bank had no designed compositional or geometric
structure. It tested a useful recall prerequisite, not discovery of similarity
groups. Similarity can support sharing or require separation depending on which
distinctions matter. A basin is a region of network state space, not a neuron
population; grouping units does not itself prove useful basin organization. At a
fixed input/context, merging two required identities into one complete attracting
state cannot preserve their distinct deterministic readouts. The actual screen
tested finite cue-supported settling, not a complete map of autonomous basins.

**Closest computational precedent.** Podlaski, Agnes and Vogels (2025),
[context-dependent neuronal and synaptic gating](https://doi.org/10.1103/PhysRevX.15.011057),
report analytical/simulation capacity and accessibility benefits. Context-specific
assignments and gating rules are part of the model; the result does not establish
unsupervised discovery of those rules by our coupled fields. Context selection,
gate storage and reduced simultaneously accessible memories must be counted in
any comparison. This is a reason to examine the missing learning/selection
contract, not to claim our candidate already inherits the result.

**Biological evidence relevant to the mechanism.** These are observations in
particular circuits/tasks, not a complete biological algorithm:

- [Cichon and Gan, 2015](https://pubmed.ncbi.nlm.nih.gov/25822789/): different motor
  tasks induced plasticity-related calcium spikes on different dendritic branches
  in mice. Disrupting somatostatin interneurons increased branch overlap and
  interference. This supports studying compartmentalized plasticity, beyond
  modulation of retrieval activity alone.
- [McHugh et al., 2007](https://pubmed.ncbi.nlm.nih.gov/17556551/): disrupting
  dentate-gyrus NMDA receptors impaired discrimination of similar contexts.
  [Nakazawa et al., 2002](https://pubmed.ncbi.nlm.nih.gov/12040087/): CA3 receptor
  deletion impaired later recall with incomplete cues. The latter manipulation
  spans learning and recall and does not isolate a retrieval-only mechanism.
- [Park et al., 2016](https://pubmed.ncbi.nlm.nih.gov/27187069/): experimentally
  changing excitability biased neuronal recruitment to a memory trace.
  [Cai et al., 2016](https://doi.org/10.1038/nature17955): overlapping ensembles
  linked temporally nearby contextual memories. Separation and useful overlap
  are both relevant; indiscriminate isolation is not the sole biological strategy.
- [Gardner et al., 2022](https://www.nature.com/articles/s41586-021-04268-7):
  grid-cell population activity had toroidal topology consistent with continuous
  attractor models. [Yartsev and Ulanovsky, 2013](https://pubmed.ncbi.nlm.nih.gov/23599496/)
  recorded volumetric position coding in flying bats. These support neural
  spatial representation, not a universal point-cloud storage mechanism or proof
  that the same circuit learns all geometry from scratch.

The brain-as-3D-scanner description is a functional analogy. These results do not
identify all neural memory with literal geometric coordinates stored in synapses.
Learned synaptic connections, transient population activity and inferred spatial
relationships are different explanatory levels.

**Working interpretation.** The strongest candidate gap is the coordination of
allocation, persistent plasticity and later retrieval, together with the task's
required sharing/separation structure. This is a hypothesis, alongside inadequate
optimization and an unsuitable gating parameterization. It does not establish
that an extra plasticity gate is necessary or sufficient. Before selecting another
optimizer or a sensing task, a prospective mechanism analysis should distinguish
whether useful organization is expressible, learnable and retrievable under the
same full resource/information accounting. No new fits or protocol are authorized.

## Follow-up discussion: what the capacity result says about compartmentalization

The owner asked whether the modulation network failed to earn a storage advantage
over a single content network of the combined size, and whether something is
missing in how the substrate learns to organize populations around useful shared
settling structure. The following separates measurements from interpretation;
it selects no new experiment.

**Measured comparison.** In [GCAP-D1](../../reports/STUDY_GCAP_DEV.md), at N=32/M=32,
GATE's 32 content plus 32 modulation scalars gave 92.72%/93.51% exact recall and
failed the joint usability criterion. The ordinary 64-state RNN2 gave
98.44%/98.73% and passed both roots. That is a state-count comparison: RNN2 had
5,200 trainable parameters versus GATE's 1,584. The equal-parameter 32-state RNN
also failed. Counted deployment tensor upper bytes were 57,472 for RNN2 versus
59,008 for GATE; these include implementation-dependent workspace. No comparison
simultaneously matches state, parameters, memory and compute. The later optimization
campaign did not establish a gated advantage either. Optimization adequacy and
maximum capacity remain unresolved.

**Measured modulation behavior.** GATE mean gates across the original eight cells
were .9225–.99985. Several later policies also produced mostly-open gates.
Forcing them fully open could substantially damage recall, so high averages do
not prove irrelevance. Neither those averages nor the disruptive intervention
demonstrate learned compartments, similarity-grouped basins or interference reduction.

**Analytical limitation of the implemented gate.** The content recurrence uses
`W_eff[i,j] = g[i] * W[i,j] * g[j]`. This follows directly from the frozen equations;
it is not a new empirical diagnosis. It modulates participation of neurons and
their incident connections. If two populations are both fully open, their cross
connections remain active wherever W contains them. Closing a population removes
its internal recurrent support as well as its external exchange. Independent
control of between-group connections while keeping both groups internally active
is not provided by this multiplicative gate alone.

For four distinct neurons, the modulation factors satisfy
`C12*C34 = C13*C24`, since `Cij = gi*gj`. Thus retaining both within-pair factors
at one cannot make both indicated cross-pair factors zero. This is a restriction
on the modulation factors, not a claim that the effective weight matrix has rank
one: W can have arbitrary allowed learned structure. Learned W, different
context-dependent active subsets and coupled dynamics can still support useful
conditional recruitment. Simultaneous active compartments are not a necessary
condition for a capacity benefit from selecting one context at a time.

**Learning and task gap.** Supervised reconstruction and weight regularization
did not require discovered memory groups, selective protection during new storage,
or similarity-based organization. Gates could influence gradients indirectly;
that is not evidence that the intended allocation mechanism was learned. The
random, minimum-distance pattern ensemble had no designed family structure for
testing useful similarity grouping. Also, the partial cue remained applied during
settling, so recall scores are not a map of autonomous attractor basins. Related
memories may share representational structure, but distinct targets must remain
distinguishable; a shared terminal state alone would merge them unless additional
state/context preserved the distinction.

**Interpretation.** The tested modulation implementation has not earned its
resource cost. The result does not establish that useful compartmentalization was
learned and then failed to help. Candidate explanations remain a restrictive
interaction mechanism, inadequate learning pressure/task for organization, and
inadequate optimization. These are hypotheses, not recovered causes of the
observed failures. Reduced interference would also have to outweigh the smaller
active subnetwork and the cost of storing/learning modulation before a net
capacity advantage follows.

There is relevant primary-source precedent: Podlaski, Agnes and Vogels,
[Phys. Rev. X 15, 011057 (2025)](https://doi.org/10.1103/PhysRevX.15.011057),
report capacity and accessibility benefits in contextual associative networks
with neuronal/synaptic gating. Their specified contexts and gating construction
do not demonstrate SOAM's intended discovery of organization, nor an advantage
after charging a learned modulation network as in our comparison. The precedent
supports plausibility, not a conclusion about this candidate.

No fitting, numerical probe, change to the learning contract or new allocation
followed from this discussion. The immediate open issue remains whether the
modulation/learning mechanism can actually produce useful, causally verified
organization, before adding a higher-level sensing task.
