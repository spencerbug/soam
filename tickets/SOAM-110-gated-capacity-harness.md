---
schema_version: 2
id: "SOAM-110"
title: "Implement and preflight the bounded gated-capacity harness"
type: "engineering"
status: "done"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H5", "H6"]
depends_on: ["SOAM-109"]
labels: ["type:engineering", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-24"
updated: "2026-11-24"
github_issue: null
decision: null
---

# SOAM-110: Implement and preflight the bounded gated-capacity harness

## Recommended thinking

**high** — Verify a finite scientific contract, independent evidence and failure handling without expanding the selected experiment.

## Problem / hypothesis

GCAP-D1 needs verified data separation, exact dynamics, competent controls, memory
accounting and a measured full-inventory resource projection before scientific fits.
Apply the [common completion requirements](README.md#completion-requirements).

## Scope

Implement only [GCAP-D1](../docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md) and its
[manifest](../docs/protocols/gated_capacity_dev_v1.json). This ticket owns six
12-update engineering fixtures with a separate root; none is scientific evidence.
No adjustment to models, criteria or inventory follows from fixture performance.

## Acceptance criteria

- [x] Implement exact deterministic data, models, fit/stop, full-target scoring, no-write evaluation and bounded atomic runner.
- [x] Test scientific invariants, including joint-energy derivatives/descent, disjoint corruption streams, identity versus reconstruction, content-independent null, reproducibility and counted resources.
- [x] Execute only the six declared fixtures, retain all failures/resources and pass the full remaining-inventory CPU/wall/storage preflight.
- [x] Freeze scientific source identity, document validation and hand off SOAM-111 only if every gate passes.

## Metrics / evidence

Passing engineering checks does not establish capacity. Report actual fixture
CPU/wall/RSS, complete projection, parameters/state/bytes, source and all commands.

## Dependencies

- [SOAM-109](SOAM-109-gated-assembly-protocol.md) — done/proceed for GCAP-D1 development only.

## Completion record

Started November 24 under the owner’s execution request, after GCAP-D1 design
selection. Baseline 348 tests passed; no existing experiment implementation is
modified. New capacity invariants passed 10 tests in 1.02 s; the full suite passed
358 tests in 28.53 s with one existing TorchScript warning. Fixture and resource
gate pending. A Ruff explicit-check warning was corrected before fitting.

Completed November 24. `uv run python -m soam.capacity.runner fixture --output
runs/gcap-dev-v1` executed exactly six 12-update fits (72 updates), all complete.
The code enforces finite/data/no-write/energy/resource checks; fixture accuracy is
not scientific evidence. Measured fit CPU seconds: GATE .501010, MOD .152214,
FLAT .155467, RNN .116251, RNN2 .148983, FF .076208. The conservative complete
remaining-inventory projection is 225.94 CPU / 228.02 wall seconds, below 75% of
the residual 1800/3600-second ceilings; preflight passes. Per-model parameter,
state, deployment/workspace and optimizer counts are in fixture result.json files.
All deployment caps pass. The source snapshot and ledger preserve the exact
manifest, split streams, raw results and cumulative resources. Scientific source
is frozen by its fingerprint and committed before SOAM-111 execution.

Validation: 358 tests passed in 28.53 s, one existing TorchScript warning; new
capacity invariants 10 passed. Ruff and ticket validation pass. A focused audit
verified 668 local Markdown targets, five unchanged historical protocol/theory
files and exact prior feasibility source hashes. The sandbox-blocked default uv
cache was redirected to /private/tmp/soam-uv-cache. Qwen’s data draft aborted; no
worker code was applied. SOAM-111 becomes ready under the owner's selected branch.
This clears engineering/resource readiness only; no capacity benefit is established.
