---
schema_version: 2
id: "SOAM-112"
title: "Coordinate paired gated-capacity optimization research"
type: "research"
status: "in_progress"
priority: "P0"
recommended_thinking: "xhigh"
milestone: "M1"
work_packages: ["WP-01"]
hypotheses: ["H1", "H5", "H6"]
depends_on: ["SOAM-111"]
labels: ["type:research", "priority:P0", "milestone:M1"]
assignees: []
created: "2026-11-24"
updated: "2026-11-24"
github_issue: null
decision: null
---

# SOAM-112: Coordinate paired gated-capacity optimization research

## Recommended thinking

**xhigh** — Preserve distinct explanations, impartial adjudication, cumulative
resources and the sensorimotor question across concurrent development tracks.

## Problem / hypothesis

GCAP-D1 found no observed gated-capacity benefit with optimization unresolved.
The owner explicitly selected two bounded Astra tracks and an impartial Astra
judge. [Campaign contract](../docs/GCAP_OPT_CAMPAIGN.md) owns common criteria.

## Scope

At N=32/M=32 compare late learning-rate instability and insufficient cue-mask
coverage. At most two paired rounds/four experiments. No confirmation, new memory
contract, integration, online learning or publication. Historical results stand.

## Acceptance criteria

- [ ] Freeze distinct methods after independent proposals and reciprocal critique.
- [ ] Complete valid bounded executions or preserve failures/partial stops.
- [ ] Judge both locked submissions together and record verification/objections.
- [ ] Select and complete only useful authorized follow-ups within cumulative limits.
- [ ] Record north-star implications, resources, provenance and publication candidates.

## Metrics / evidence

Common criteria, budgets, roots, report structure and judge rubric are in the
campaign contract. [Baseline test receipt](../reports/gcap-opt-campaign/baseline-tests.json)
will record actual pre-edit verification cost; no test outcome is yet claimed.

## Dependencies

[SOAM-111](SOAM-111-gated-capacity-development.md) and its prerequisite design and
engineering gates are complete. The owner's fresh selection authorizes this campaign, not
extensions to completed GCAP-D1 fits or historical allocations.

## Campaign checkpoint

- Objective: resolve optimization/capacity uncertainty as a prerequisite to useful
  persistent memory; offline recall does not demonstrate action selection or play.
- Phase: independent ideas and reciprocal critique complete; common contract
  recorded before implementation; baseline verification complete with 357 passes and one instrumentation-induced setup error. No scientific fits.
- A: late LR decay, branch `codex/gcap-opt-a`, worktree `../soam-gcap-opt-a`,
  independent proposal `392ba19`. B: cue coverage, branch `codex/gcap-opt-b`,
  worktree `../soam-gcap-opt-b`, independent proposal `b2f6148`, critique `8ac492b`.
- Main branch `codex/gcap-opt-campaign`, starting source
  `4d0394a8f291a730a47fa077249111ebe24ee4e8`. Researcher roles `/root/researcher_a`
  and `/root/researcher_b`; impartial fresh-context `/root/judge` available/idle.
- Reserved IDs:113/114 initial experiments,115/116 potential follow-ups. Allocating
  an ID does not activate a future experiment. Root and budget reservations are
  in the contract. Baseline counter failed at entry61 and did not stop subsequent tests; static reconciliation finds108 total fit attempts, charged54/track. The owner explicitly raised the fit ceiling to200;20fits are reserved for verification/judging, and90fits opportunity per researcher includes54.5 shared-baseline charges after the one-test correction. All other limits remain unchanged.
- Exposure: historical reports and proposed methods read; no new scientific root
  generated or inspected. No old run resumed. No judge assessment yet.
- Collaboration: paired prefix and exposure hashes, absolute loss/recall evidence,
  replacement sampling to avoid a cycling confound, planned exact control reuse.
- Owner paused briefly to disable Qwen, then explicitly resumed. Qwen unloaded;
  no further use authorized. Failed extraction and resource limitation disclosed
  in the contract. No simulation was active at interruption.
- Next: freeze track protocols and shared implementation after the passed one-test correction; then
  and source, verify fixtures/resources, allocate unique trial IDs, then release
  concurrent CPU jobs. No fitting before prerequisites pass. Stop on invalid
  execution, resource exhaustion, unavailable judge or an out-of-scope decision.

## Completion record

In progress. All substantive claims and completion remain pending evidence.

## Resource accounting incident

The baseline suite used108 fitting attempts (including historical miniature fits and deliberate failure tests). The coordinator should have inventoried them before execution. Its60-fit profiling reservation did not enforce job termination: raising from the profile callback disabled the profiler while pytest continued. Raw [receipt](../reports/gcap-opt-campaign/baseline-tests.json), [log](../reports/gcap-opt-campaign/baseline-tests.log), [counter](../reports/gcap-opt-campaign/baseline-counter.py), and [reconciled ledger](../reports/gcap-opt-campaign/ledger.json) preserve the failure. Actual measured test-process cost was24.087088 CPU seconds and35.544897 wall seconds, peak535,412,736 bytes. No scientific interpretation depends on this invalid instrumentation. No further numerical work is released until the resource decision is resolved; no existing allocation is silently extended.

### Authorized recovery

The owner raised only the fit ceiling to200. The single interrupted test passed on its counted rerun (`baseline-correction.json`/`.log`), one additional fit, .818490 CPU/.818502 wall seconds. All358 baseline test cases now pass across the initial run and this targeted correction. No full-suite repeat was performed. Baseline charge109fits,24.905578CPU/36.363399wall seconds. Protocol/implementation work is released; fixture/scientific execution remains gated on source/invariant/resource review. The original incident and cost remain preserved.

### Round1 release

Common scientific fingerprint `f2e977d84199ad89c67db3af8eb5b4609cce079de35b036dfc5771e5b36bea5a` is identical across A(`a7c73c2`) and B(`7516784`). The16 no-fit invariant checks pass. Both50-update fixtures pass source/no-write/energy/resource checks. [Fixture release](../reports/gcap-opt-campaign/release-r1-fixtures.json) and [scientific release](../reports/gcap-opt-campaign/release-r1-screen.json) bind the frozen common-protocol hash and finite reservations. A executes25 remaining fits plus2 BANK evaluations, B13 remaining fits; all at one CPU thread and <=1GiB process tree each, <=600CPU/1200wall seconds per job. Source is locked. Coordinator launches both; no researcher may duplicate execution. No held-out outcomes have been used to change criteria.

### Round1 batch complete

Both CPU batches completed concurrently without failed or restarted scientific trials. All36 scientific fits, two fixtures, two exact repeats and two BANK evaluations complete; cumulative149fit attempts includes109baseline attempts. Both exact repeats passed. Outer monitors measured A57.712576CPU/57.476294wall seconds and B33.456977CPU/33.879640wall seconds. Sum of per-job sampled RSS peaks is684,802,048B; this is a sampled upper bound, not proof of unsampled peak memory. Archives total48,830,247B before reporting; baseline temporary artifacts10,381,797B are charged separately. [Cumulative ledger](../reports/gcap-opt-campaign/ledger.json) records overhead and telemetry limits. Each researcher has15.5 unreserved fit opportunity remaining, with20fits held for verification. Reports are being analyzed and locked; the judge has not seen outcomes. Next action is paired adjudication, then prospectively selected follow-up.

### Adjudication and owner clarification

The [first adjudication](../reports/gcap-opt-campaign/judge-round1.md) finds both
scientific executions valid, informative negative for frozen routing, population
benefits and optimization adequacy inconclusive, with no justified preference.
Judge verification replayed all36 neural primary arrays and both BANK results,
zero fits,2.53CPU/2.60wall seconds. No substantive clarification round was needed.
Both researchers acknowledged factual metric-wording limits in separate addenda;
locked reports and evidence remain unchanged.

The owner then clarified: “It should help suggest the next design competition for
the researchers in between each iteration.” Prospectively, the judge may propose
a public next-competition brief from both locked submissions: the uncertainty,
competing explanations, decision value and fair constraints. It stays outside
private method design, tuning and implementation, then adjudicates both next locks.
The initial stop recommendations and first adjudication are preserved. No new
experimental fork has yet been selected. Next action: receive the judge’s brief,
invite independent researcher proposals, select only a useful in-scope final pair,
freeze and verify before fitting. Remaining unreserved fit opportunity31 total,
15.5 each;20 verification fits remain reserved. Qwen remains disabled.

### Final-round design brief selected

The [judge’s public brief](../reports/gcap-opt-campaign/judge-round2-brief.md) now
opens independent design for the final permitted round: distinguish reliable repair
of aligned hard memories from exchanging errors or persistent hard cases on fresh
banks24112403/24112404. It preserves architecture, loss, memory contract, CPU64
precision and fixed projection; method choices belong to the two researchers.
The same brief was sent to both before any new conference. A possible30-fit
inventory retains all six neural families under each candidate and two shared
GATE anchors; it cannot identify fixed-policy treatment effects for conventional
families. IDs115/116 are reserved, not active experiments yet. No round2 fits,
fixtures or new-root exposure have occurred. Next: independently committed
proposals, reciprocal critique, coordinator selection and prospective contract.

### Final pair selected before code

The [R2 contract](../docs/GCAP_OPT_ROUND2.md) selects A's gradient-conflict policy
and B's identical-multiset balanced minibatches after independent proposal commits
`b6f1767` / `195e6d5` and critique commits `92b9dae` / `ae4c185`. An antiparallel
gradient counterexample led to a prospective pre-Adam objective-alignment veto;
its limited guarantee and implicit prioritization remain explicit. B's block
capacity/multiplicity proof and hard-set rank-selection confound are recorded.
SOAM-115/116 are now active for implementation, with no fitting release yet.
Thirty new fits are reserved across the final pair (15 charged each), leaving one
unreserved slot and all20 verification fits. Root and source contracts precede
new exposure. The judge has withdrawn from design and implementation.

### Final-round execution checkpoint

R2 source fingerprint `d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8`
is identical in both worktrees, generated from A `7c31efe4cd607567074a723ff5facfe963aeedd7`
and B `680a82bbb42b9e5cbcc41aa74f17410b5a3bbb8b`. All19 R1 scientific files remain
unchanged. Eight new no-fit checks pass. Both50-update fixtures pass; conservative
remaining projections A225.09CPU/226.75wall/120,015,864B and B161.57CPU/162.11wall/
92,967,280B pass the450CPU/900wall/150MiB preflight. Physical archive hard cap200MiB
per track allows retained integration copies within the campaign cap.

[Fixture release](../reports/gcap-opt-campaign/release-r2-fixtures.json) and
[screen release](../reports/gcap-opt-campaign/release-r2-screen.json) bind protocol,
source and resource identity. The coordinator launched both scientific CPU jobs,
A15 remaining fits plus2 BANK evaluations and B13 remaining fits, <=600CPU/1200wall
seconds/1GiB process tree each. R2 fixtures add2 fitting attempts, taking completed
pre-screen use to151. Scheduled final use179/200. Raw active/completed trial status
is authoritative in each sibling `reports/gcap-opt-r2-*/archive/ledger.json`;
outer PIDs/status and process-tree samples are in the coordinator `R2-*-screen-job.json`.
Never launch replacements before reconciling those files and active processes.
No retries or changes to source, criteria or exposure are authorized. After both
complete, researchers lock reports, then the same judge adjudicates both together.
No third round is permitted. Qwen/GPU remain disabled.

### Final-round batch complete

Both screens completed with zero scientific failures/restarts and exact repeats
verified. A physical16fits plus2 BANKs and B14fits include their fixtures. Outer
screen costs: A52.905221CPU/52.373019wall seconds, B33.829356CPU/33.898250wall seconds.
Sum of sampled process-tree peaks686,178,304B; raw R2 archives44,639,542B before
reporting. All campaign scientific fitting is complete:179 total attempts,
including109 baseline attempts,62 scientific fits,4 fixtures and4 exact repeats.
The two rounds include4 no-fit BANK cells,79,400 optimizer updates and2,540,800
training presentations across experimental fits (baseline regression exposure is
separate). Twenty reserved verification fits and one unreserved slot remain;
no third round is authorized. No process remains active for simulation. Next:
researcher lock, simultaneous final adjudication, sequential integration and close.
