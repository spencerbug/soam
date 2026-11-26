# Can each PB1 twin restore its distinguishing symbols?

In 28 of 32 twin pairs, at least one member failed to recover a distinguishing symbol with the other fifteen symbols supplied correctly. Four pairs supported both clean fixed points and all sixteen strict singleton repairs for each twin. Three were in bank 02 (members 0/15, 2/7 and 5/13); the fourth was in bank 04 (6/12). Those four are the eligible pairs for the joint access and narrow-neighborhood diagnoses. The stored-field defect in the other 28 already occurs before ordinary candidate generation or feature selection. [All 32 pair margins](reduction/pair-margins.md)

| Exposed bank | Pairs with a distinguishing repair failure | Pairs locally robust | Pairs with only shared failures |
|---|---:|---:|---:|
| 01 | 8/8 | 0/8 | 0/8 |
| 02 | 5/8 | 3/8 | 0/8 |
| 03 | 8/8 | 0/8 | 0/8 |
| 04 | 7/8 | 1/8 | 0/8 |

Three of four banks had at least seven affected pairs, meeting the frozen prevalence criterion. Removing bank 02 leaves three of three banks above threshold; removing any other bank leaves two of three. Bank 04 also contains one shared-coordinate repair failure in a pair that already fails on distinguishing coordinates (5/10). Pair prevalence cannot identify a single cause for all retrieval errors. [Frozen rules](../../docs/CUE_BASIN_DIAGNOSTIC.md)

## Clean persistence and recovery

Eighteen of 64 clean memories remained unchanged under both visit orders. The per-bank counts were 4, 7, 2 and 5 of 16. Of the 256 distinguishing coordinates, 186 had a strictly positive target margin and restored the target; all 70 others updated to a wrong symbol even with the other fifteen groups correct. None of the 70 distinguishing failures was an unresolved omission. Across 768 shared coordinates, 767 restored strictly. The remaining shared coordinate preserved the clean symbol on a tie and stayed inactive after erasure. These counts distinguish an energetically favored wrong symbol from missing evidence without a unique winner. [Coordinate cross-tabulations and fixed-point counts](reduction/counts.json)

## One failure replayed

Bank 01, member 7 of pair 0/7, has symbol 3 at group 6 (zero-based). With the other fifteen symbols correct, the local fields for inactive and symbols 1–4 are 0, −0.421875, 0.125, 0.140625 and 0.15625. Symbol 4 beats symbol 3 by 0.015625. Erasing group 6 makes the first visit select 4, lowering energy by 0.15625. The second visit retains 4. Starting that coordinate at its true symbol also favors switching to 4 when evaluated against the clean pattern. Both sweeps and every clamp are recorded. [Replayable witness](reduction/trace.json)

## Method and scope

The probe used the archived PB1 W with the original four-symbol update, inactive field zero, unique-positive-improvement rule, two sweeps and both lane visit orders. Each clean check released all sixteen groups without a candidate seed. A group was erased by setting all four symbols to zero and clamping the other fifteen groups. Singleton orders coincide, so one physical trajectory served both. The zero within-group blocks made the signed clean target margin a direct prediction of strict restoration. The implementation verified that equivalence on every coordinate and checked that every change decreased the symmetric energy. The fixture tested the implementation and contributed no science rows. [Probe source](stability.py) · [Targeted predicate and trajectory tests](test_stability.py)

PB1 acquired W offline from sixteen clean keys per bank in supplied coordinates. This diagnostic reused those four already exposed acquired stores, performed no fitting or persistent writes, and supplied no new actions or observations. Historical compatible-key lookup established that the available resolving observations could distinguish the targets under the same feature receiver. The present trace specifically locates a defect in restoring a cue from nearly complete evidence. The experiment leaves open whether a change to the writer or the representation would correct it. Perturbed states retained observation clamps, so these counts apply to that tested neighborhood. [PB1 result](../PASSIVE_BRANCH_COMPLETION.md)

## Reproduction and resources

The generating commit was `76d7467`, the supplemental reduction commit was `bfee726`, and PB1 archive provenance identifies `fc15b2a4aaec39b5a9473772b6c8361f0fea5ae5`. The run used CPU float64, one compute thread, Python 3.12.13 and NumPy 2.5.4. No fresh random numbers entered the probe. PB1-fixture and PB1-bank01 through PB1-bank04 identify the historical acquisition and mask namespaces. Each raw artifact carries the PB1 receipt SHA-256, the three consumed input array hashes, and the generating script hash. The original fixture and all four science artifacts reproduced byte for byte in their one exact repeat. The two targeted predicate/trajectory tests and two historical custody tests all passed. [Raw hashes and supervised receipts](raw-manifest.json) · [Exact job commands](../cue-basin-campaign/jobs/) · [Source freeze](../cue-basin-campaign/source-freeze.json)

Each root consumed 256 static group fields, 1,024 clean trajectory visits and 512 erased trajectory visits. Five original roots and their five exact repeats consumed 17,920 group-field evaluations. The synthetic comparison consumed another 18, plus eight decisions on given field vectors. The original science sample contained 64 memories; engineering and repeated rows contributed no independent units. All 13 supervised A jobs completed with zero fits, zero builds and zero failures. Together they used 6.572356 CPU seconds and 14.386592 summed wall seconds. The greatest sampled A process-tree RSS was 43,384,832 bytes; the supervisor's one-second sampling can miss brief peaks. Ten compressed raw outputs, including the five repeats, occupy 180,014 bytes. [Job resource receipts](raw-manifest.json)

The historical W occupied 32,768 bytes per bank (4,096 float64 entries). The same archived parameter files also contain the D readout (16,384 bytes), recurrent feature weights R (4,096 bytes), and packed lookup keys (64 bytes); this probe used only W. Its evaluator supplied clean keys and twin identities, and the live categorical state used 512 bytes per trajectory plus 32 bytes for each local field vector. Those payload sizes exclude interpreter, validation, temporary-array and retained trace overhead, which the sampled process RSS also covers. Exact container and compressed-output sizes appear per bank. [Storage accounting](reduction/counts.json)

For the affected 28 pairs, a different ordinary start alone cannot give the existing weight matrix a positive margin at the failed coordinate when all other groups are correct. The four locally robust pairs require the separate ordinary-versus-privileged access comparison. This scoped negative result is a publication candidate because a bank can support near-perfect shared-symbol completion while repeatedly favoring the wrong distinguishing symbol.
