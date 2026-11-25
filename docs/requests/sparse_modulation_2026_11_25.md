# November 25: sparse modulation at matched active population

The owner selects sparse modulation experiments as the next investigation:

> instead of comparing the baseline to one where we have the same number of total
> neurons it should be the same number of active neurons part of a larger sparse
> network where a smaller subset is active at any time.

> Sparse modulation experiments are next

The hypothesis is that inhibitory modulation can select a small participating
population from a larger dormant reservoir, reduce interference and increase
usable storage per active population. This changes the primary resource comparison
from equal total neurons to equal active neurons. The capacity benefit is a
hypothesis to test, not established by the selection.

Report total reservoir size, all persistent parameters, modulation/routing state,
readout, workspace, actual compute and deployment bytes alongside the active
denominator. More capacity per active neuron can be useful even when total storage
grows; it is not automatically a gain per stored byte or unit of computation.
Do not relabel small nonzero values or densely evaluated controller state as free
inactive capacity. Count content and controller participation, peaks, simultaneous
and episode-union activity, and storage/retrieval separately.

The primary target remains usable association capacity. Include a small ordinary
active-width baseline and a competent ordinary sparse comparator in the same
larger reservoir, with comparable observations and learning opportunity, so that
extra storage is distinguished from a benefit of the learned modulation. Supplied
addresses/partitions are labeled scaffolding and cannot stand in for learned
organization. Exact architecture, learning rule, activity definition and numerical
criteria must be frozen in the new protocol before implementation/fitting.

This selection follows the [substrate-first clarification](substrate_first_2026_11_25.md).
Grid-cell codes, reference-frame world models, active sensing and play remain
later capabilities. Historical GCAP-D1 and GCAP-OPT results and gates stand.
No completed training resumes and no historical allocation transfers.

[SOAM-117](../../tickets/SOAM-117-sparse-modulation-campaign.md) owns the fresh
campaign, using the [two-researcher/judge workflow](../PAIRED_RESEARCH_PROMPT.md).
The judge's [public opening brief](../../reports/sparse-modulation-campaign/judge-opening-brief.md)
was supplied identically to both researchers before independent proposals. The
judge then withdrew from method design. Qwen remains disabled. CPU float64,
one Torch/BLAS thread per workload is the starting numerical contract.

The owner subsequently approved the concrete90-fit campaign on November25:
9 fits reserved for verification, at most2 paired rounds/4 experiments,7200 CPU
seconds,14400 summed numerical-job wall seconds,2 GiB aggregate experimental
memory and1 GiB new artifacts. The [frozen common contract](../SPARSE_MODULATION_CAMPAIGN.md)
owns the selected methods and initial50-attempt inventory. Numerical fitting
still requires source/invariant/resource preflight. No historical allocation transfers.
