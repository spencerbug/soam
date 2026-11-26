# SOAM-131 · Retaining two candidate cues after an ambiguous glimpse

## 1. Question and result

**Retaining two inferred cue states reduced exact feature reconstruction on all four banks when the second glimpse resolved the ambiguity.** Restarting the same two-lane computation from the observed union scored 142, 169, 132 and 135 correct feature vectors per 256. Retaining the lanes scored 141, 152, 124 and 134. The paired difference was −27/1,024 across these four banks. The sensory lookup reconstructed all 1,024 resolving feature vectors through the same recurrent feature stage. No architectural advance follows for the tested carry rule. [Frozen protocol](../../docs/PASSIVE_BRANCH_COMPLETION.md) · [Sealed comparisons](paired.json)

## 2. Method and deviations

An ambiguous 10-group observation hid the differences between two acquired categorical keys. A later, disjoint two-group observation either distinguished them or left them identical. Both policies generated two ordinary cue hypotheses at the first glimpse, supplied their actual feature reconstructions and had access to both observations at the second glimpse. Both recomputed the same two seeds, clamped observed groups, swept each cue twice and ran each lane through four feature updates in both observed contexts. Retention could preserve guesses on three free groups. Restart left them empty before the new sweeps. Both policies scored their updated lanes by withholding the two later groups and comparing support for the observed symbols. Ties mixed the two terminal feature vectors. This score measures consistency after assimilation.

The feature stage received the cue projection and ran from zero with learned recurrent coupling. Neither feature truth nor feature feedback entered the cue hypotheses. No scientific method changes or outcome-based exclusions occurred. The raw and lookup controls evaluate the same data and feature stage. Separate physical executions of identical twin prefixes provided a bitwise collision check. [Independent proposal](proposal.md) · [Reviewed method](reconciliation.md) · [Execution and graph format](execution.md)

## 3. Inventory

The shared materializer built the cue matrix, projection, two context couplings and packed cue library for one fixture and four scientific roots, 25 builds total. G1 and all controls ran once per bank. Both matched read-only arms completed on all five banks, one fixture job and one four-bank job per arm. The registered A analysis read sealed arrays once, with zero builds and zero model calls. No job failed or restarted. The fixture contributes no scientific outcomes. Root and mask identities, attempted work and receipts are retained. [Job inventory](../passive-branch-campaign/jobs/) · [A raw manifest](raw-manifest.json)

## 4. Outcomes and guardrails

Every stratum contains 256 decisions per bank and 4,096 feature bits. Repairs and losses compare exact entire 16-bit outputs. Worst member is the minimum net change across 16 resolving decisions per member.

| Resolving bank | Restart → retain exact | Repairs / losses | Available restart errors | Restart → retain bit errors | Worst member net | Retain accepted / accepted wrong |
|---|---:|---:|---:|---:|---:|---:|
| 01 | 142 → 141 | 1 / 2 | 114 | 460 → 485 | −2 | 119 / 10 |
| 02 | 169 → 152 | 4 / 21 | 87 | 390 → 488 | −8 | 119 / 12 |
| 03 | 132 → 124 | 2 / 10 | 124 | 470 → 507 | −4 | 79 / 4 |
| 04 | 135 → 134 | 12 / 13 | 121 | 488 → 475 | −4 | 125 / 10 |

No bank reached +13 or even positive net. Bank 04 alone passed the bit-error guard and no bank passed the maximum one lost response per member. Every bank passed the retained resolving accepted-wrong limit of 12/256. With thresholds of 231/256 accepted and at most 12/256 ambiguous accepted wrong, every bank failed both remaining practical guards. The conditional resolving error rates among accepted outputs were 10/119, 12/119, 4/79 and 10/125, and unconditional accepted-wrong counts have denominator 256. The clean ceiling was 32/32 on every bank. Full per-member/context paired changes, both arms’ integer guard data and complete per-bit errors are retained. [Paired outcomes](paired.json) · [Raw retained bank scores](raw/PB1-A-D/)

| Endpoint, bank order 01–04 | Exact | Accepted | Accepted wrong |
|---|---|---|---|
| G1 two-lane, shared | 82, 75, 59, 73 | 138, 104, 28, 106 | 69, 52, 14, 53 |
| G1 raw | 5, 3, 3, 9 | 2, 2, 0, 4 | 2, 2, 0, 3 |
| G1 compatible lookup | 8, 0, 0, 0 | 0 on all | 0 on all |
| G2 resolving raw union | 54, 60, 65, 58 | 1, 8, 5, 12 | 0, 2, 0, 4 |
| G2 resolving lookup | 256 on all | 256 on all | 0 on all |
| G2 resolving restart | 142, 169, 132, 135 | 120, 129, 84, 131 | 10, 4, 4, 13 |
| G2 ambiguous retain | 88, 92, 70, 86 | 168, 120, 60, 168 | 84, 60, 30, 84 |
| G2 ambiguous restart | 88, 94, 56, 88 | 168, 124, 32, 176 | 84, 62, 16, 88 |
| G2 ambiguous raw union | 8, 8, 0, 0 | 0 on all | 0 on all |
| G2 ambiguous lookup | 8, 0, 0, 0 | 0 on all | 0 on all |

Identical twins produced identical intermediate and terminal bytes for G1 and the still-ambiguous G2. Forced exact stayed below the 128/256 ceiling. Each accepted ambiguous warm reconstruction was wrong for exactly half of accepted responses across balanced twins. Their unconditional rate was 84, 60, 30, 84 per 256. The lookup abstained on all such inputs. On bank 03, retention gained 14 ambiguous forced exact responses and also added 14 confident errors as it committed more often. This ambiguity gain supplies no information about which of the two twins was present.

## 5. Independent units and precision

The independent units are the four fresh banks. Masks, contexts and twin members are paired repeated measurements. Omitting banks 01 through 04 in turn gave resolving mean net changes −8.67, −3.33, −6.33 and −8.67 per remaining bank of 256. All four signs were unfavorable, with the biggest loss on bank 02. Four draws support a negative decision under the frozen development rule. They leave the population magnitude and generality uncertain. No confirmatory interval was specified.

## 6. Recurrent trajectories and error provenance

There was no iterative acquisition optimizer, learning curve or stopping selection. The two cue sweeps and four feature updates ran in full. Before G2 the two sensory lanes coincided on 96, 88, 104 and 74 of 128 prefix rows. Either lane contained the exact acquired cue on only 34, 35, 3 and 34. After resolving G2 the retained lanes coincided on 118, 118, 120 and 103 rows. Either retained lane then contained the exact cue on 41, 50, 24 and 45 rows, compared with 40, 59, 26 and 47 for restart. The exact sensory cue is sufficient for correct features here, although some distorted cues still yield all correct feature signs. Final feature outputs were equal element-by-element between policies on 250, 228, 242 and 222 of the 256 resolving decisions (numerical equality tested with ==). [Trajectory breakdown](paired.json)

In resolving decisions, warm feature update 1→4 repaired/lost 17/0, 8/6, 9/1 and 2/6. Restart repaired/lost 18/0, 9/6, 9/1 and 1/6. Accordingly the genuine downstream recurrence sometimes repaired entire feature outputs and sometimes damaged them. Under retention, every one of the 10, 12, 4 and 10 confident resolving errors had two incorrect terminal cues and two incorrect terminal lane-feature outputs. No correctly reconstructed feature vector was discarded in these resolving errors. In ambiguous errors a correct lane was discarded 10, 18, 0 and 18 times. Categories overlap. On bank 02, 20 of the 21 exact responses lost to retention had a correct terminal cue only under restart. Two of the four repairs had a correct cue only under retention. These comparisons identify helpful and harmful carry under identical observed evidence and budgets. They cannot isolate the causal importance of one hidden coordinate. [All classes and paired cases](paired.json)

**One actual confident error.** On bank 01 resolving row 99, member 6, mask 3, context 1, the G1 pivot was group 9. Its seeds were symbols 1 and 3 (symbols and groups in this example are zero-indexed). Both G1 lanes reached the same incorrect cue. Both already agreed with the arriving group/symbol pairs (4,3) and (12,2). At G2 the observed union clamped those groups. A new pivot at group 3 seeded symbols 3 and 0. The second lane changed to symbol 3 during sweep 1 and both terminal cues were again identical and incorrect. With both late groups withheld from the consistency calculation, both support scores equaled 1.375. The tie mixed the two actual responses equally. Neither lane supplied the exact features.

For wrong bit 1, both lane drives were −1.39989 and the recorded successive feature fields were −2.79977, −3.15673, −3.13810 and −3.13583. Its actual states were 0, −0.99263, −0.99638, −0.99625, −0.99623, while truth was positive. The output's smallest absolute coordinate was 0.54738, so it committed with bits 1, 3, 4, 9 and 15 wrong. Restart also missed this row and compatible lookup was exact. Both saved choices failed, so selecting the other recorded lane could not repair this answer. The ID is `PB1-bank01:q99:c1:error`. Follow its parents through `G2.decision`, `G2.feature_mix`, both `G2.l.f4` paths, `G2.weights`, support, cue sweeps, and the warm G1 terminal parents at prefix 51. All observed and inferred values, including both lanes, can be reached from the index. [Worked values](paired.json) · [G2 error index](raw/PB1-A-D/PB1-bank01/errors.json) · [G1 error index](raw/PB1-A-D/PB1-bank01/first-errors.json) · [Actual DAG](raw/PB1-A-D/dag.json) · [Traversal instructions](execution.md)

## 7. Exposure, memory, work and timing

Each scientific bank acquired 16 clean keys and their two observed-context target vectors. Fresh passive masks were evaluated on those familiar keys. Geometry, context, pairing distribution, clamping, seeds, mixture convention and threshold were supplied. The learned structures were fixed throughout inference. There were no actions, online learning, navigation or learned sensing. Per bank W used 32,768 bytes, D 16,384, both R matrices 4,096 and packed lookup keys another 64. The retained arm carried two float64 64-coordinate states, 1,024 bytes per active episode. Restart could drop those inferred states. Both allocated two temporary final states and computed both features even when one was rejected.

Per bank, shared G1 took 768 pivot-group fields, 3,072 cue sweep group fields, 256 D products and 2,048 context-specific feature updates. Each G2 policy took 1,024 pivot fields, 4,096 cue sweep group fields, 1,024 later-observation support fields, 512 D products and 4,096 feature updates. Raw, lookup and clean controls added 784 D products and 6,272 feature updates and 384 full lookup scans. Energy audits, initialization, carries/resets, checked clamping, support comparisons and trace writes also consumed resources. The complete G1 happened once physically and is credited equally. Timings include instrumentation and process startup.

| A job | CPU seconds | Wall seconds | Peak sampled tree bytes |
|---|---:|---:|---:|
| Read-only fixture | 1.285295 | 2.067396 | 308,690,944 |
| Four-bank read-only science | 1.559933 | 2.070730 | 308,445,184 |
| Read-only paired arithmetic | 0.105770 | 1.029831 | 23,805,952 |

The shared fixture and scientific materialization used 1.256231 and 1.523006 CPU seconds respectively. Parallel-arm wall time is recorded separately by the supervisor. The complete A raw fixture and scientific archive has 34 files and 1,139,534 bytes. The two peer raw archives and shared data retain their own receipts. [A manifest](raw-manifest.json) · [Supervisor receipts](../passive-branch-campaign/jobs/)

## 8. Reproducibility

Numerical source commit `fc15b2a4aaec39b5a9473772b6c8361f0fea5ae5`, full roster fingerprint `264910dceace22b4294a1635a7ce03d30302648360249440bd983f983cb94b7d`. The read-only analysis was committed at `1f8c5a5` before execution. Parent releases fixed symbolic PB1-fixture and PB1-bank01–04. Each shared receipt includes exact nested seed inputs, array and file hashes. The analysis checked both raw terminal hashes against the sealed producing job, checked shared receipt equality and reproduced the score counts for both arms from saved predictions. All feature and cue operations used CPU float64, single-thread BLAS/Torch, NumPy 2.5.4, Torch 2.14.1 and Python 3.12.13. Persistent parameters were hashed before and after inference. Cold final outputs were hashed before its reader opened evaluator or inferred prefix arrays. No reruns. [Science receipt](raw/PB1-A-D/job.json) · [Fixture receipt](raw/PB1-A-F/job.json) · [Analysis source](analyze.py) · [Shared banks](../passive-branch-campaign/shared/)

## 9. Strongest alternative

The second observation exposed a distinguishing acquired symbol. Exact compatible-key lookup could therefore identify a unique allowed cue in every resolving trial. Its perfect results depended on storing the supplied key library and on the noiseless, in-library benchmark. Restart had 87–124 errors available to repair per bank, so its comparison had room for retention gains. The local top-two pivot and energy updates often collapsed the alternatives to the same sensory code. On a history with actual two-way ambiguity, duplicate candidates can yield a highly committed but wrong feature readout. This does not distinguish poor candidate generation from all possible ways of preserving uncertainty. Both tested arms already used two temporary lanes. The study isolates the value of carrying their inferred cues across observations.

## 10. Decision and publication candidate

Use the lookup as the operational comparator for this task. Where this particular two-lane recurrent pipeline is required, the four-bank development result favors restarting from the observations. Standalone causal evidence for an alternative initialization, diversity objective or confidence calibration would require a separately authorized study.

**Publication candidate.** The evidence separates the value of new information from the value of carrying prior inferences. A resolving passive glimpse improved recurrent reconstruction substantially over G1, yet carrying the prior cues lost 27 additional exact outputs relative to matched restart across four banks. An auditable path shows two apparently different seeds converging to the same confident error even after an informative observation. This is a bounded finding about one ordinary two-lane rule and noiseless acquired twins. Before publication, verify an independently chosen raw trace and the matched-work totals against the immutable archives, and preserve the simpler exact-lookup comparison and bank-level uncertainty. No publication action was taken.
