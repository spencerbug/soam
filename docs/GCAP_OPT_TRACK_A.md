# Track A, a late learning-rate calibration

SOAM-113, November 24, 2026. Independent proposal recorded before researcher conference. This is a development hypothesis and pending design. It carries no fit authorization on its own.

## Question and alternatives

Would smaller late Adam updates improve usable recall for the same gated candidate at 32 paired units and 32 stored associations? Eight associations qualified historically, but at 32, exact recall was 92.72% and 93.51%, with 73.44% and 81.25% on the worst association. Ordinary RNN2, FF and explicit BANK passed the four development criteria in both original roots. The next decision is whether a larger capacity experiment would be confounded by an addressable training limitation. [GCAP-D1 report](../reports/STUDY_GCAP_DEV.md)

The hypothesis is that stochastic late updates of size .01 disturb partially learned associations enough to impair held-out recall. Reducing these updates should improve best validation loss and held-out recall as well as stabilize the late validation curve. A simpler account is that ordinary networks solve a supervised erasure-completion task with a more suitable parameterization. Another is that too few training masks, finite exposure, or rigid gated dynamics limit worst-pattern recall even when late iterates are stable. Numerical stability alone cannot distinguish these alternatives.

This prerequisite matters to an agent that will eventually have to recover associations from partial observations. Here the experimenter supplies separated patterns, fixed projections, corruption masks, reset episodes, full targets for offline fitting, and the replay schedule. Persistent parameters learn to recover stored patterns from previously unused corruptions. There are no actions, new objects, within-episode writes, or tests of the discovery and revision of sensorimotor structure. [SOAM north star](NORTH_STAR.md)

## Smallest paired test

Use two fresh coordinator-assigned corpus/training roots at N=32, M=32. Pair every initial tensor, fixed projection, data split and presented batch across the two schedules within a root/model. Keep the complete GCAP-D1 six-neural-model panel and deterministic BANK reference, 12-step reset recall and the same training and evaluation interfaces. Use CPU float64 with one Torch thread. [Historical protocol](GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md)

- Constant Adam uses .01 through update 1,200.
- Decayed Adam uses .01 through update 600, then .01 times 10 raised to the power −(update − 600)/600, ending at .001 on update 1,200.

Both fits receive exactly 1,200 updates, with validation every 50. Select the lowest validation BCE checkpoint, taking the earliest tie. The historical early-stop criterion is a diagnostic here, so both schedules receive equal exposure. Do not continue a historical fit. The first 600 updates and associated validation measurements should agree exactly. Compare last-five-checkpoint validation loss range, best validation loss, and selected update. A range decrease without recall improvement would count against interpreting curve smoothing as a useful rescue. Report gate openness, interventions, blind retention and cue-change diagnostics with the controls.

The primary development comparison requires GATE to improve rootwise exact recall by at least .02 and reduce best validation BCE on **each** paired root. On each root, worst-association recall may fall by at most 1/64 and mean bit error may increase by at most .001. Report the four original absolute guards separately for each method, schedule and root. A schedule reaches the usable target at this tested load only if exact and identity recall both reach .95, bit error is at most .01, and worst-association recall reaches .90 on every root. A useful optimization gain can leave that target unmet. Report all paired control results even when alternatives outperform GATE.

At 2,048 screen cues per root, a two-point exact gain requires at least 41 additional correct responses. At 64 masks per association, 58 correct are needed for the .90 worst-case guard. Independent units are complete roots. Report paired root values and ranges. Even two positive paired effects give a one-sided exact sign probability of 1/4 under a fair-sign null. Directional disagreement or insufficient precision remains unresolved. This design supports development routing only. No population effect, upper capacity bound or gated advantage follows from two roots. A numerical or data-boundary failure invalidates the affected execution.

## Proposed checks and limits

Before fitting, analytically check both endpoints and continuity of the schedule, the matched prefix, and the ceiling on distinct exposure. For locally stationary Adam moments, update amplitude scales with the declared rate. For a deterministic gradient far from its optimum, reducing the rate can simply delay improvement. Both effects predict a smoother trajectory, so recall and held-out guardrails are essential. A model can also plateau at poor loss or pass an average target by sacrificing hard associations. Unit checks should exercise schedule boundaries, common exposure/selection behavior, persistent-state invariants and deterministic reruns. Neither screen data nor BANK targets may be used to repair a neural output.

Proposed round one comprises 24 scientific fits, one short fixture and one exact repeat, plus two untrained BANK evaluations. Based on the prior screen, the planning estimates are under 240 CPU seconds, 480 summed execution-wall seconds, 350 MiB process-tree RSS and 65 MiB of archives. Preflight measurements and hard shared-ledger limits govern execution. This leaves 28 of the 54 track fits for any separately selected follow-up. Every fit attempt, including failures, consumes a slot. No adaptive tuning, historical-checkpoint reuse, or confirmation use is proposed.
