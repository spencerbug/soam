---
schema_version: 2
id: "SOAM-136"
title: "Test corrective writing with fixed memory codes and dynamics"
type: "experiment"
status: "done"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H2"]
depends_on: ["SOAM-133"]
labels: ["type:experiment", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-26"
updated: "2026-11-27"
github_issue: null
decision: null
---

# SOAM-136: Test corrective writing with fixed memory codes and dynamics

## Recommended thinking

**high** — Preserve the grouped symmetric dynamics while testing a corrective writer,
and distinguish fitted local stability from free recovery and optimization limits.

## Problem / hypothesis

CB1 found distinguishing restoration defects in 28/32 pairs. The owner selected
testing whether a better writer can store both twins in the existing codes.
[Selection](../docs/requests/writer_repair_2026_11_26.md) · [WR1 protocol](../docs/WRITER_REPAIR.md).

## Scope

One offline, four-exposed-bank development comparison: archived centered co-occurrence
weights versus a symmetric corrective margin writer. No new representation,
encoder, readout, inference rule or sensory exposure. CPU only; Qwen off.

## Acceptance criteria

- [x] Freeze equations, criteria, finite inventory and source before numerical work.
- [x] Obtain and record the fresh bounded allocation; preserve every attempt.
- [x] Verify field inequalities, symmetry, zero blocks, frozen update, no-write
      inference, exact repeat and archive custody under named tests.
- [x] Report every pair, distinguishing/shared margins, clamped and free recovery,
      ambiguity, learned-storage/work costs and one independent field trace.
- [x] Record the scoped outcome, including negative/partial/invalid results and
      optimization limitations; do not activate another fork by implication.

## Metrics / evidence

Primary: both twins clean-fixed and 16/16 strict singleton restorations, all 32
pairs for finite-bank success. Secondary: all-free singleton and multi-group
erasure recovery. These exposed banks support development evidence only.
[Resource ledger](../reports/writer-repair/ledger.json).

## Dependencies

[SOAM-133](SOAM-133-cue-basin-diagnostic.md) is done. The November 26 owner selection
activates this successor; CB1's numerical allocation is closed. No unmet decision
gate is used to activate integration or a different architectural branch.

## Completion record

Completed under source/protocol freeze `eb6f074`, owner allocation/custody commit
`a10fef9`, and raw evidence lock `4b65a5c`. Corrective writing repaired **32/32**
pairs, versus 4/32 for archived co-occurrence; all 64 clean memories were fixed
and every group had strict restoring support. Free singleton recovery improved
from 542/2,048 to 2,048/2,048. The representation and inference dynamics were
unchanged. Larger erasures retain five failures in 512 three-distinction
trajectories; fully ambiguous cues produce unsupported twin choices.

Six fits, nine supervised jobs, no failures: 11.243267 CPU seconds and 15.389093
summed wall seconds. CPU float64/one thread, Qwen/GPU off. Eight targeted tests
passed; all baseline local probes matched CB1; bank01 repeated exactly; an
independent scalar verifier checked 2,048 local fields and the selected failure's
repair. `uv run ruff check reports/writer-repair`, Ruff format/whitespace checks,
and `uv run python scripts/check_tickets.py` passed (137 tickets, two templates).
The full historical fitting suite was outside this allocation; existing project
implementation was not modified. Every released command and original PB1 root,
source/input fingerprint, setting and attempt is retained in the
[ledger](../reports/writer-repair/ledger.json) and
[source freeze](../reports/writer-repair/freeze.json).

[Report](../reports/WRITER_REPAIR.md) · [All pairs](../reports/writer-repair/pair-map.md)
· [Independent verification](../reports/writer-repair/verification.json).
The result establishes avoidable writer inadequacy on these exposed banks, not
general capacity, ordinary access, online learning or embodied control. The
owner-selected narrow comparison avoided an unsupported architecture change;
the result is flagged as a publication candidate. No successor or publication
is selected. Allocation closes; unused attempts do not transfer.

## Deferred optimization — owner note, November 27

The owner asked to retain, but not execute, the idea of a running summary of
cumulative writing constraints: compress redundant constraints, prioritize vulnerable
distinctions, and use selective replay with occasional full audits. Full WR1 replay
remains the reference. A summary must protect each prototype's reconstructability;
an average loss can hide a failed twin. Fixed-size, logarithmic-memory or constant-time
exact preservation is unproved and may be impossible without additional structure.
Summary maintenance, correction iterations, retained examples and audit costs must
all count in a future comparison. This is future capability, not the selected next
experiment or permission to reuse the closed allocation.

Biological motivation is limited and explicit: human evidence links weak memories
to preferential replay ([Schapiro et al., 2018](https://www.nature.com/articles/s41467-018-06213-1));
fast/slow synaptic consolidation is a computational mechanism
([Benna and Fusi, 2016](https://www.nature.com/articles/nn.4401)); local dendritic
error correction has computational precedents
([Mikulasch et al., 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8685685/)).
None establishes a biological checksum, our scaling bounds or biological validity
of WR1's exhaustive replay, exact symmetry and global normalization.

## Publication follow-up — November 27

The owner requested and authorized the visual writer article and companion report.
[Publication record](../reports/WRITER_PUBLICATION_2026_11_27.md). This publishes the
measured results and deferred ideas; it does not activate a successor experiment.
