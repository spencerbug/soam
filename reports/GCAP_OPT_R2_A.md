# Gradient projection repaired some hard memories and broke others

November 24, 2026 · SOAM-115 · Final round · Researcher A

**The projected-gradient update failed the development criteria on both fresh banks.** Compared on the same 2,048 erased cues per bank, GATE recovered 108 previously incorrect cues and broke 112 previously correct cues on root 24112403. It recovered 103 and broke 114 on root 24112404. The practical target was at least 41 net repairs per bank. Missing-coordinate errors increased by 23 and 45, respectively. FF and explicit lookup reached all four usability targets on both banks.

The eight associations ranked hardest in the anchor's separate validation set did gain 49 and 20 net correct recalls. The other 24 lost 53 and 31. Choosing the eight hardest associations under the candidate reverses the apparent benefit on both banks. This is evidence that training changes *which* memories are recoverable while leaving the practical recall problem unresolved. Close this optimizer branch. [Frozen protocol](../docs/GCAP_OPT_R2_TRACK_A.md) · [manifest](gcap-opt-r2-a/manifest.json) · [root decisions](gcap-opt-r2-a/decision.json)

## Matched recall and usability

Each cell below gives anchor → projection, in percent except validation BCE. Roots are independent corpus/training units. IDs and masks are paired within roots. The overall exact-recall changes span −0.537 to −0.195 percentage points across the two roots. These are descriptive paired values. Correlated masks are not independent replications, and the deployment/population effect remains uncertain.

| Root | Exact % | Identity % | BER % | Worst association % | Best validation BCE | Selected update |
|---|---:|---:|---:|---:|---:|---:|
| 24112403 | 89.502 → 89.307 | 98.633 → 98.096 | 1.453 → 1.584 | 68.750 → 67.188 | .042126 → .042460 | 1000 → 1100 |
| 24112404 | 89.014 → 88.477 | 98.584 → 98.389 | 1.355 → 1.498 | 70.312 → 62.500 | .044418 → .045126 | 850 → 900 |

Neither bank reached the two-point gain or lower selected BCE. The allowable BER increase of .001 was exceeded on both. Root 03's worst recall fell by the permitted 1/64, while root 04's fell by 5/64. All four GATE fits missed absolute exact, BER and worst-association targets and cleared the identity target. Neither the anchors nor the candidates qualified. None of the four GATE histories reached the historical plateau. The finite training horizon leaves optimization adequacy open.

## Aligned repairs and failure transfers

Hard targets were ranked with the anchor's selected checkpoint on separate validation masks before extracting their paired screen outcomes. Visible/missing failure categories use the failing arm: a missing-only repair starts from an incorrect anchor response in which every visible bit was correct. A missing-only loss ends with a candidate response of that kind.

| Outcome | Root 24112403 | Root 24112404 |
|---|---:|---:|
| Whole-bank repairs / losses / net | 108 / 112 / −4 | 103 / 114 / −11 |
| Anchor-ranked hard group repairs / losses / net | 65 / 16 / +49 | 47 / 27 / +20 |
| Hard associations with positive net recall, of 8 | 7 | 5 |
| Hard missing-only repairs / losses / net | 29 / 11 / +18 | 23 / 16 / +7 |
| Other 24 associations, net | −53 | −31 |
| Candidate-ranked hard group, net | −30 | −54 |
| Whole-bank missing-bit errors, anchor → candidate, of 8,192 | 323 → 346 | 307 → 352 |
| Whole-bank visible-bit errors, anchor → candidate, of 24,576 | 153 → 173 | 137 → 139 |
| Both arms wrong on same exact cue | 107 | 122 |
| Expected shared wrong cues from within-association error marginals | 26.53 | 30.95 |

All eight hard targets offered at least one repair opportunity on each root. There were 103 / 91 hard-set anchor mistakes, including 44 / 45 missing-only anchor mistakes, so both 16-net-repair thresholds were attainable. Both banks passed the five-positive and hard-set 16-net-exact components. Only root 03 passed the 16-net-missing-only component. Neither reduced whole-bank missing-bit errors or reached the required 60 accepted rotations. Both the common signal and the specific mechanism signature fail. The expected overlap sums each target's anchor errors × candidate errors / 64. The excess of 80.47 / 91.05 shared errors indicates that some cues remained difficult across trajectories even after conditioning on these marginal counts. Shared mask geometry and correlated failures limit interpretation of this descriptive reference.

Root 03 had 20 anchor associations scoring at least 58/64 and 18 under projection: IDs 6, 13, 14, 20, 25 crossed up and 3, 11, 19, 23, 27, 30, 31 crossed down. Root 04 went from 17 to 18: IDs 7, 9, 10, 14, 19, 31 crossed up and 8, 12, 21, 22, 25 crossed down. On root 03 alone, target 20 rose from 47 to 60 by repairing 13 cues with no losses. These successes and failures coexist in the same paired evaluation. [All 64 association rows](gcap-opt-r2-a/aligned-tables.md) · [root 03 detailed joint counts](gcap-opt-r2-a/archive/R2-A-GATE-projection-24112403/paired.json) · [root 04 detailed joint counts](gcap-opt-r2-a/archive/R2-A-GATE-projection-24112404/paired.json)

![Net recall changes per association, ordered by the anchor's validation difficulty](gcap-opt-r2-a/aligned-repairs.png)

The shaded columns mark the eight targets designated hard using the anchor. Their improvements can reflect selection of anchor-specific deficiencies. The candidate-ranked mirror and the full-bank repair/loss totals substantially constrain a claim about preferential rescue of hard memories.

## Intervention and optimization adequacy

The input, objective, memory and readout contracts remained as frozen. The optimizer decomposed ordinary full-target BCE into its additive visible and missing-coordinate gradient vectors, normalized by all 512 logits. It projected the visible vector perpendicular to the missing vector only on negative inner products, restored the unmodified data-gradient norm, and retained the ordinary direction whenever the proposal failed an acute-angle check against the unmodified data or regularized gradient. Both methods then clipped and applied the original Adam .01 update. The same 38,400 records appeared in the same order under both GATE policies for each root. The regularizer was added once. Initial tensors, fixed projection, minibatches, compute horizon, validation queries and selection opportunities are paired. Projection explicitly favors missing coordinates during training. Static reweighting and generic shifts in Adam's moments remain competing explanations for changes in individual associations.

GATE accepted 54/1,200 and 57/1,200 rotations versus the declared 60-update floor. All proposals on these GATE fits passed the directional veto, with zero degenerate proposals. Among accepted rotations, median pre-Adam angular changes were 0.82° / 1.88°, with maxima 16.95° / 27.28°. Actual post-Adam displacement had nonpositive alignment with the current regularized gradient on 44 / 23 updates and with the missing-coordinate gradient on 52 / 28. The pre-Adam veto never guaranteed descent after adaptive preconditioning. Of the accepted steps, 0 / 2 had nonpositive regularized alignment and 1 / 3 had nonpositive missing-gradient alignment. Full per-update traces supply norms, cosines, step magnitudes, and realized dot products. [Root 03 raw gradients](gcap-opt-r2-a/archive/R2-A-GATE-projection-24112403/gradient-traces.npz) · [root 04 raw gradients](gcap-opt-r2-a/archive/R2-A-GATE-projection-24112404/gradient-traces.npz)

Yu et al. report benefits from projecting opposing gradients in multi-task experiments. The present test splits one supervised erasure objective and uses a one-sided norm-matched, vetoed rule. Its two banks give an informative negative for this particular correction. They cannot identify whether an architecture limit, the ordinary finite training horizon, or a different training objective is the more important obstacle. Better recall in the hard set alone would misleadingly suggest useful rescue. [Yu et al., NeurIPS 2020](https://arxiv.org/abs/2001.06782)

![Full validation histories for all six model families](gcap-opt-r2-a/validation-curves.png)

## Controls, scope and cost

Under projection, FLAT qualified only on root 03 and RNN2 only on root 04. MOD and RNN qualified on neither. FF attained 99.023% / 99.219% exact recall with 95.312% / 96.875% worst-target recall and passed both. BANK scored 100% on both. The six contemporary candidate families are full absolute comparators. Only GATE had matched fixed-policy anchors; an effect of the optimizer on other families cannot be inferred from these data. [All four guards by model and root](gcap-opt-r2-a/root-tables.md)

| Method | Trainable parameters | Retained state scalars | Deployment tensor upper bytes |
|---|---:|---:|---:|
| GATE / MOD | 1,584 | 64 | 59,008 |
| FLAT | 1,584 | 32 | 58,752 |
| RNN | 1,584 | 32 | 25,216 |
| RNN2 | 5,200 | 64 | 57,472 |
| FF | 5,059 | 0 | 53,336 |
| BANK | 0 | 0 | 13,568 |

BANK stores its 32 familiar targets in 4,096 float64 tensor bytes (64-byte packed-pattern lower bound). The FF achieves the tested load with 82 hidden units, 32/82 = .390 associations per hidden unit, and 32/53,336 per deployment byte. GATE's 32 paired neurons and 64 retained scalars do not yield a newly qualifying load at M=32. RNN matches its trainable parameter count, and RNN2 matches its state scalar count. Projection adds training work and no persistent inference tensors.

The transient reset, complete supervised targets, well-separated 16-bit bank, exact four-bit erasures and fixed QR projections are supplied. There are no actions and no online acquisition. Persistence resides in learned weights; evaluation performs no writes. GATE's clean recall was 100% under projection, but cue-switch recall was 0.049% / 0%, with blind continuation at 79.00% / 72.95%. Its mean final gates were .9997 / .9913. All energy and no-write checks passed. These tests characterize reset recall after offline fitting. They leave identity discovery, ongoing switching, structural reorganization, action-conditioned learning and play untested. The result bears on the north star by showing why a partial-evidence memory must be evaluated across all familiar associations before treating improved recovery of selected memories as useful organization.

## Execution and reproducibility

Both independent scientific roots (24112403/24112404) were fresh, with named bank, mask, presentation, initialization and common-projection seed records per trial. No screen cue selected a checkpoint or an optimizer. The training corpus had 1,056 distinct records per bank (32 targets, each with 32 practice corruptions and one clean cue). Each scientific and repeat fit saw all 1,056. Training replay is not additional independent acquisition. Source commit `7c31efe4cd607567074a723ff5facfe963aeedd7`, SHA-256 fingerprint `d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8`. CPU float64, deterministic Torch, one interop/compute/BLAS thread, exact software versions and hashes are archived. [Source snapshot and environment](gcap-opt-r2-a/archive/source.json) · [complete inventory, phase status and resource costs](gcap-opt-r2-a/archive/ledger.json)

A executed 12 scientific candidate fits, two shared fixed-policy GATE fits, one independent 50-update GATE fixture (root 24112493), one 1,200-update GATE exact repeat (root 24112403) and two no-fit BANK evaluations. The common anchors give each track one fit charge. The 16 physical attempts on A consequently cost 15 charged slots. A and B share the same anchor/lookup evidence and bank roots. All 18 trials completed with zero failures, restarts, exclusions or stopped rows. The fixture visited 809 distinct original records in 1,600 presentations. Across all A physical fits there were 18,050 updates and 577,600 presentations. The exact repeat reproduced selected weights, all validation points, full paired outcomes, slot streams, gradient traces and prediction arrays. No scientific deviation occurred.

The fixed corpus's materialized float64 inputs/targets and int64 identity/mask arrays use 287,232 training bytes and 278,528 validation bytes per fit. The bank uses another 4,096 bytes. Each full fit holds the two 38,400-slot int64 arrays (614,400 bytes total; 25,600 in the fixture), plus the transient Python exposure sets and summaries. Projection computes two component gradients via two reverse traversals of the same forward pass. Explicit dense vectors include erased, visible, old parameter vector, regularizer, proposal, original data gradient and regularized gradient. Seven such float64 vectors use 88,704 bytes at GATE's 1,584 trainable scalars before temporary arithmetic, per-parameter gradients, and autograd buffers. The usual gradient and Adam moments cost another 38,016 bytes for GATE. Allocations can alias and have different lifetimes; process-tree RSS is the observed aggregate. Exact tensor counts and per-trial traces allow comparison across families. GATE training-loop CPU times under anchor versus projection were 3.87 → 4.97 s and 3.91 → 4.88 s. Across all jobs the model estimates give 14.52 billion base training-forward MACs plus 4,646,400 counted GATE energy evaluations at 2,048 MACs each. Estimated MAC totals exclude backward passes, scalar functions, validation and optimizer arithmetic.

| Measured job | CPU seconds | Execution wall seconds | Peak RSS bytes |
|---|---:|---:|---:|
| Engineering invariants, zero fits | 0.80 | 0.87 | 229,081,088 |
| Supervised A fixture | 2.085 | 3.079 | 338,739,200 |
| Supervised A screen, anchors and repeat | 52.905 | 52.373 | 343,801,856 |
| Two postprocessing passes, zero fits | 1.47 | 1.50 | 100,253,696 |

One-second process-tree sampling may miss short peaks; concurrent-job timing is not uncontended latency. The raw archive contains 149 files and 24,663,663 bytes. The zero-fit analysis regenerated each bank and its screen masks independently in NumPy, reproduced the archived four primary metrics for every scored prediction set, checked the visible/missing bit-error partitions, verified earliest-minimum validation selection, and recomputed all source and trial hashes. The second pass added the aligned-repair figure/table. Numerical entry point was `python -m soam.capacity.opt_r2_a fixture|screen --output reports/gcap-opt-r2-a/archive` under the released thread environment. Postprocessing uses `python reports/gcap-opt-r2-a/analyze.py`. [Analysis](gcap-opt-r2-a/analyze.py) · [analysis resource receipts](gcap-opt-r2-a/analysis-receipt.txt) · [raw archive hashes](gcap-opt-r2-a/archive-sha256.json)

## Publication candidate

A public figure could show how both banks gained exact recalls in their prespecified difficult subsets while losing more elsewhere, with the opposite sign under a candidate-defined hard subset. Include the independent mask alignments, two-root limits, overlapping error sets, small number of actual gradient rotations, qualifying FF/BANK comparisons and costs. Before publication, independently check the signs and denominators of the selected subset, its complement and the mirror from raw predictions and validation ranks. The bounded result concerns retrieval of familiar supplied associations. It does not establish a capacity ceiling or a general failure of gradient surgery. No public release is authorized.
