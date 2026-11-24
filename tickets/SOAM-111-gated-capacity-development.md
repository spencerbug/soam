---
schema_version: 2
id: "SOAM-111"
title: "Execute and review the bounded gated-capacity development screen"
type: "experiment"
status: "in_progress"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H5", "H6"]
depends_on: ["SOAM-109", "SOAM-110"]
labels: ["type:experiment", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-24"
updated: "2026-11-24"
github_issue: null
decision: null
---

# SOAM-111: Execute and review the bounded gated-capacity development screen

## Recommended thinking

**high** — Verify a finite scientific contract, independent evidence and failure handling without expanding the selected experiment.

## Problem / hypothesis

Measure whether the selected two-field candidate learns reliable association recall
at the two declared loads/sizes and how it compares with simpler controls. Apply
the [common completion requirements](README.md#completion-requirements).

## Scope

Execute only the frozen [GCAP-D1](../docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md)
inventory after SOAM-110’s resource gate. The primary endpoint is usable association
capacity at specified recall and cue tolerance; graph recruitment is not inferred
from passing recall. Two roots give development evidence, not confirmation.

## Acceptance criteria

- [ ] Record all 48 screen fits, eight BANK cells and one exact repeat, or document the protocol stop/partial result without extending allocation.
- [ ] Preserve selected models, all learning curves, every guard, control, intervention diagnostic and independent-root result, including optimization-limited and negative outcomes.
- [ ] Verify no-write inference, data/source identity, resource ceilings and exact scientific repeat.
- [ ] Report tested-load capacity ratios, censoring, full resource/exposure accounting and the decision clarified; preserve historical gates and select no automatic successor.

## Metrics / evidence

The manifest fixes all numeric settings. Report exact/identity recall, bit errors,
worst-association recall, cue-change/clean/first-step/blind diagnostics, largest
tested qualifying load and resource-normalized ratios. No universal optimality or
population confidence claim is permitted from two roots.

## Dependencies

- [SOAM-109](SOAM-109-gated-assembly-protocol.md) — done/proceed for the frozen development contract.
- [SOAM-110](SOAM-110-gated-capacity-harness.md) — done, with passing resource projection and invariant verification.

## Branch conditions

This is the sole selected experiment after the owner’s November 24 capacity goal
and execution request. Confirmation, larger sweeps, online learning and integration
remain unselected. An ordinary dependency alone cannot bypass the resource gate.

## Completion record

Started November 24 after SOAM-110 completed with passing invariant and resource
checks. Execute only the frozen inventory, including all controls and the exact
repeat. Source commit and measured results will be recorded on completion.
