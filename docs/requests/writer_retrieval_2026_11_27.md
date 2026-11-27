# November 27: defer write optimization and test ordinary retrieval next

The owner requested: “Let’s note this optimization in the project somewhere for
now and move to the next experiment?” The deferred optimization is recorded in
[SOAM-136](../../tickets/SOAM-136-fixed-code-writer-repair.md#deferred-optimization--owner-note-november-27).

The selected next comparison is WR2: reuse WR1's frozen corrected cue weights in
PB1's original ordinary two-glimpse retrieval, retaining the same candidate rules,
feature receiver, observations and finite work. Test whether the demonstrated
storage repair reaches ordinary retrieval. No new writer/encoder fit, compressed
replay, learned prototype assembly or biological implementation is selected.
Same-item correspondence and coordinates remain supplied; observations from
different objects are not silently combined. [Protocol](../WRITER_RETRIEVAL.md).
CPU only, Qwen off. Numerical execution requires its own bounded allocation.
