# Extra symmetric settling did not deliver reliable context-conditioned retrieval

SOAM-128 · Four independent development banks · One frozen downstream receiver per bank

On histories that identified the correct twin, full cue completion recovered **54–81 more exact payloads per 256 than forwarding all observed symbols unchanged**. Continuing the same trajectory beyond one sweep changed exact recall by **−14, +1, +7 and −6** across the four banks. None reached the required +13. Lookup using the same history and the same frozen receiver returned all 256 resolvable payloads per bank and abstained on every genuinely ambiguous case. The prespecified recurrent contribution and practical-use guards failed. [Paired evidence](paired-evidence.json)

## 1. Frozen hypothesis and predictions

The proposed benefit was that repeated free-group updates in a symmetric cue memory could recover missing symbols after the first pass, improving downstream exact recall beyond both a raw evidence union and its own first sweep. A causal pass required ≥13/256 net repairs against each comparator in the history-resolvable stratum on the same three or more banks, with positive gains on the fourth; no additional bit errors against either on either resolvable stratum; and no member losing more than one of its 16 responses in either stratum. The confidence guards separately required ≥231/256 accepted responses and ≤12 accepted-wrong on each resolvable stratum, and ≤12 accepted-wrong on the intrinsically ambiguous stratum. All 32 clean responses per bank had to be exact. [Common protocol](../../docs/SYMMETRIC_CUE_ASSIST.md) · [Independent proposal](proposal.md) · [Reciprocal design review](reconciliation.md)

## 2. Exact method and deviations

Each bank contained 16 distinct sensory keys in eight twin pairs. A fixed encoding represents 16 categorical groups with four possible symbols per group. Clean twins differed in four groups; unrelated pairs differed in at least eight. Each episode supplied two disjoint groups in an earlier view and ten in the current view. An earlier observable marker selected which of two acquired 16-bit payloads to retrieve. The marker never entered the cue assistant. Current-resolvable, history-resolvable and neither-resolvable strata each had eight paired mask schedules per key and two contexts. In the last stratum both twins shared exactly the same observable history/current input and context while their correct payloads differed.

A populated a 64×64 symmetric cross-group matrix from the centered co-occurrences of the 16 unique clean sensory keys. Known groups stayed clamped. A serial ascending-order update changed a free group only for a unique positive field strictly better than its current symbol. The first sweep and terminal state came from the same trajectory; stop after a sweep with no change or six sweeps. Both returned ordinary sensory vectors to the same clean-trained 64×32 pseudoinverse receiver used by the raw and lookup controls. The receiver computed both response blocks from the supplied vector, then used the actual earlier marker to select 16 logits. A zero logit predicts +1. Accept the whole response only if every absolute logit is ≥.5. Acceptance is an operational margin threshold. The read did not learn a new confidence model.

There were no scientific deviations. The initial dense-to-sparse representation, thresholds and bank counts were frozen before generation. The shared clean receiver and clean-cue ceiling were physically acquired/evaluated once per bank by the coordinator's shared job. B executed the two raw and two K–V arms once; the A paired report reused their sealed outputs. All clean receiver probes were exact. No clean completion for a scored episode, target ID or payload entered the ordinary front ends. [A entry point](execution.md) · [Shared corpus/receiver](../cue-assist-campaign/shared)

## 3. Complete inventory, including stopped and failed runs

| Released A job | Builds | Trajectories | Receiver matrix multiplies | Labeled predictions | Free-group field evaluations |
|---|---:|---:|---:|---:|---:|
| Fixture00 | 1 | 768 | 1,536 | 3,072 | 9,644 |
| Scientific banks 01–04 | 4 | 3,072 | 6,144 | 12,288 | 8,894 / 8,276 / 9,256 / 8,412 |
| Paired arithmetic | 0 | 0 | 0 | 0 new | 0 |

Every job completed on its first release. There were four A ordinary conditions (current/union × first/full) and four B controls, totaling 24,576 scientific labeled responses. The shared clean ceiling added 16 physical matrix multiplies or 32 labeled responses per scientific bank. Fixture results tested execution and resource use and do not count as an independent bank. The complete initial campaign used 15 populated structures including the fixture: five W matrices, five matched K–V sensory stores and five shared D matrices. No fit, clean reread, receiver forward or new query occurred during the one A arithmetic job. [A receipts and evidence](raw-manifest.json) · [Paired script](analyze.py)

## 4. All baselines, outcomes and guardrails

Each entry below is the number of exact 16-bit payloads per 256 labeled queries. Within each cell, values are in bank order 01, 02, 03, 04. Both context outputs share the same sensory trajectory. “Union” always means using both observed views.

| Ordinary front end | Current resolves | History resolves | Neither resolves |
|---|---|---|---|
| Raw current | 26, 30, 35, 39 | 3, 7, 7, 4 | 3, 7, 7, 4 |
| Raw union | 65, 71, 58, 72 | 65, 64, 51, 67 | 0, 8, 8, 8 |
| One sweep, current | 153, 141, 126, 117 | 99, 86, 34, 60 | 99, 86, 34, 60 |
| Full, current | 140, 147, 129, 109 | 96, 81, 74, 52 | 96, 81, 74, 52 |
| One sweep, union | 150, 147, 122, 114 | 158, 144, 124, 127 | 112, 64, 32, 48 |
| Full, union | 145, 139, 126, 111 | 144, 145, 131, 121 | 96, 64, 80, 48 |
| K–V current | 256, 256, 256, 256 | 0, 8, 16, 0 | 0, 8, 16, 0 |
| K–V union | 256, 256, 256, 256 | 256, 256, 256, 256 | 0, 8, 16, 0 |

**Primary whole-payload effects.** “Repairs/losses” compares full-union to its named baseline on exactly the same history-resolvable trials. A loss is a previously correct response made wrong. The final pair gives the change in wrong bits; positive means more errors.

| Bank | One-sweep errors available | Full vs one repairs/losses | Full vs raw union repairs/losses | Net vs one / raw | Wrong-bit change vs one / raw |
|---|---:|---:|---:|---:|---:|
| 01 | 98 | 2 / 16 | 105 / 26 | −14 / +79 | +98 / +145 |
| 02 | 112 | 8 / 7 | 113 / 32 | +1 / +81 | −18 / +92 |
| 03 | 132 | 12 / 5 | 105 / 25 | +7 / +80 | +90 / +79 |
| 04 | 129 | 5 / 11 | 90 / 36 | −6 / +54 | +22 / +56 |

The raw-union errors available were 191, 192, 205 and 189. The paired raw margin passed on four banks; the one-sweep margin passed on zero and its positivity condition failed on 01 and 04. All banks had enough first-sweep errors to make +13 attainable. Full union had *more* erroneous bits than raw union in both resolvable strata on every bank. Against one sweep, it also had more wrong bits on all four current-resolvable strata and all history-resolvable strata except bank 02. Aggregate exact gains against raw coexist with a worse bit-error count.

**Individual members.** Below are the members losing more than the allowed one net exact response when using full union. IDs are zero-based in the acquired bank. The four figures after each row are the worst individual net changes corresponding to the listed contrasts.

| Bank | vs one, current | vs one, history | vs raw union, current | vs raw union, history | Worst changes |
|---|---|---|---|---|---|
| 01 | 6, 10, 14 | 3, 10, 13, 14 | 3, 10 | 6, 9, 10 | −2, −6, −6, −6 |
| 02 | 0, 8, 12, 13 | 0, 10 | 5, 6, 8, 12 | 5, 6, 8, 12 | −3, −2, −6, −5 |
| 03 | 6, 11 | 6 | 1, 5, 7, 10, 11 | 7, 10 | −2, −4, −5, −3 |
| 04 | 6, 7, 13 | 5, 7, 13 | 7, 8, 10, 11, 15 | 7, 11, 15 | −3, −4, −7, −7 |

**Confidence and genuine ambiguity.** Values are accepted/accepted-wrong per 256. Full union passed the resolvable accepted-wrong bound on all banks but missed the coverage requirement on every resolvable stratum. It exceeded the allowed 12 ambiguous accepted-wrong on every bank. Exactly half its accepted ambiguous responses were wrong in every bank. All actual twin input collisions returned identical cue vectors and logits, and every measured ambiguous forced exact count respected the 128/256 information bound. K–V union accepted all identifiable responses correctly and abstained on every intrinsically ambiguous response. An ambiguous forced sign can be wrong for both twins even under zero acceptance, as K–V bank 01 shows.

| Bank | Full union, current | Full union, history | Full union, neither | Rejected when neither resolves |
|---|---:|---:|---:|---:|
| 01 | 90 / 2 | 89 / 3 | 96 / 48 | 160 |
| 02 | 84 / 1 | 88 / 1 | 64 / 32 | 192 |
| 03 | 57 / 0 | 69 / 0 | 64 / 32 | 192 |
| 04 | 51 / 0 | 58 / 0 | 32 / 16 | 224 |

The stored records contain context-specific results, all 16 individual members, paired changes, accepted/accepted-wrong/abstained counts for each arm and stratum, missing-group reconstruction errors and the originally exposed truth-independent inputs. [All cross-arm paired counts](paired-evidence.json) · [A per-bank scores](raw/SC1-A-D) · [Conventional per-bank scores](../cue-assist-b/raw/SC1-B-D)

## 5. Uncertainty and independent units

The four fresh banks are independent development units. The two members of a twin pair, both contexts, eight masks and 16 output bits do not increase that count. After omitting one bank at a time, mean history-resolvable net change against one sweep ranged from −6.33 to +0.67 out of 256. Against raw union the corresponding means were +71.00 to +80.00. No three-bank subset can produce a bank clearing the one-sweep +13 guard. These results defeat the prespecified local routing claim, but do not estimate population equivalence or exclude a useful effect under a different cue geometry. Four independent successes alone would still have an exact two-sided 95% binomial lower limit of about .40. [Sensitivity records](paired-evidence.json)

## 6. Trajectories, learning and feasibility

There is one supervised clean interpolation fit and one cue-matrix construction per bank, with no gradient optimization or selected iteration. All clean shared probes returned the correct payload. On history-resolvable union inputs, exact clean cue reconstructions out of 128 sensory episodes changed from 40 to 43, 37 to 39, 19 to 33, and 26 to 29 between one sweep and the terminal state. On these same banks 104, 109, 84 and 107 of 128 sensory episodes had identical first and terminal cue states. The other 24, 19, 44 and 21 genuinely changed. The negative primary result therefore cannot be assigned solely to a first-sweep fixed-point ceiling.

Full-union history-resolvable downstream exact recall decreased on banks 01 and 04 even though more cue vectors were exactly recovered. On bank 03 a gain of 14 exactly reconstructed sensory cues yielded seven additional exact payload decisions under both contexts combined, while adding 90 wrong payload bits. Every recorded deterministic sweep respected the energy/clamp invariants; every current-only and union trajectory stopped after a no-change sweep before the cap stopped it. The evidence includes the initial state, first visited coordinate, every serial change, complete-sweep energies and original/terminal outputs. A stable state can select the wrong twin when the cues do not distinguish it. [Iteration curves](paired-evidence.json) · [Trajectory arrays](raw/SC1-A-D)

## 7. Memory, exposure, timing and computation

The cue memory comprises 64 thresholded sensory units with at most 16 simultaneously active symbols. Its 64×64 float64 W occupies 32,768 bytes per bank; the dense zero within-group blocks physically count. Each free-group update evaluates four fields against the current 64-element state. Energy verification and saved traces are additional work. The common D occupies 16,384 bytes and performs 2,048 multiply-accumulates per physical receiver multiplication producing both 16-coordinate context blocks. B's K–V front end stores the 16 clean sensory keys in 64 packed bytes; its value is the sensory reconstruction itself. It scans every key. Across all 384 union episodes in one bank it makes 6,144 record comparisons and 73,728 visible-coordinate tests. Both front ends then use the same D and actual observed context. No extra payload-table interface earned retrieval credit.

Acquisition supplied 16 clean sensory keys and 32 context/payload bindings per bank. The 384 held-out partial-view masks/episodes per bank were not presented to the writer; each was read under both contexts. The assistant received only the current cue or observed union and its W; clean targets, family identities, predicted outputs and receiver feedback were absent from the cue dynamics. Earlier and current views were aligned and the categorical groups, marker, clamping, mask schedule and downstream decoding form were supplied. The only estimated parameters were acquired from those clean acquisitions. There were no actions, moving reference frames, navigation or adaptive sensing.

| Outer supervisor | CPU seconds | Job wall seconds | Sampled tree peak bytes |
|---|---:|---:|---:|
| A fixture | 1.167698 | 2.060541 | 303,661,056 |
| A science | 1.552517 | 2.065065 | 303,939,584 |
| A paired reporting | 0.526574 | 1.028094 | 23,822,336 |
| Shared D fixture / science | 1.292081 / 1.020482 | 2.054556 / 1.030489 | 262,324,224 / 23,363,584 |
| B controls fixture / science | 1.138371 / 1.427075 | 2.060565 / 2.065253 | 304,037,888 / 303,726,592 |

Shared receiver costs are physical once and split equally between tracks in the campaign ledger; A was responsible for five private W builds including its fixture. Shared and B output timings are included for scope, without charging the physical campaign twice. One-second sampling may miss peaks and may count shared pages in multiple processes. The A raw archive has 27 files totaling 1,528,915 bytes. Paired-evidence JSON adds 131,057 bytes. [Job receipts](../cue-assist-campaign/jobs) · [Raw manifest](raw-manifest.json)

## 8. Reproducibility and source custody

The generating A checkout was `e7e1e29046ba9be9d818e672207af7ff5f055f6b`; its frozen source fingerprint was `6f6cd189cdd4af0568ff110018641c06197381363a6c85eeaabf0ffec10dd6eb`. Shared sources and their hashes are in the attempt receipts. Each run used deterministic float64 CPU arithmetic and one intra-op, inter-op and library thread. NumPy 2.5.4 and Torch 2.14.1 were installed in the shared Python 3.12 interpreter. Clean generation, unseen masks and acquisition order used separate bank-specific namespaces recorded in the shared receipts, and (W,D) were hash-checked before and after evaluation. Per-bank arm hashes were written before acquiring scoring access to target/member metadata. The shared receipt and all array/content hashes agreed across the two independent track runs. Frozen analysis source `d77823491f597cfaaddae61bd73ae36cea2bf7dc` compared the emitted logits; its one-primary comparison against the A run's independently stored full–first score matched exactly. The fixture and science releases and exact core operation counts are linked below. [Fixture receipt](raw/SC1-A-F/attempt.json) · [Science receipt](raw/SC1-A-D/attempt.json) · [Analysis receipt](../cue-assist-campaign/jobs/SC1-A-R.json) · [Reproduction command](execution.md)

## 9. Strongest simpler explanation

A raw incomplete code often yields weak decoder logits. Filling groups on even the first sweep supplies stronger and sometimes more accurate features to a receiver trained on complete codes. The raw-union comparison therefore credits filling missing positions and pulling states toward familiar codes. The matched first sweep isolates the extra settling that the mechanism claim actually required. It had many recoverable errors and produced different trajectories, but the later updates did not reliably repair those errors. Additional certainty sometimes redistributed mistakes across output bits and members. Exact compatible lookup uses the visible symbols to identify the permitted stored cues directly. On ambiguous histories it can retain their average instead of committing to one twin. The present synthetic support geometry strongly favors that simple mechanism. It also provides a working ordinary baseline against which a different compression or generalization benefit would have to be demonstrated.

## 10. Conclusion, limitations and publication candidate

For this nonspatial, fixed-receiver assay, retain ordinary two-view sensory lookup. Symmetric completion improved exact decisions over raw bypass, but full settling did not meet the causal margin relative to its first sweep on any bank, hurt some members on every bank and made unsupported confident commitments on genuinely indistinguishable twins. This is a scoped decision about a supplied categorical code and a specific co-occurrence writer, not about every Hopfield memory. No new architectures, tuning, seeds or trial rounds are requested. Discovered latent organization, changing environments, sequential revision and action-conditioned learning remain open.

**Publication candidate.** On bank 03, additional settling increased exactly recovered history-resolvable cues from 19 to 33 while still adding 90 wrong payload bits; in the intrinsically ambiguous condition it accepted 64 responses, of which 32 were wrong. The fixed receiver, valid paired input collisions and conventional ceiling make this a concrete case of why apparent cue cleanup, whole-payload exactness and reliable commitment should be reported separately. Verify the selected raw trajectories, per-member paired counts, and resource accounting in independent adjudication before any public treatment. [Bank 03 raw results](raw/SC1-A-D/bank03/result.json) · [Paired outcomes](paired-evidence.json)
