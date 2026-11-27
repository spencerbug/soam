---
schema_version: 2
id: "SOAM-137"
title: "Test ordinary retrieval with repaired cue weights"
type: "experiment"
status: "done"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H2"]
depends_on: ["SOAM-136"]
labels: ["type:experiment", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-27"
updated: "2026-11-27"
github_issue: null
decision: null
---

# SOAM-137: Test ordinary retrieval with repaired cue weights

## Recommended thinking

**high** — Isolate a frozen writer's effect on cue access, feature reconstruction
and ambiguity, preserving exact parent replay and evidence boundaries.

## Problem / hypothesis

WR1 repaired local storage; ordinary retrieval remains unmeasured with its weights.
The [owner request](../docs/requests/writer_retrieval_2026_11_27.md) defers optimization
and moves to this next comparison. [Frozen contract](../docs/WRITER_RETRIEVAL.md).

## Scope

One zero-fit development comparison on four exposed PB1 banks: old/new W crossed
with unchanged retain/restart policies and unchanged feature receiver. Same-item
glimpse correspondence is supplied. CPU only; Qwen off. No prototype formation,
constraint compression or biological implementation is selected.

## Acceptance criteria

- [x] Freeze criteria/source and record fresh bounded allocation before execution.
- [x] Verify exact baseline replay, custody, no writes, matched work and ambiguity.
- [x] Report primary restart writer effect, secondary retention effect, reliability,
      per-bank/pair outcomes, all confident errors and a replayable trace.
- [x] Complete exact repeat, independent numerical check, provenance/resource ledger
      and scoped conclusion, including unfavorable or invalid outcomes.

## Metrics / evidence

Primary: paired exact resolving-feature change, with bit/member guards; practical
coverage and accepted-wrong guards remain separate. Existing lookup/raw references
and stage-wise candidate/feature diagnostics. [Ledger](../reports/writer-retrieval/ledger.json).

## Dependencies

[SOAM-136](SOAM-136-fixed-code-writer-repair.md) is done. The November 27 owner
request selects this continuation; no earlier unused numerical allocation transfers.

## Completion record

[Report](../reports/WRITER_RETRIEVAL.md) · [All pairs](../reports/writer-retrieval/pair-map.md)
· [Field-level failure](../reports/writer-retrieval/failure.md).

Protocol/source `af67ac2`, byte custody `f88a3ff`, fresh owner approval `a6cde74`,
raw lock `5549cf9`. Corrective restart improves 578→1,018 exact resolving features
per 1,024 decisions; all frozen writer-effect guards pass. Thirty of 32 pairs
recover every resolving response. Retention is 48 responses worse than restart.
All arms fail joint reliability; corrective restart accepts all 1,024 ambiguous
responses and gets 512 wrong. Retain corrected writing plus restart as the scoped
recurrent comparator; exact-compatible lookup remains the practical reference.
No successor experiment selected; compressed constraints/selective replay remain
future capability in SOAM-136.

Validation: six zero-fit pytest tests pass; fixture plus four banks exactly replay
PB1 baseline arrays; bank01 repeats all numerical arrays and result/error/DAG JSON;
eight independent cue/feature paths pass. No fits, builds, failures, retries or
exclusions. `uv run ruff check reports/writer-retrieval` and format check pass;
`uv run python scripts/check_tickets.py` validates 138 tickets; `git diff --check`
passes. The full fitting suite was outside this zero-fit allocation; existing
project implementation was unchanged.

[Ledger](../reports/writer-retrieval/ledger.json): ten supervised jobs including
post-lock descriptive extraction use 9.792969 CPU seconds, 17.502034 summed wall
seconds, peak sampled RSS 310,902,784 bytes. Artifact accounting includes closure
headroom. Allocation closed, unused recovery not transferred. CPU only; Qwen off.

Decision value: local writing repair translates into ordinary retrieval while
uncertainty handling remains defective. Separate writer-specific prefixes, exact
baseline replay and a separately scored ambiguous stratum prevent false success.
This extends the publication-worthy writer result without claiming online learning,
new representation, biological validity or fresh-bank generalization.

## Publication follow-up — November 27

The owner requested and authorized the visual writer article and companion report.
[Publication record](../reports/WRITER_PUBLICATION_2026_11_27.md). This publishes the
measured results and deferred ideas; it does not activate a successor experiment.
