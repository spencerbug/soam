---
schema_version: 2
id: "SOAM-137"
title: "Test ordinary retrieval with repaired cue weights"
type: "experiment"
status: "in_progress"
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

- [ ] Freeze criteria/source and record fresh bounded allocation before execution.
- [ ] Verify exact baseline replay, custody, no writes, matched work and ambiguity.
- [ ] Report primary restart writer effect, secondary retention effect, reliability,
      per-bank/pair outcomes, all confident errors and a replayable trace.
- [ ] Complete exact repeat, independent numerical check, provenance/resource ledger
      and scoped conclusion, including unfavorable or invalid outcomes.

## Metrics / evidence

Primary: paired exact resolving-feature change, with bit/member guards; practical
coverage and accepted-wrong guards remain separate. Existing lookup/raw references
and stage-wise candidate/feature diagnostics. [Ledger](../reports/writer-retrieval/ledger.json).

## Dependencies

[SOAM-136](SOAM-136-fixed-code-writer-repair.md) is done. The November 27 owner
request selects this continuation; no earlier unused numerical allocation transfers.

## Completion record

Protocol and standalone source frozen at `af67ac2`; [byte manifest](../reports/writer-retrieval/freeze.json).
Static validation: `uv run ruff check reports/writer-retrieval` passes;
`uv run ruff format reports/writer-retrieval` is clean;
`uv run python scripts/check_tickets.py` validates 138 tickets; `git diff --check` passes.
No existing implementation was changed and no numerical tests or WR2 inference ran.
Fresh zero-fit allocation requested; ledger remains closed to execution until approved.
The owner's optimization idea is retained in SOAM-136 without selecting a new
compression or biological-learning experiment.
