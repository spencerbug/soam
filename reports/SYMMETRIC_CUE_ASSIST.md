# Does a symmetric cue memory help a second stage retrieve the associated content?

SOAM-127–129 tested a two-stage memory on four fresh nonspatial banks. A symmetric cue memory learned sensory co-occurrences from clean observations. At query time it received partial sensory evidence and could fill in missing symbols. Every competitor then sent a sensory vector to the same context-conditioned associative decoder, fitted once per bank. The decoder had learned which payload went with each clean key in each of two observed contexts. Its context selector, the aligned partial views and the sensory alphabet were supplied. [Frozen protocol](../docs/SYMMETRIC_CUE_ASSIST.md)

## Measurements

The table gives correct 16-bit payloads out of 256 per bank in the condition where the earlier observation distinguishes the two possible cues. Each row uses both observations. Exact recall scores a prediction whether or not the receiver accepted it.

| Cue sent to the shared receiver | Bank 1 | Bank 2 | Bank 3 | Bank 4 |
| --- | ---: | ---: | ---: | ---: |
| Observed symbols only | 65 | 64 | 51 | 67 |
| One symmetric sweep | 158 | 144 | 124 | 127 |
| Full symmetric settling | 144 | 145 | 131 | 121 |
| Lookup over acquired sensory cues | 256 | 256 | 256 | 256 |

Extra settling changed the number correct by −14, +1, +7 and −6 relative to one sweep. No bank reached the prespecified improvement of 13. The first sweep left 98–132 incorrect responses per bank, so there was room to improve. Full settling also produced more wrong payload bits than passing through the observed symbols in both resolvable conditions on every bank. Some items lost previously correct answers on every bank. [Paired effects, iteration curves and member guards](cue-assist-a/report.md)

In the condition where both possible keys gave the same two observations but had different payloads, full settling accepted 96, 64, 64 and 32 responses. Exactly half of the accepted responses were wrong on every bank. Lookup represented the tie, and the shared receiver abstained on every such case. It accepted every identifiable response correctly in both resolvable conditions. Exact compatibility with a stored clean cue is sufficient by construction whenever the available evidence identifies it. [Lookup report](cue-assist-b/report.md) · [All eight baseline arms](cue-assist-b/analysis/results.md)

The learned pairwise sensory associations increased exact-word recall through this clean-trained readout. In this implementation, repeated settling was an unreliable way to choose the missing symbols. The lookup comparison is specific to sixteen familiar keys per bank and noiseless erasures with known alignment. The study supplies clean exemplars and does not establish behavior under noisy views, learned organization, scaling, navigation or action. The fixed linear readout isolates the proposed first stage; it leaves a recurrent context stage untested.

## Collaboration, reproducibility and resources

The symmetric track contributed clamping, monotone energy checks, exactly matched first/full trajectories and the common receiver. The lookup track contributed partially observed history, matched ties and identifiable versus irreducibly ambiguous cases. Together they matched the number of visible symbols across conditions and added the raw two-view bypass. Those controls distinguish evidence integration from recall and expose confidently wrong commitments.

Four independent scored banks each supplied 16 unique sensory keys and 32 clean context-specific bindings. Queries used previously unseen masks. They yielded 3,072 labeled queries and 24,576 ordinary arm responses. One engineering fixture used a separate root. Five symmetric memories, five conventional sensory stores and five shared decoders were physically populated including the fixture. Every scientific bank was read at the frozen source, with one CPU thread per process tree. Qwen and GPU execution were disabled. All jobs, reserves and telemetry are in the [ledger](cue-assist-campaign/ledger.json). [Generating releases](cue-assist-campaign/releases) · [Joint lock](cue-assist-campaign/joint-lock.json) · [Raw file manifests A](cue-assist-a/raw-manifest.json) and [B](cue-assist-b/raw-manifest.json)

Per bank the dense float64 symmetric matrix occupied 32,768 bytes. The conventional cue table used 64 packed bytes. The receiver occupied 16,384 bytes in every arm. Those are persistent arrays; transient state, lookup scans and process memory are accounted separately. There is no uncontended timing comparison. [Resource accounting](cue-assist-b/report.md)

## Publication candidate

One recurrent sweep improved exact-word recall, and continued settling sometimes strengthened an incorrect completion. On bank 3, further settling recovered 33 complete sensory cues versus 19 after one sweep, and seven extra payloads were exactly correct. The same change introduced 90 additional payload bit errors. The separate ambiguity trials reveal when settling confidently selects one of two equally plausible completions. A public account should show the shared decoder, per-bank counts, the exact and bit-error denominators and the deliberately favorable conditions for lookup. Generalization would require fresh evidence under a distinct acquisition or observation contract. [Paired evidence](cue-assist-a/paired-evidence.json) · [Member outcomes](cue-assist-b/analysis/individual.md)

## Independent judgment and routing

The judge classified the symmetric result as informative negative evidence for repeated settling under the frozen rule. The conventional result supports lookup as the practical reference for these stored, noiseless keys. The judge independently rescored four union-input arms from their raw logits and regrouped ambiguous observations by their actual input bytes. Each bank had 64 ambiguous sensory groups with two equally frequent identities and different correct responses in both contexts. The checks reproduced both conclusions without a fit or model call. The first audit supervisor stopped when process sampling was denied. The same verifier completed under a separate reservation, and both receipts count toward the campaign. There were no substantive clarification rounds. [Independent judgment](cue-assist-campaign/adjudication/judgment.md) · [Audit output](cue-assist-campaign/adjudication/result.json)

Close the clean-erasure screen. The judge's proposed next competition asks whether one unreliable visible coordinate can be corrected while preserving abstention on genuinely ambiguous pairs. A noise-aware lookup and the same receiver would remain mandatory comparisons. The tested symmetric rule clamps every visible group; a corruption study would need to specify prospectively when a reported symbol can be revised. This proposal requires a separate selection and allocation.
