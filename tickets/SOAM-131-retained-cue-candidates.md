---
schema_version: 2
id: "SOAM-131"
title: "Retain two recurrent candidates across passive glimpses"
type: "experiment"
status: "done"
priority: "P0"
recommended_thinking: "high"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H2"]
depends_on: ["SOAM-127"]
labels: ["type:experiment", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-26"
updated: "2026-11-26"
github_issue: null
decision: null
---

# SOAM-131: Retain two recurrent candidates across passive glimpses

## Recommended thinking

**high** — Own retained candidate formation, selection, computational cost, error traces and a sealed report.

## Problem / hypothesis

Own retained candidate formation, selection, computational cost, error traces and a sealed report.

## Scope

One comparison of retained cue hypotheses and restart from both views through the same recurrent feature stage. [Protocol](../docs/PASSIVE_BRANCH_COMPLETION.md)

## Acceptance criteria

- [x] Freeze methods, matched opportunity and paired outcomes before fitting.
- [x] Document the finite inventory, source custody, evidence exposure, model operations and trace integrity.
- [x] Report measured results or the stopping condition, verify confident-error ancestry and preserve unfavorable findings.

## Metrics / evidence

Paired feature reconstruction on second-glimpse-resolvable inputs, item harms, remaining ambiguity and confident-error DAGs.

## Dependencies

[SOAM-127](SOAM-127-symmetric-cue-assist.md) is complete. The owner selected this new experiment.

## Completion record

Independent proposal 1bd5c8c, reciprocal method 0b1c75e, scientific source fc15b2a, analysis source 1f8c5a5 and submission 3040912. Comparing the retained arm to equal-work restart gave −1, −17, −8 and −1 exact vectors per 256 resolving decisions. Individual retention harms and lower coverage exceeded the practical guards. The machine-readable DAG includes all candidate states and confident errors. The preserved case PB1-bank01:q99:c1 reconstructed five features incorrectly with a minimum magnitude of 0.54738. [Report](../reports/passive-branch-a/report.md) · [Raw manifest](../reports/passive-branch-a/raw-manifest.json).

Both zero-build custody tests passed, along with the engineering fixture, static checks and ticket validation. The judge independently verified the primary conclusions and trace values from frozen sources. [Synthesis](../reports/PASSIVE_BRANCH_COMPLETION.md) · [Independent judgment](../reports/passive-branch-campaign/adjudication/judgment.md) · [Actual costs and exposure](../reports/passive-branch-campaign/ledger.json).
