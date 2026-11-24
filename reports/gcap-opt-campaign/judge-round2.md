# Final adjudication · Hard-association repair and error exchange

**Close the campaign.** Both final-round executions were valid. Each policy repaired previously missed cues, and each failed the prespecified two-bank rule for advancing GATE at 32 associations. B supplies stronger evidence for its predicted hard-association response. Neither policy qualifies GATE for usable reset recall. Across both rounds, FF and explicit BANK met the complete usability criteria on all four fresh banks under the policies evaluated. The maximum capacity of an adequately optimized GATE remains unknown. [Frozen final-round rules](frozen-round2-protocol.md) · [First-round judgment](judge-round1.md)

## A · Gradient projection

**Informative negative for the declared policy and mechanism signature.** Projection changed exact recall by −4 and −11 of 2,048 queries against the fresh fixed-policy anchors. The practical threshold was at least +41 on each bank. Selected validation BCE and overall BER worsened on both. The minimum association score moved from 44 to 43 and from 45 to 40 correct out of 64. Both candidates failed the 58/64 minimum. Anchor-defined hard targets had ample repair opportunities. Their improvement coexisted with larger losses elsewhere.

| A, projection versus anchor | Root 24112403 | Root 24112404 |
| --- | ---: | ---: |
| All targets, repairs / losses | 108 / 112 | 103 / 114 |
| Anchor's hard eight, repairs / losses (net) | 65 / 16 (+49) | 47 / 27 (+20) |
| Other 24, repairs / losses (net) | 43 / 96 (−53) | 56 / 87 (−31) |
| Candidate's hard eight, repairs / losses (net) | 21 / 51 (−30) | 9 / 63 (−54) |
| Hard-set missing-only net repairs | +18 | +7 |
| Whole-bank erased-bit errors, anchor → candidate | 323 → 346 | 307 → 352 |
| Accepted rotations out of 1,200 | 54 | 57 |

The raw traces show 54 and 57 negative component-gradient dot products. Each resulted in an accepted rotation, below the frozen minimum of 60 per root. Median accepted angles were 0.82° and 1.88°. The actual Adam displacement had nonpositive alignment with the regularized descent direction on 44 and 23 updates. Of the eight designated hard targets, 7 and 5 improved. Their 44 and 45 anchor missing-only failures supplied enough opportunity to test the +16 net missing-only repair prediction. Only the first bank met it. Whole-bank erased-bit errors increased on both. [Replayed groups and raw-trace checks](judge-r2-replay.json)

**Attribution and fair comparison.** Even on nonconflicting steps, the candidate constructs its data direction from two differentiated component sums. The anchor differentiates a single full-BCE reduction. The ordinary directions are mathematically equivalent on those steps, while floating-point trajectories can diverge before or between projections. The complete-policy contrast is valid. Attribution of all score changes to the accepted rotations is unsupported. Prioritization of missing-coordinate gradients and a change in Adam's moments are both plausible contributors. The directional veto operates before Adam. The fresh GATE pairs shared initial tensors and every ordered training record.

Under projection, FF qualified on both banks, FLAT on the first and RNN2 on the second. BANK was exact on both. FF uses more trainable parameters than GATE and fewer declared deployment bytes. A archived gradient traces, extra differentiation costs, weights and checkpoint histories. The projected GATE training loops each took about one CPU second longer than their anchors. A executed 16 fits plus two no-fit BANK evaluations. Sharing the two anchor fits yields 15 charged fits. Fixture and screen supervisors recorded 54.990 CPU seconds and 55.452 summed wall seconds. The deterministic repeat demonstrates reproducibility for its recorded root. [A fixture](R2-A-fixture-job.json) · [A screen](R2-A-screen-job.json)

## B · Balanced replay

**Supported change in minibatch composition and anchor-ranked hard-target counts. Informative negative for the joint rule.** I independently reconstructed B's ordering from the original sampled positions. Each of the 24 consecutive 50-update blocks preserved its exact original multiset, including duplicate records. Mean distinct targets per minibatch rose from 20.40 to 30.255 on the first root and 20.42 to 30.148 on the second. The longest target-omission streak also rose, from 11 to 18 and from 8 to 23 updates. Greater average target coverage coexisted with longer gaps for individual targets. Each fit received 38,400 presentations.

| B, balanced replay versus anchor | Root 24112403 | Root 24112404 |
| --- | ---: | ---: |
| All targets, repairs / losses (net) | 142 / 138 (+4) | 170 / 114 (+56) |
| Anchor's hard eight, repairs / losses (net) | 72 / 26 (+46) | 65 / 11 (+54) |
| Other 24, repairs / losses (net) | 70 / 112 (−42) | 105 / 103 (+2) |
| Candidate's hard eight, repairs / losses (net) | 32 / 73 (−41) | 38 / 48 (−10) |
| Hard targets with positive change, of eight | 6 | 8 |
| Whole-bank erased-bit errors, anchor → candidate | 323 → 291 | 307 → 237 |

All eight designated targets supplied repair opportunities on each bank, with 103 and 91 available anchor errors. B met its six-positive-target and +16 hard-group net criteria on both. On the second root it also met the common practical rule, including the worst-association guard at its permitted decline of one cue. The first bank gained just four exact answers, selected BCE worsened from .042126 to .048541, and its minimum fell by six cues, from 44 to 38. Only BER passed the first bank's common comparison. Neither GATE candidate qualified. [Replayed counts, rankings and exposure](judge-r2-replay.json)

**Attribution and fair comparison.** Hard targets were specific to the fitted anchor on each bank. Ranking used disjoint validation masks and the prospective ascending-ID tie break. The candidate-ranked reversal shows why disjoint mask sets alone cannot make difficulty independent of the model used to select targets. B changes target composition, gradient order and Adam history together. The verified exposure and behavioral results leave their unique causal contributions unresolved.

Under balanced replay, FF and BANK qualified on both banks and RNN2 on the second. FLAT missed the worst-target guard on both despite exact recall above 96%. These are competent comparisons at matched update and exposure opportunity with disclosed parameter, state and memory differences. B executed 14 fits and used one shared-anchor credit, totaling 15 charged fits. Fixture and screen supervisors recorded 35.924 CPU seconds and 36.976 summed wall seconds. A physically executed more shared work, and screen jobs ran concurrently, so these timings cannot establish optimizer latency. B archived both slot arrays, counts, selected weights and predictions, and reproduced its first GATE fit deterministically. [B fixture](R2-B-fixture-job.json) · [B screen](R2-B-screen-job.json)

## Comparative conclusion

B recovered 8 and 67 more whole targets than A on the same two banks. B also improved BER on both and met its hard-set count prediction on both. These observations distinguish the two developmental outcomes. They do not justify a preferred gated optimizer for deployment. B missed the practical signal and lost six correct responses at its worst target on the first bank. Only GATE had a fresh fixed-policy anchor. The other five neural families support absolute qualification and direct between-policy comparisons in this round. Fixed-policy treatment effects were unmeasured for those families.

For both candidates on both banks, the anchor-ranked hard subset had positive net repairs and the candidate-ranked hard subset had negative net repairs. Some exact cues also stayed wrong across policies. A had 107 and 122 joint errors, compared with per-association marginal-conditioned references of 26.53 and 30.95. B had 73 and 55 against 28.98 and 18.97. Thus persistent difficulty and movement of errors coexist. The references are descriptive. Correlated masks, shared roots and one paired training realization per bank preclude assigning population variance to geometry, optimization or architecture. None of the six GATE histories reached the inherited plateau. Training adequacy, capacity saturation and a gated advantage all remain unresolved.

A publication candidate is B's first-bank count. The eight prespecified hard targets saw 72 repairs and 26 losses, while the other 24 saw 70 repairs and 112 losses. The bank gained four exact responses against a margin of 41. The second bank gained 56, and both candidate-ranked subsets had negative nets. Publishing those counts together would show how reporting one fitted model's weak subset can conceal error displacement even when evaluation uses separate masks. Include the two-root limit, supplied targets and qualifying controls. Publication remains an owner decision.

## Next decision for the owner

**End optimizer competition on this reset-recall benchmark.** If the owner wants a new competition, I recommend asking whether retaining a learned state across an executed observation-gathering action improves identification or prediction when the current observation alone is ambiguous. This asks what useful capability recurrence could add beyond the successful reset-time alternatives. A future brief should give competitors comparable action/observation histories and training opportunities, include a competent conventional recurrent model and an explicit history-memory reference, and require an advantage attributable to informative history on fresh cases. Continued adjustment of reset recall has low decision value without a new discriminating claim.

That question changes the task and requires renewed owner authorization. No trial, protocol implementation or integration follows from this judgment. The current models learned offline from supplied bipolar targets, supervised replay, a fixed projection and synthetic erasures. No agent executed an action, acquired new objects, reorganized structure or learned play. Historical GCAP-D1 and the first adjudication stand. The campaign ends at two rounds, four branch experiments and 179 fit attempts, leaving all 20 reserved verification fits and one unreserved fit unused. [Campaign scope](frozen-round2-protocol.md)

## Independent verification and custody

The clean A/B locks were `c813896008cd6dedb0b6998fc44b97245b1bf6a3` and `269022f4d4673117701fda74cdee83cc8f3a31eb`. Scientific generating commits were `7c31efe4cd607567074a723ff5facfe963aeedd7` and `680a82bbb42b9e5cbcc41aa74f17410b5a3bbb8b`. All archived source hashes and indexed trial artifacts verified against the matching scientific roster, fingerprint `d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8`. The complete configurations matched except for the separate fixture roots, unused by scientific trials. The scientific anchor uses the same effective initial tensors, data, fixed objective, horizon, selection and scorer wherever referenced. Both inventories were complete and their exact-repeat checks passed. The frozen protocol hash matches the prospective release. [Fixture release](release-r2-fixtures.json) · [Screen release](release-r2-screen.json)

I regenerated targets and per-target practice, validation and screen masks independently of the researchers' postprocessing, checked split separation and reconstructed the source presentation stream. From all 26 scientific selected neural weight sets, I reproduced each full primary prediction array exactly. I checked every selected validation correctness vector, the four guards, and both BANK references. I aligned all root, target and mask IDs, derived both rankings and counted repair opportunities, transitions, missing-only failures, threshold crossings and jointly wrong cues. I checked the logged A rotation flags and angles and independently generated B's complete training schedule. This read-only replay uses the locked model equations and weights. It adds no empirical root. No clarification or new fitting was needed. [Verifier](judge-r2-verify.py) · [Machine-readable results](judge-r2-replay.json)

The command ran from the main worktree with sibling locked checkouts.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../soam-gcap-opt-a OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python reports/gcap-opt-campaign/judge-r2-verify.py
```

Verifier SHA-256 is `ddd12dabbc2e2de03bf6625779004663409e36dd9f9a73e6e9cc461f81ffd691`. CPU/float64 single-thread verification consumed zero fits, 2.08 user plus 0.16 system CPU seconds, 2.25 elapsed seconds and 312,786,944 bytes peak RSS, with no child workloads. These costs cover the numerical verification command. [Timing receipt](judge-r2-resources.txt)
