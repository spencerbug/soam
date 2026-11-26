---
schema_version: 2
id: "SOAM-136"
title: "Test corrective writing with fixed memory codes and dynamics"
type: "experiment"
status: "in_progress"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H2"]
depends_on: ["SOAM-133"]
labels: ["type:experiment", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-26"
updated: "2026-11-26"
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

- [ ] Freeze equations, criteria, finite inventory and source before numerical work.
- [ ] Obtain and record the fresh bounded allocation; preserve every attempt.
- [ ] Verify field inequalities, symmetry, zero blocks, frozen update, no-write
      inference, exact repeat and archive custody under named tests.
- [ ] Report every pair, distinguishing/shared margins, clamped and free recovery,
      ambiguity, learned-storage/work costs and one independent field trace.
- [ ] Record the scoped outcome, including negative/partial/invalid results and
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

Protocol and additive implementation preparation underway. Numerical execution
has not started; fresh allocation pending. Historical PB1/CB1 results are preserved.
