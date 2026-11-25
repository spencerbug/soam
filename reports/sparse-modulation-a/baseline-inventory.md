# Static baseline fit inventory

**A single default `uv run pytest` at commit `138d931cb474340473795f1fdb7319b290cddfc2` is expected to enter 108 fitting calls across 372 test cases.** This is a source inventory using the prior campaign's conservative definition of an outermost fitting attempt. It includes closed-form fits and the deliberate budget-stop test. The audit used Git diffs, test source and archived receipts only. No test collection, fixture, optimizer or numerical probe ran. Audited Git tree `a868edd063ede10eae3aa8bc01d7457f1245e26c`. [Previous baseline ledger](../gcap-opt-campaign/ledger.json)

## Inherited 108 calls

The initial profiler recorded 61 entries. Source reconciliation identified another 47 after the profiler disabled itself. The recorded 61 include the attempt interrupted by the profiler in the function-scoped FILTER2 setup for robust config 9. With normal execution that setup calls the same single fitter. The subsequent targeted correction was a second invocation of that test. Its extra fit brought the earlier two-invocation total to 109.

| Outermost entry in the expected full invocation | Calls |
|---|---:|
| acquisition model fitting | 1 |
| ambiguity linear fitting | 3 |
| evaluation runner training | 6 |
| gating fitting | 19 |
| handover component fitting | 5 |
| hold fitting | 7 |
| navigation fitting | 9 |
| temporal linear fitting, including the robust tests | 25 |
| temporal gradient fitting, including the magnitude tests | 4 |
| shared fitting, including repeats and one deliberate failed attempt | 29 |
| **Total** | **108** |

The unprofiled tail comprised 13 more robust FILTER2 fixtures, two seven-family continuation runs (14), seven twice-fitted shared families plus one budget-stop entry (15), and five temporal fits. The first 61 counts by module come from recorded profiler events. The remaining counts come from source rather than a complete runtime trace. [Original counter events](../gcap-opt-campaign/baseline-tests.json) · [source reconciliation and test locations](../gcap-opt-campaign/ledger.json) · [single-case correction](../gcap-opt-campaign/baseline-correction.json)

## Exhaustive test changes since the old baseline

`git diff --name-status 4d0394a 138d931 -- tests` lists four added files. The established test files, pytest discovery configuration and dependency lock are unchanged. Pytest's default discovery root remains `tests`; archived test-source snapshots outside that directory do not add default cases. The existing capacity-engine edit adds optional fitting hooks with historical defaults. The four new modules exercise helpers without entering either optimization round's training or scientific runner.

| Added test path | Added cases | Work exercised | Fitting calls |
|---|---:|---|---:|
| [test_capacity_opt_a.py](../../tests/test_capacity_opt_a.py) | 3 | Schedule, inventory and exposure/state hashes | 0 |
| [test_capacity_opt_b.py](../../tests/test_capacity_opt_b.py) | 3 | Training-mask membership, clean slots and deterministic replacement sampling | 0 |
| [test_capacity_opt_r2_a.py](../../tests/test_capacity_opt_r2_a.py) | 3 | Vector algebra, inventory, invalid stream and synthetic aligned error counts | 0 |
| [test_capacity_opt_r2_b.py](../../tests/test_capacity_opt_r2_b.py) | 5 | Four parameterized block compositions and rejection of malformed blocks | 0 |

The resulting count is 358 earlier cases plus 14 new cases. Toy tensors, mask draws and synthetic prediction files in these tests do not train a model. [Pytest collection settings](../../pyproject.toml) · [capacity engine](../../soam/capacity/engine.py)

## Resource estimate and counting boundary

The earlier full invocation measured **24.087 CPU seconds, 35.545 wall seconds and 535,412,736 bytes peak process RSS**. With the targeted correction the measured totals were 24.906 CPU seconds and 36.363 wall seconds. The archived original pytest temporary directory occupied 10,381,797 bytes. A similar fresh invocation is plausibly around 25–35 CPU seconds and 35–55 wall seconds with roughly 0.5–0.7 GiB process memory. Those are planning estimates conditional on comparable hardware, occupancy and instrumentation. The original telemetry excludes some startup work. A passive counter kept active throughout could cost more than the old counter, which stopped early. [Measured resource ledger](../gcap-opt-campaign/ledger.json)

For a future authorized baseline, reserve the 108 anticipated attempts before launching the single suite and count them once at outer fitting entry, including the intentional failure. Nested optimizer constructors inside an already charged fit carry zero additional fit charge. Use a read-only event counter with durably recoverable records, and an external supervisor or a pre-body fit wrapper for any hard stop. The prior counter raised an exception from `sys.setprofile` on entry 61, disabling subsequent profiling while pytest continued. Keep enforcement outside that callback and reconcile any interrupted execution before a retry. Count full-suite time and descendants externally. This audit consumes zero fit slots and releases no numerical work. [Historical counter](../gcap-opt-campaign/baseline-counter.py)

The next selected question concerns sparse modulation and storage with a primary comparison at matched active neurons inside a larger mostly inactive reservoir. The two roles of modulation in transient participation and persistent learning remain distinct. The final owner discussion preserves the mostly-open empirical observations and the restriction on factorized gate modulation. Grid codes and active sensing remain downstream. No candidate mechanism or independent study proposal is selected by this audit. [Owner's substrate-first clarification](../../docs/requests/substrate_first_2026_11_25.md)
