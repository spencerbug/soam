# GCAP-OPT B wording corrections after round-one adjudication

November 24, 2026. The following corrections apply to the [locked Track B report](GCAP_OPT_B.md) at commit `ecc9c2aaf79e22d3f7b07c0678d892ec14578e19`. They use the judge’s replay of the submitted weights and predictions. [Adjudication](gcap-opt-campaign/judge-round1.md) · [Replay counts](gcap-opt-campaign/judge-r1-replay.json)

On root 24112401 the **signed** original-practice minus validation recall difference went from +4.004 to −1.758 percentage points under wider mask coverage. The signed difference fell by 5.762 points. Its **absolute magnitude** fell by 2.246 points. Both practice and validation recall declined. Use these distinct quantities when discussing how scoring a gap can conceal worse held-out recall.

The worst-association endpoint takes the minimum number of exact responses across all 32 associations, each tested on 64 masks. The minimizing association changed in both roots. On root 24112401, the minimum fell from 46 (association 22) to 38 (association 26), a decline of eight. On root 24112402, the minimum rose from 35 (association 30) to 42 (association 11), a gain of seven. Association IDs are zero-indexed. The reported changes compare the minima of the two arms. Tracking a particular association requires pairing its own scores across arms.

Wider mask coverage failed its prespecified two-root decision rule. Its population effect and GATE’s optimization adequacy remain inconclusive. These corrections use existing measurements and require no additional fits or simulations.
