---
schema_version: 2
id: "SOAM-111"
title: "Execute and review the bounded gated-capacity development screen"
type: "experiment"
status: "done"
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

- [x] Record all 48 screen fits, eight BANK cells and one exact repeat, or document the protocol stop/partial result without extending allocation.
- [x] Preserve selected models, all learning curves, every guard, control, intervention diagnostic and independent-root result, including optimization-limited and negative outcomes.
- [x] Verify no-write inference, data/source identity, resource ceilings and exact scientific repeat.
- [x] Report tested-load capacity ratios, censoring, full resource/exposure accounting and the decision clarified; preserve historical gates and select no automatic successor.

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
checks. Executed only the frozen inventory, including all controls and the exact
repeat.

Completed November 24. [Reviewed report](../reports/STUDY_GCAP_DEV.md),
[root results](../reports/gcap-dev/results.json), [ledger](../reports/gcap-dev/ledger.json),
[independent audit](../reports/gcap-dev/audit.json) and [archive inventory](../reports/gcap-dev/archive_sha256.json)
preserve all evidence. All 48 screen fits, eight BANK cells and the exact repeat
complete; six prior engineering fixtures also remain archived. No failed scientific
run, exclusion, retry, tuning on screen cues or allocation extension occurred.

**Development finding: no observed gated-capacity advantage; optimization adequacy
remains unresolved.** GATE passes eight associations at both sizes but fails 32.
At N=32/M=32, exact recall is 92.72%/93.51%; the state-matched RNN2 reaches
98.44%/98.73%, FF 98.88%/99.17%, and BANK 100%. RNN2/FF/BANK pass all joint
criteria there. FLAT exceeds 95% average recall but fails worst-association recall.
28/48 neural fits did not reach the declared plateau; no optimum, maximum capacity,
scaling law or confirmed population advantage is inferred. Cue-change diagnostics
expose severe old-state persistence in recurrent models; fresh-reset recall must
not be advertised as useful continuous switching. Gate values are mostly high,
with heterogeneous intervention effects, not proof of learned graph organization.

Source `a207ffac07f944914dfdb67f35fe644231273b24`, fingerprint
`24dacaed28355cfad83b6d0e4d0efa5b729aa8127238fdee944d11681e6b608a`.
The exact repeat matches weights, validation curves, metrics and all prediction
arrays. Independent NumPy audit verifies 1,320 metric fields, 264 arrays, all
63 trial records and source/selected-weight hashes. The reviewer clarifies that
raw C/N uses base N; RNN2 has 2N ordinary units and FF has two hidden layers.
Actual-unit and retained-scalar denominators are recorded without changing raw results.

Commands: the GCAP-D1 runner `fixture`, `screen`, and `report` phases with
`--output runs/gcap-dev-v1`, then `uv run python reports/gcap-dev/audit.py`.
Writable temporary UV_CACHE_DIR/MPLCONFIGDIR avoid sandbox cache restrictions.
Numerical fixture/screen/report used 79.820847 CPU and 89.201567 wall seconds;
the audit added .944487 CPU/.436962 wall seconds. Peak RSS 323,665,920 bytes;
final run archive 44,098,977 bytes plus 774,267 bytes of compact report artifacts,
within all ceilings.
52,172 updates/1,669,504 training presentations include fixtures and repeat.
Exact exposure and distinct associations are reported separately from replay.

Validation: 358 tests passed before source freeze (one existing TorchScript warning),
10 new invariant tests, Ruff and ticket checks; independent scoring/byte/hash audit
passes. Final verification matched all 255 archive hashes and 11 frozen source
hashes and checked 637 local links. No scientific implementation changed after
its successful fixture.
Research usefulness: catches the missing capacity benefit, training-adequacy
confound, average-versus-worst-memory distinction, denominator mismatch and the
retention/update tradeoff. Recorded timing is numerical execution/audit only.
The owner was notified of joint blog/report relevance; no publication authorized.

Recommend one fresh bounded optimization calibration before a larger capacity
sweep; it is not activated. No successor, confirmation allocation, unused-budget
extension or historical gate change is selected. This experiment ticket keeps
`decision: null`; the documented development result does not pass a research gate.
