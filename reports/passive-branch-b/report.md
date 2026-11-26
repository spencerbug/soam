# SOAM-132 · Restarting from two passive observations

Restarting the cue search after the second glimpse reconstructed more complete 16-bit feature vectors than retaining two earlier candidates on each of four fresh banks. Restart recovered 142, 169, 132 and 135 of 256 identifiable targets. Retention recovered 141, 152, 124 and 134. Neither recurrent policy met the practical confidence guards. On the same inputs, a compatible-key lookup followed by the same recurrent feature receiver recovered and accepted all 256 identifiable targets in every bank and abstained throughout the ambiguous condition. [Bank evidence](analysis/evidence.json)

## 1. Decision and frozen hypothesis

Could earlier inferred cues help reconstruct features after new evidence identifies the item? B's alternative was that a fresh two-lane search from the full observation would use the evidence at least as well. Both policies made two guesses and spent the same budget updating and evaluating both. The measured intervention was the carryover of inferred sensory states. A useful retention benefit required at least 13 more exact reconstructions on three banks and a positive change on the fourth, with bit-error and individual-member guards. Practical use also required at least 231 accepted resolving responses and at most 12 confident errors per 256 in each final condition, on every bank. [Independent proposal](proposal.md) · [Reviewed design](reviewed-design.md) · [Frozen decision](../../docs/PASSIVE_BRANCH_COMPLETION.md)

## 2. Paired task and acquired structures

One engineering fixture and four fresh development banks each contained eight pairs of twin sensory cues. Each cue had 16 categorical groups with four possible symbols, and each had a 16-bit bipolar feature target for each of two observable contexts. Each bank supplied 16 complete keys and 32 clean cue/context/feature associations. A shared coordinate frame, balanced families and contexts, eight mask schedules, scoring rules, and passive glimpse timing were supplied. The first glimpse exposed ten groups shared by the twins. The second exposed two disjoint groups. In the resolving condition one identified the twin. In the ambiguous condition the history and context were byte-identical across twins with different targets.

Five structures were acquired per bank: the symmetric sensory co-occurrence matrix W, clean cue-to-feature map D, one symmetric feature recurrence R per context and the 16-key packed library. There was one physical acquisition for both treatments. Frozen parameters were read during inference. The evaluator joined the complete cue and target only after prediction. The fixture provided engineering evidence and contributes no observations to the scientific outcomes. [Source and acquisition](../../soam/passive_branch_common.py) · [Shared corpus and receipts](../passive-branch-campaign/shared)

## 3. Matched inference and controls

At glimpse one, each lane seeded one symbol at the unobserved group with smallest top-two field margin. The lanes used different seeds and opposite coordinate orders, then took two complete recurrent sweeps each. At glimpse two, both policies clamped the same observed union and reseeded one of four still-missing groups. Restart initialized the other three as unassigned. Retention initialized them from each lane's first terminal cue. The initial values differed on at least one such group on **all 128 resolving sensory rows in each bank**. Thus the manipulation survived the common clamp and reseed.

For selection, each lane had to support the two newly seen groups using the fields calculated with both of those groups omitted. The winning lane received full weight, or both received half in an exact tie. This consistency check still depends on the episode that produced the lanes. Each lane independently drove D and four synchronous 16-coordinate updates from zero, using the observed context's R. The final output mixed the two feature vectors using the cue-stage weights. Its confidence criterion was minimum absolute coordinate at least 0.5. Both rejected and tied trajectories were computed. Raw-observation and exact-compatible-key controls passed their sensory vectors through that same receiver, including tie-preserving averages of compatible keys. [Lane scheduling and selection](../../soam/passive_branch_lanes.py) · [Cold entry point](../../soam/passive_branch_restart.py)

## 4. Exact reconstruction and paired guardrails

Each row below covers 256 resolving decisions or 4,096 feature bits per bank. Changes are retention relative to restart. Member deltas are over 16 decisions per member. The eight lexical masks and both contexts share cues and fitted parameters.

|Resolving outcome|Bank 01|Bank 02|Bank 03|Bank 04|
|---|---:|---:|---:|---:|
|Raw exact|54|60|65|58|
|Restart exact|142|169|132|135|
|Retained exact|141|152|124|134|
|Compatible-key exact|256|256|256|256|
|Retained repairs / losses|1 / 2|4 / 21|2 / 10|12 / 13|
|Retained minus restart exact|−1|−17|−8|−1|
|Most harmed member, retained minus restart|−2|−8|−4|−4|
|Raw wrong bits|425|375|453|471|
|Restart wrong bits|460|390|470|488|
|Retained wrong bits|485|488|507|475|
|Retained minus restart wrong bits|+25|+98|+37|−13|
|Restart accepted / accepted-wrong|120 / 10|129 / 4|84 / 4|131 / 13|
|Retained accepted / accepted-wrong|119 / 10|119 / 12|79 / 4|125 / 10|
|Raw accepted / accepted-wrong|1 / 0|8 / 2|5 / 0|12 / 4|

The exact-vector and member gates failed on all four banks, and the bit-error guard failed on the first three. Restart still left 114, 87, 124 and 121 possible exact repairs. The lookup repaired every one with zero losses, bit errors or abstentions. Against raw, restart improved complete-vector counts but increased the number of wrong bits on every bank. A single exact-vector metric would conceal the concentration of bit errors. Individual member/context exact counts and paired changes are retained in the evidence under each bank’s `policy` and `pairs`. [All scored comparisons](analysis/evidence.json)

## 5. Ambiguity, uncertainty and candidate diversity

|Outcome (256 decisions unless noted)|Bank 01|Bank 02|Bank 03|Bank 04|
|---|---:|---:|---:|---:|
|Shared first glimpse exact|82|75|59|73|
|Shared first accepted / wrong|138 / 69|104 / 52|28 / 14|106 / 53|
|Raw first exact / accepted / wrong|5 / 2 / 2|3 / 2 / 2|3 / 0 / 0|9 / 4 / 3|
|Lookup first exact / accepted|8 / 0|0 / 0|0 / 0|0 / 0|
|Ambiguous restart exact|88|94|56|88|
|Ambiguous restart accepted / wrong|168 / 84|124 / 62|32 / 16|176 / 88|
|Ambiguous retained exact|88|92|70|86|
|Ambiguous retained accepted / wrong|168 / 84|120 / 60|60 / 30|168 / 84|
|Ambiguous raw exact / accepted|8 / 0|8 / 0|0 / 0|0 / 0|
|Ambiguous lookup exact / accepted|8 / 0|0 / 0|0 / 0|0 / 0|
|First duplicate lanes, of 128|96|88|104|74|
|Any exact first cue, of 128|34|35|3|34|
|Any exact resolving cue, restart / retained, of 128|40 / 41|59 / 50|26 / 24|47 / 45|
|Duplicate restart lanes after resolution, of 128|115|107|114|111|
|Tied restart selection after resolution, of 128|117|108|115|112|

Because an identical history and context can have two incompatible complete targets, at most half the identical paired responses can be correct; a prediction can also miss both. Among accepted ambiguous responses exactly half were wrong for both recurrent policies on each bank. Each cell’s accepted-wrong count divided by 256 gives the unconditional risk and divided by the preceding accepted count gives conditional risk. These development guards are bank-specific. Four independent bank roots supply the uncertainty unit. Dropping each bank in turn leaves a mean retained minus restart resolving difference of −8.67, −3.33, −6.33 and −8.67 exact decisions per 256. This is evidence against the specified practical margin here. It gives limited precision about future banks and other branch constructions. [Per-bank counts and individual member effects](analysis/evidence.json)

## 6. Feature recurrence and learning trajectory

The same fitted receiver reconstructed 32/32 clean targets on each bank. It had genuine off-diagonal context-specific coupling. After cue selection, mixing the first-step feature states yielded 124, 166, 124 and 140 exact resolving restart outputs. Comparing those signs to the fourth-step signs showed 18/0, 9/6, 9/1 and 1/6 repairs/losses. The fixed recurrent trajectory therefore helped the exact count on three banks and hurt it on one. A feature-only read cannot recover identifying evidence absent from both observations, and this within-trajectory comparison leaves the acquisition and cue stages intact. D was fit directly from clean bindings; R and W used fixed co-occurrence rules. There is no iterative optimization or validation-selected learning curve. [First-to-fourth feature updates](analysis/evidence.json) · [Acquisition and recurrence](../../soam/passive_branch_common.py)

## 7. Actual error paths in the provenance DAG

All 10, 4, 4 and 13 confident resolving restart errors had **zero exactly correct terminal cue lanes and zero exactly correct feature lanes**. No correct feature candidate was discarded or lost to averaging among those errors. In bank 04 one resolving error had included an exact first cue. Among still-ambiguous restart errors, selection did sometimes discard an exactly correct feature lane (14 of 62 errors on bank 02 and 16 of 88 on bank 04). Knowing this from the evaluator cannot tell an ordinary receiver which twin is present. [DAG schema](raw/PB1-B-D/dag.json) · [All classified events](analysis/evidence.json)

For a resolving example, follow bank 01, row 99, context 1, member 6, mask 3. At prefix 51 the lanes seeded group 9 with different symbols. Both predicted the two later observations at groups 4 and 12, although neither predicted the entire clean cue. Restart used only the recorded observations. Its two initial states seeded group 3 with categories 3 and 0. After two sweeps the first lane had wrong symbols at groups 3, 5 and 9; the second at group 3 alone. Their support scores were 1.375 and 1.0625. The selected first lane had five wrong feature bits at every feature update; the rejected lane went from two wrong bits to one. The selected output exceeded the confidence threshold with minimum magnitude 0.54738, despite errors at bits 1, 3, 4, 9 and 15. Selection preferred the worse of two erroneous complete predictions. This is a trace of actual operations, not a label-accessible correction rule. [Bank 01 events](raw/PB1-B-D/PB1-bank01/errors.json) · [Actual trajectories](raw/PB1-B-D/PB1-bank01/terminal.npz)

In still-ambiguous bank 01, row 88, context 0, member 5, both lanes converged and tied at 1.46875. Both had 11 wrong bits throughout the feature recurrence. Their equal-weight output reached a minimum magnitude of 0.96864. Its twin’s row 24 supplied the same evidence. The raw files index each confident mistake and link its observed groups, prior state, seeds, overwrites, scores, feature trajectory, weights and output before the separate evaluator leaf. [Shared first DAG](../passive-branch-campaign/shared/PB1-bank01/shared-dag.json) · [First-glimpse error index](raw/PB1-B-D/PB1-bank01/first-errors.json)

## 8. Actual compute, memory and resources

Per bank, the shared 128 first sensory reads charged 768 four-symbol pivot fields, 3,072 cue-update fields, 256 dense D projections and 2,048 feature-vector updates. Raw, lookup and clean controls added 784 projections, 6,272 feature updates and 384 full 16-key scans. Each final policy performed 256 sensory reads, 1,024 pivot fields, 4,096 cue-update fields, 1,024 selection fields, 512 dense D projections and 4,096 context-specific 16-coordinate feature updates, including all losers and unchanged coordinates. On the resolving half alone, 936, 922, 923 and 935 restart visits changed state out of 2,048 versus 196, 214, 188 and 216 for retention. Matched scheduled work thus led to different trajectories. [Recorded counts](raw/PB1-B-D/job.json) · [Execution contract](execution.md)

W uses 32,768 bytes, D uses 16,384, and both R matrices together use 4,096 in float64. The recurrent pipeline stores 53,248 parameter bytes. The packed lookup plus receiver stores 20,544 bytes and raw plus receiver 20,480. Retention carries two additional dense 64-coordinate sensory states (1,024 bytes) between glimpses; restart keeps the observations and discards inferred state across that interval. Each uses both cue and feature workspaces during inference. Each dense D projection costs 2,048 base multiply-accumulates; a dense R update costs 256 before nonlinearity and drive addition. Experimental arrays, energy measurements, copies and archival traces incur additional cost. Peak process measurements below include the supervisor and Python stack.

|Physical job|CPU seconds|Wall seconds|Sampled peak bytes|
|---|---:|---:|---:|
|Shared fixture (5 builds)|1.256231|2.055325|262127616|
|Shared four banks (20 builds)|1.523006|2.054950|308183040|
|Restart fixture (0 builds)|1.291534|2.067396|308887552|
|Restart scientific (0 builds)|1.558935|2.069255|307118080|
|Sealed-array B summary (0 builds, 0 model calls)|0.097985|1.019500|23068672|

Twenty-five shared builds covered all five banks, including the fixture. No failed or repeated B job was needed. Each track receives half-credit for shared work; the supervisor measurements are physical totals. RSS sampling at one second can miss peaks and double-count shared pages. Concurrent timings cannot establish a deployment speed advantage. [Supervisor receipts](../passive-branch-campaign/jobs) · [Raw byte inventory](raw-manifest.json)

## 9. Reproduction and exposure

Scientific restart ran at commit `b73429e21c1575fa1578b888eb4bd88444b7d03c`, scientific source fingerprint `264910dceace22b4294a1635a7ce03d30302648360249440bd983f983cb94b7d`. The analytical source committed before its registered execution was `66d09b5676c8086079f3327200ac91d8236fa080`. Python 3.12.13, NumPy 2.5.4, Torch 2.14.1, CPU float64, one thread per numerical runtime. PB1-fixture and PB1-bank01 through PB1-bank04 were generated separately. Each shared receipt contains the actual seeds, their namespaces, file and array digests and acquisition exposure. The history and final views reused paired members, masks and contexts within bank; each bank's labels entered scientific scoring once the corresponding predictions were sealed. No threshold was adjusted. The raw manifest includes the original reader job files and checks every nested file digest against its generating inventory. [Scientific source, config and inputs](raw/PB1-B-D/job.json) · [Sealed summary program](analyze.py) · [Shared scientific job](../passive-branch-campaign/jobs/PB1-S-D.json)

## 10. Interpretation and publication candidate

A suitable publication finding is that **two carried interpretations can be worse than recomputing two interpretations after a revealing observation, even when both recurrent stages and the complete update budget are held fixed**. The individual traces explain why two candidate slots alone provide little protection: candidates frequently converge to the same cue, and when they disagree the stronger internal score can still select a worse feature reconstruction. On these banks the conventional lookup gives a stronger practical answer and the confidence guard exposes unsupported recurrent commitments.

The tested proposal, opposite coordinate orders, two-sweep schedule and clean supervised key geometry leave other branching and calibration policies open. The results support using restart as the comparator in this task; they establish neither a universal restart advantage nor population-level performance on a new task. The experiment tests passive revision under supplied correspondence. It does not train actions, learn a coordinate frame, establish a stable attractor or test navigation. Independent replay of the frozen scores and representative error trace belongs in the adjudication before publication. [Frozen protocol](../../docs/PASSIVE_BRANCH_COMPLETION.md) · [Benchmarks and adverse outcomes](analysis/evidence.json)
