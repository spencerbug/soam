# Did retaining two cue candidates improve reconstruction after a resolving glimpse?

Across four fresh memory banks, restarting cue completion from both passive observations recovered more exact feature vectors on every bank. Both policies began with an ambiguous ten-group view of a familiar item. Both received two further observed groups, ran two cue trajectories, and routed each through four recurrent feature updates. The retained policy carried two inferred cue states between glimpses. Restart kept the original observations and re-created two candidate cues.

## Measured reconstruction

Counts are exact 16-bit feature vectors out of 256 resolving decisions per bank. Both contexts and multiple masks share the same bank and trained memories. The four banks are the independent units.

| Bank | Raw views through feature memory | Restart two candidates | Retain two candidates | Retain minus restart | Compatible cue lookup through feature memory |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 54 | 142 | 141 | −1 | 256 |
| 2 | 60 | 169 | 152 | −17 | 256 |
| 3 | 65 | 132 | 124 | −8 | 256 |
| 4 | 58 | 135 | 134 | −1 | 256 |
| Total | 237 | 578 | 551 | −27 | 1,024 |

Across the 1,024 resolving decisions, carrying state repaired 19 restart mistakes and lost 46 responses restart had reconstructed correctly. The feature recurrence itself changed outcomes. From its first update to its fourth, exact recall rose by 23 with retention and by 24 with restart, pooled descriptively across all four banks. Both methods lost some previously correct responses on this comparison.

The frozen threshold required at least 13 additional correct answers in three banks and a positive change in the fourth. The resolving bit-error counts for restart were 460, 390, 470 and 488. For retention they were 485, 488, 507 and 475. The last bank illustrates why exact-vector and bit-error outcomes are reported separately. Lookup reached its ceiling on identifiable familiar keys and abstained on every truly ambiguous case. Its stored clean exemplars and the noiseless, aligned glimpses are important to that comparison.

## One confident error traced through both recurrent stages

Bank 1, sensory row 99, context 1 was the first resolving retained-arm confident error in stored row order. At G1 neither candidate matched the true clean cue. Both correctly anticipated the two symbols G2 would expose, and both carried the same guesses on the three still-hidden, unseeded groups. After incorporating G2, neither terminal cue was exact. Their support scores tied at 1.375. Neither candidate produced the correct full feature vector. The smallest absolute output was 0.54738, above the 0.5 acceptance threshold. Feature bit 1 reached −0.99623 against a positive target. The response had five wrong bits, at zero-based indices 1, 3, 4, 9 and 15.

```mermaid
flowchart LR
    X["G1, prefix 51"] --> A["Retained cue 0"]
    X --> B["Retained cue 1"]
    A --> A2["G2 cue 0, inexact"]
    B --> B2["G2 cue 1, inexact"]
    H["G2, row 99"] --> A2
    H --> B2
    A2 --> F0["Feature trajectory 0, four updates"]
    B2 --> F1["Feature trajectory 1, four updates"]
    A2 --> S["Support 1.375 / 1.375"]
    B2 --> S
    F0 --> Y["Equal mixture, accepted"]
    F1 --> Y
    S --> Y
    Y --> E["Five wrong bits"]
    T["Evaluator target, context 1"] --> E
```

The receiver had no correct candidate feature vector to select in this example. No lane acquired additional correct-to-wrong bit flips between its first and fourth feature updates. The arrows trace actual dependencies; the evaluator target enters only at scoring. The machine-readable DAG includes the raw observations, learned weights, clamp and pivot states, all cue and feature updates, mixing and the terminal error. [DAG template](passive-branch-a/raw/PB1-A-D/dag.json) · [Indexed errors](passive-branch-a/raw/PB1-A-D/PB1-bank01/errors.json)

## Learning and scope

The sensory recurrence acquired cross-group regularities. The feature stage acquired cue-to-feature bindings and context-specific recurrent couplings from clean observations. The experiment supplied the alphabet, twin geometry, aligned correspondence between glimpses and the context selector. Inference wrote no persistent state. G2 reseeded one of four missing groups in both policies. Only the remaining three could carry an earlier guess into the final comparison. This bounds the result to the tested retention rule. Reference-frame learning, active sensing and navigation remain open. [Protocol](../docs/PASSIVE_BRANCH_COMPLETION.md) · [Standing research objective](../docs/NORTH_STAR.md)

## Reproducibility and resources

Per final sensory row, both policies performed four pivot-group field reads, sixteen cue-update field reads, four second-glimpse support reads, two cue-to-feature projections and sixteen feature-vector updates across the two candidates and contexts. Each arm processed 1,024 final sensory rows and 2,048 context-specific final decisions across four banks. The first-glimpse work was physically shared and charged to both policies for comparison. Retention additionally carried two 64-component float64 cue states (1,024 bytes); both methods retained the observed first view. The simultaneous CPU runs are unsuitable for an uncontended latency claim.

The two researchers independently proposed a candidate-generation mechanism and a capable two-lane restart, then reviewed the shared held-out support rule and the per-lane nonlinear feature stage before fitting. All 25 shared structures came from four fresh development banks and one engineering fixture. The two integrated custody tests check source parity, hashes and one-time acquisition. [Joint submission lock](passive-branch-campaign/joint-lock.json) · [Resource ledger](passive-branch-campaign/ledger.json) · [Retained raw manifest](passive-branch-a/raw-manifest.json) · [Restart raw manifest](passive-branch-b/raw-manifest.json)

## Publication candidate

Two allocated candidate states can encode the same guess. In these banks between 74 and 104 of 128 first-glimpse sensory rows already had identical terminal candidates. A resolving observation gave enough information for exact lookup, while neural feature reconstruction could still end in a confident mistake. A public account should show the specific candidate-generation rule, the matched two-lane restart, and the evidence graph for an individual error. This four-bank development experiment supplies no independent confirmation. [Retained track](passive-branch-a/report.md) · [Restart track](passive-branch-b/report.md)


## Independent replays

The judge separately traced the first resolving confident error on bank 2 for each method. On retained row 32, context 0, both support scores were 0.34375. The equal mixture accepted a reconstruction with six wrong bits and minimum absolute output 0.72774. On restart row 35, context 1, the scores tied at 0.5625 and the accepted reconstruction had seven wrong bits. The judge independently recomputed the second-glimpse cue updates, support scores and all four recurrent feature updates for both candidates in both contexts. The replays agreed with the stored DAG values. [Verification plan](passive-branch-campaign/adjudication/plan.md) · [Verifier output](passive-branch-campaign/jobs/PB1-J-V.log)

## Decision

The independent judge recommends restart if choosing between these two recurrent policies and compatible-key lookup for practical retrieval on this noiseless library. Both recurrent policies failed the practical coverage and ambiguity guards. Four development banks support this scoped decision; they leave open whether alternatives that represent genuinely different cues would help. The judge proposes one future comparison using a diversity constraint with matched work in both retained and restart policies. Measure whether the alternative cues survive the first glimpse, then test resolving accuracy and unsupported commitments again. This proposal requires a fresh selection. [Separate assessments and audit limits](passive-branch-campaign/adjudication/judgment.md)
