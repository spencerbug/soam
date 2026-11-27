# WR2: repaired writing reaches ordinary cues, but confidence still fails

November 27, 2026 · SOAM-137 · exposed-bank development comparison.

Replacing only the archived cue weights improves ordinary restart feature recall
from **578/1,024 (56.45%) to 1,018/1,024 (99.41%)** on resolving observations.
The prespecified writer-effect criterion passes in all four banks, including
bit-error and member guards. This follows WR1's local-storage result into ordinary
retrieval, without a new representation, cue encoder, retrieval rule or feature
receiver. It does not establish practical reliability: corrective restart accepts
all 1,024 genuinely ambiguous responses and is wrong on exactly 512.

Retain **corrective writing plus restart as the scoped recurrent comparator**;
exact-compatible lookup remains the practical reference on these noiseless library
keys. Writing was a major avoidable bottleneck. Residual partial-cue access failures
and unsupported confidence remain distinct problems. No next experiment is selected.

[Frozen protocol](../docs/WRITER_RETRIEVAL.md) · [Numerical summary](writer-retrieval/summary.json)
· [All 32 pairs](writer-retrieval/pair-map.md) · [Failure replay](writer-retrieval/failure.md)
· [Deferred writer optimization](../tickets/SOAM-136-fixed-code-writer-repair.md#deferred-optimization--owner-note-november-27).

## Comparison and decisions

Use the same four PB1 banks, clean-key-trained D and context-specific R, supplied
same-item glimpse correspondence, observed masks, pivot seeds, two cue sweeps,
lane-selection rule, four feature updates, and magnitude threshold .5. Cross the
old co-occurrence W and archived WR1 corrective W with retain/restart. Recompute G1
under each W; never warm-start corrective W with an old-W prefix. Ordinary inference
receives observations and frozen weights only. Predictions are sealed before
scoring loads identities, twin labels, clean keys or feature targets.

Each bank contributes 256 resolving and 256 ambiguous feature decisions, with two
contexts per sensory row. These are correlated masks on four exposed development
banks, not 1,024 independent replicates or a new confirmation sample. The +13 gain
in three banks, positive fourth, no bit-error increase and at most one lost response
per member were frozen before WR2 outcomes. No intervals or generalization claim.

| Bank | Old restart exact /256 | Corrective restart | Net gain | Repairs / losses | Wrong bits old → new |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 142 | 254 | +112 | 113 / 1 | 460 → 16 |
| 2 | 169 | 256 | +87 | 87 / 0 | 390 → 0 |
| 3 | 132 | 256 | +124 | 124 / 0 | 470 → 0 |
| 4 | 135 | 252 | +117 | 118 / 1 | 488 → 14 |
| Total | 578 | 1,018 | +440 | 442 / 2 | 1,808 → 30 |

All four bit/member guards pass. Leave-one-bank-out total gains are 328, 353, 316
and 323; these are descriptions, not uncertainty intervals. Thirty pairs recover
all 32 resolving feature responses. Bank 1 pair 6/15 recovers 30/32 and bank 4 pair
0/4 recovers 28/32. Every pair improves over old restart in this finite census.

| Bank | Old retain exact /256 | Corrective retain | Corrective retain minus restart | Corrective retain wrong bits |
| --- | ---: | ---: | ---: | ---: |
| 1 | 141 | 236 | −18 | 140 |
| 2 | 152 | 246 | −10 | 63 |
| 3 | 124 | 252 | −4 | 30 |
| 4 | 134 | 236 | −16 | 83 |
| Total | 551 | 970 | −48 | 316 |

The secondary retention benefit fails in every bank. Retention repairs four
restart errors but loses 52 successes. Better storage therefore does not rescue
this particular warm-state/pivot-reseeding policy. Under retention, the writer
still repairs 444 old errors and loses 25 old successes, net +419; this secondary
result did not replace the prespecified restart comparison.

## Reliability and genuinely ambiguous histories

Practical reliability required at least 231/256 accepted resolving responses and
at most 12/256 accepted-wrong responses in **each** final stratum, in every bank.

| Bank | Corrective restart resolving accepted / wrong | Corrective retain resolving accepted / wrong | Corrective restart ambiguous accepted / wrong | Corrective retain ambiguous accepted / wrong |
| --- | ---: | ---: | ---: | ---: |
| 1 | 255 / 1 | 237 / 1 | 256 / 128 | 256 / 128 |
| 2 | 256 / 0 | 248 / 2 | 256 / 128 | 256 / 128 |
| 3 | 256 / 0 | 253 / 1 | 256 / 128 | 256 / 128 |
| 4 | 252 / 0 | 236 / 0 | 256 / 128 | 252 / 126 |

Both repaired arms pass the resolving coverage/error components in every bank but
fail ambiguity in every bank. All four complete arms fail joint reliability.
Original restart accepted 500 ambiguous responses and got 250 wrong; repaired
restart accepts 1,024 and gets 512 wrong. Stronger completion can make unsupported
confidence more frequent. Its 512 forced ambiguous matches receive no identified
recall credit: byte-identical histories give identical traces for incompatible
twins, and exactly half of accepted responses are wrong. These checks passed at
G1 and G2; no evaluator information resolved ambiguity.

The archived lookup control reconstructs all 1,024 resolving features, accepts
all of them, and rejects all ambiguous responses. Its ambiguous sign-only matches
are not evidence of recall. Raw-observation feature reconstruction is 237/1,024
resolving (54,60,65,58); this unchanged archive is a reference, not a new fit or
newly executed control. All clean-cue feature ceilings pass. Six resolving responses
remain available as exactness headroom, with a much larger uncertainty-handling gap.

## Where recovery changes

Cue counts below are sensory rows /128 per bank; feature counts above are /256.

| Bank | G1 candidate inclusion old → repaired | G2 restart inclusion old → repaired | Repaired restart exact selected/mixed cue |
| --- | ---: | ---: | ---: |
| 1 | 34 → 106 | 40 → 127 | 127 |
| 2 | 35 → 102 | 59 → 128 | 128 |
| 3 | 3 → 113 | 26 → 128 | 128 |
| 4 | 34 → 104 | 47 → 126 | 126 |

Corrective restart reaches an exact cue in 509/512 resolving sensory rows, selects
it when available, and reconstructs both contexts on those rows. Its first and
fourth feature steps have identical exactness; there are zero first-to-fourth
repairs or losses on resolving or ambiguous responses. Thus these data locate the
remaining restart exactness failures before the feature receiver, rather than
supporting a trajectory-only readout as necessary for these resolved cases.
This is trace evidence within the frozen computation, not an intervention on
feature recurrence or a statement that trajectories are generally uninformative.

Every resolving accepted-wrong response has no exact cue among its final lanes:
31 old-restart, 36 old-retain, one corrective-restart, four corrective-retain.
None of these confident errors had a feature-correct lane excluded or tie-mixed,
or a correct first feature response later damaged. On ambiguous responses,
corrective restart excludes a feature-correct lane in 352 of 512 confident errors;
exact-cue absence is recorded in 160. That flag is evaluator-relative: indistinguishable
twins cannot justify choosing one candidate as uniquely true. Full stage counts,
duplicates, member/context and bit errors are in the summary and per-root results;
[description.json](writer-retrieval/description.json) indexes error flags and the
prespecified witness without new model execution.

The witness is bank 1, row 96, context 1, member 6 (twin 15). Under corrective
restart, a correct seed at group 12 is displaced while other groups remain missing;
both lanes become the same three-group error. The feature output is wrong in five
bits with minimum magnitude .594966, so it is accepted. Under corrective retention,
the previously recovered correct memory survives and is selected. The same case
fails under both old-W policies. See the [local fields and replay addresses](writer-retrieval/failure.md).
This counterexample preserves the local-storage success: a positive margin with
fifteen correct groups does not guarantee recovery with several groups absent.

## Custody, work, resources and limits

Protocol/source freeze `af67ac2`, byte custody `f88a3ff`, owner allocation approval
`a6cde74`, raw outcome lock `5549cf9`. [Freeze](writer-retrieval/freeze.json),
[raw manifest](writer-retrieval/raw-manifest.json), [ledger](writer-retrieval/ledger.json).
WR1 weights remain the archive locked at `4b65a5c`; no fits or memory builds occurred.
Five original parent roots include the separate fixture. Their receipts retain
`seed_key_payload_order`, `acquisition_stream_seeds`, `mask_seeds`, source and array
fingerprints; the complete consumed-file hashes are copied into each release.
WR2 adds no random stream and does not reclassify exposed masks as unseen.

Python 3.12.13, NumPy 2.5.4, PyTorch 2.14.1; CPU float64, one thread,
deterministic PyTorch setting, Qwen/GPU off. Six zero-fit tests pass. Every baseline
prefix and terminal array matches its PB1 archive exactly. All arrays in the
bank01 repeat match, as do result/error/DAG JSON bytes. Eight independent cue and
feature paths pass: exact cue fields/states; feature tolerance 1e-12 absolute,
zero relative. The chosen restart witness is among them. No failed numerical jobs,
exclusions, retries, tuning or recovery allocation were used. Existing project
implementation was unchanged; the full fitting suite was outside this zero-fit
study. [Verification](writer-retrieval/verification.json).

Per physical root: 32,256 cue fields, 2,560 D projections, 20,480 context feature
updates, matching work across writers. Six roots including fixture/repeat use
193,536 fields, 15,360 projections and 122,880 feature updates. Independent checking
adds 432 fields and 256 feature updates; small invariant cases remain inside the
additional validation ceiling. G1 is physically shared between policies but
charged to each for comparisons. Post-lock descriptive extraction performs no
model updates and is metered inside the existing reduction reservation.

Each deployed arm uses 4,096 W entries (32 KiB), 2,048 D entries (16 KiB) and
512 R entries (4 KiB), total 52 KiB of float64 parameter arrays; symmetric/zero
structure is not packed away. Two cue states use 1,024 bytes, and retention carries
them across glimpses. Both retain ordinary sensory evidence. Runtime comparisons
also use 512 bytes of current feature states and 512 bytes of feature drives across
two lanes and contexts. The archived lookup stores 16 packed uint32 keys (64 bytes)
plus the same D/R receiver; its cue table is external memory, not neural parameters.
The 8 KiB clean-key evaluator array is not a runtime input to recurrent inference.
Runtime comparisons
load both W arrays plus D/R, evaluator clean/payload arrays and trace archives;
full process-tree RSS counts these, Python/PyTorch overhead and archive copies.
The baseline library control and historical WR1 clean replay/acquisition costs
remain disclosed in their owning studies; frozen inference does not make training
or lookup storage free. This experiment makes no memory or latency advantage claim.

Ten supervised jobs including descriptive extraction use **9.792969 CPU seconds**
and **17.502034 summed wall seconds**. Peak sampled process-tree RSS is
310,902,784 bytes; one-second sampling can miss short peaks. Artifact closure is
recorded in the ledger, including a 1 MiB allowance for final documentation.
All are below the approved zero-fit 300 CPU /600 wall /2 GiB /128 MiB limits.
Allocation closed; unused resources do not transfer.

The decision clarified is that better writing fixes most ordinary access failures
on these supplied, noiseless keys; changing the representation is not necessary
to obtain this improvement. The important confounds caught by design were mixing
old/new-W prefixes, counting ambiguous forced matches as recall, hiding accepted
errors behind accuracy, and selecting the better policy after inspection. No
prototype formation, cross-time identity inference, online learning, embodied
action, capacity law, basin-wide guarantee or biological validation is established.
The deferred compressed-constraint/selective-replay idea remains future work.
The ordinary-retrieval gain together with its confidence failure merits a follow-up
publication; this record does not authorize publication or a successor experiment.
