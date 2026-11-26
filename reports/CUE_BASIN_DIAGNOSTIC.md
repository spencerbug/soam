# Did learning give both PB1 twins a stable, reachable memory?

**No across the tested banks. Prioritize changing writing or representation.**
In 28 of 32 twin pairs, at least one member failed to restore a distinguishing
symbol even with the other fifteen groups correct. Four pairs passed every local
stability and singleton-repair check, but their retrieval diagnosis remains open.
None met the frozen access-first or narrow-neighborhood criterion. The fresh Astra
judge independently reproduced selected failures and reconstructed the full pair
map. [Independent judgment](cue-basin-campaign/adjudication/judgment.md) ·
[All 32 pairs](cue-basin-campaign/adjudication/pair-map.md)

| Exposed bank | Pairs with a distinguishing defect | Both twins locally robust | Clean memories fixed |
| --- | ---: | ---: | ---: |
| PB1-bank01 | 8/8 | 0/8 | 4/16 |
| PB1-bank02 | 5/8 | 3/8 | 7/16 |
| PB1-bank03 | 8/8 | 0/8 | 2/16 |
| PB1-bank04 | 7/8 | 1/8 | 5/16 |

Three banks meet the preregistered seven-of-eight-pair prevalence threshold. The
four banks, already exposed in PB1, are the independent units. This is a bounded
development diagnosis, with no new-bank confirmation or population precision claim.

## Stable symbols and reconstructive symbols are different

Only 18 of 64 clean memories stayed unchanged when all groups could update without
clamps or forced seeds. Across 256 distinguishing-symbol singleton erasures,
186 restored correctly and 70 selected a wrong symbol. Across all 768 shared
coordinates, 767 restored and one remained omitted. The latter coordinate kept
its clean symbol on a tie but could not reconstruct it from zero. This particular
whole memory also had other defects; it is a coordinate-level persistence/repair
distinction, not an example of an otherwise stable entire memory.
[Full margins and clean trajectories](cue-basin-a/reduction/pair-margins.md) ·
[Persistence versus repair counts](cue-basin-a/reduction/counts.json)

The primary replay is bank 01, pair 0/7, member 7, zero-based group 6. The true
symbol is 3. With all other groups correct, its local field is 0.140625; symbol 4
has 0.15625. The inactive state has field zero. An erased group therefore updates
`0 → 4 → 4`, rather than restoring 3. The target margin is −0.015625. With the
other groups clamped and within-group coupling zero, more sweeps retain this error.

The separate tie witness is bank 04, pair 5/10, member 10, group 3. Symbols 1 and
2 both have field 0.46875. PB1 keeps an existing symbol 1 but leaves an erased
group inactive because the maximum is not unique. Both witnesses were independently
replayed from saved W by the judge.
[Replay starts, fields and updates](cue-basin-campaign/adjudication/verification.json) ·
[Independent replay source](cue-basin-campaign/adjudication/verify.py)

## Recovery depends on which groups disappear

For one, two and three distinguishing erasures, visible-symbol comparison uniquely
identified the target. Exact recovery nevertheless declined sharply. The matched
shared-group controls recovered every target in both visit orders, including the
four-group shared erasure. These controls preselected four shared groups per pair;
they do not cover all twelve, explaining the coexistence with A's single shared
omission.

![Recovery under specified clamps, with ambiguous observations separated](cue-basin-campaign/recovery-curves.png)

The figure pools descriptive counts from four banks. Solid/dashed lines denote
ascending/descending group order; these are not confidence intervals or independent
replications. Shared controls at four erasures recovered 64/64 per order. When all
four **distinguishing** groups were erased, both twins were compatible. Per order,
22 of 64 member-labelled endpoints selected a compatible twin without sufficient
evidence; 42 completed neither key. The compatible commitments split evenly between
the designated target and its twin. These ambiguous cases earn no uniquely identified
retrieval credit. [Complete curves, unresolved coordinates and unchanged-sweep counts](cue-basin-b/tables.md) ·
[Vector figure](cue-basin-campaign/recovery-curves.svg)

## Ordinary candidates versus supplied near-memory starts

On each original resolving glimpse, both ordinary arms were replayed against PB1's
archived trajectories. Each privileged comparison preserved twelve observed groups,
supplied the true symbols at three unobserved groups, and left one blank. All four
choices of blank were tested in both ordinary visit orders, with the same two-sweep
update count per call. The supplied symbols remained free to change. Every supplied
coordinate and ordinary-seed replacement is recorded.

Ordinary inclusion counts either exact candidate. A robust privileged mask requires
all four blank choices to recover in both orders. Four privileged calls consume four
times the calls of one ordinary policy. Their stricter mask totals are diagnostic;
raw totals cannot rank ordinary and privileged retrieval algorithms.

The four locally robust pairs were bank 02's 0/15, 2/7 and 5/13, and bank 04's 6/12.
Their worse twins passed the strict privileged mask test on 1, 0, 3 and 2 of eight
masks respectively. Each partner passed all eight. The weaker twins' double/triple
distinguishing recovery counts were 5, 5, 7 and 7 of ten, so none met the frozen
at-most-two narrow-neighborhood criterion either. Their location of failure remains
unresolved. Individual access improvements remain possible; they do not explain
the 28 pairs' negative distinguishing margins.
[Member-by-member access comparisons](cue-basin-campaign/adjudication/pair-map.md) ·
[Locked access report](cue-basin-b/report.md)

## Execution, limits and decision value

The [criteria](../docs/CUE_BASIN_DIAGNOSTIC.md) were committed at `23230b0` before
probing. Two Astra researchers independently proposed then reconciled their methods.
The owner approved a fresh ceiling of zero fits/builds, 300 CPU seconds, 600 summed
job-wall seconds, 2 GiB aggregate experimental memory and 128 MiB artifacts. W,
sensory coordinates and the local update remained fixed; Qwen and GPU stayed off.
One archived engineering fixture and four exposed banks were used.

Four zero-fit pytest checks passed. A's fixture and all four bank outputs repeated
byte for byte. B replayed every original resolving trajectory in both arms and
verified its helper on the fixture. Its first fixture stopped on an incorrect
operation census; the failed attempt was retained and charged. A source-level
correction changed counting and failure records, followed by a successful fixture
recovery before bank execution. Scientific criteria and resource ceilings did not
change. Sixty parent archive files remained unchanged. Existing project implementation
code was preserved; the full fitting test suite was outside this zero-fit allocation.

Both reports locked before the fresh judge received them. The judge independently
checked five local probes and eight retrieval cases using 138 group-field evaluations,
and reconstructed every pair's diagnosis from the locked raw rows. All checks passed;
no clarification or judge recovery was needed. This verifies selected calculations
on the same evidence and adds no independent data. Numerical execution, including
the failed fixture, repeats, reductions, figure and judging, used **9.802045 CPU
seconds and 28.772789 summed job-wall seconds across 27 jobs**, with zero fits or
acquired-store builds. Accounted artifacts, complete researcher worktrees and new
Git objects occupied 30.05 MiB at closure, below the 128 MiB ceiling. One-second
process sampling can miss transient memory peaks.
Full storage, source fingerprints, commands, historical seeds, versions and telemetry
limits are in the [resource ledger](cue-basin-campaign/ledger.json),
[prospective inventory and correction](cue-basin-campaign/preflight.md), and
[job receipts](cue-basin-campaign/jobs/).

The decision clarified a storage/restoration defect that ordinary candidate absence
alone could not identify. It caught three confounds: tie persistence is not repair,
truth-assisted initialization is not ordinary retrieval, and identical observations
cannot justify selecting a twin. Fixed singleton support also failed to certify
recovery when other initially correct coordinates were allowed to change. No
consequential owner correction was needed beyond the requested fresh allocation.

PB1 learned offline associations in supplied coordinates. CB1 adds no observations,
executed actions or persistent acquisition. Perturbed tests retain specified clamps;
they do not measure freely evolving basin volumes, prove long-run convergence, or
demonstrate learned organization or play. Changing the writer versus changing the
representation remains a separate question. **No successor experiment is selected.**

## Publication candidate

The measured distinction merits a blog/report follow-up: shared-symbol completion
can look reliable while the same learned fields overwrite distinctions between
similar experiences, even with nearly complete evidence. The wrong-symbol and tie
witnesses make that claim replayable. Publication must retain the four-bank scope,
the four unresolved pairs and the privilege/clamp limitations. This notification
does not publish the result.
