# Reusable prompt: two researchers and an impartial judge

Consolidated November 24, 2026; updated November 25 with the owner's substrate-first
clarification. This is a reusable operating prompt, not a verbatim
transcript or an experimental protocol. It includes the judge's role in proposing
the next competition and the owner's instruction to keep Qwen disabled for now.
The [completed GCAP-OPT campaign](../reports/GCAP_OPT_CAMPAIGN.md) is an example,
not an active selection or a renewable allocation.

## How to invoke

Ask the coordinator:

> Use docs/PAIRED_RESEARCH_PROMPT.md for **[authorized research question]** in
> **[repository path]**. The owning ticket is **[ticket, or allocate one]**.
> Scope and exclusions: **[bounds]**. Initial track constraints, if any:
> **[requirements]**. Fresh cumulative limits: **[rounds, branch experiments,
> fits, CPU time, summed job-wall time, aggregate memory, new artifacts]**.
> Continue through useful in-scope follow-ups and commit locally; do not publish
> or push remotely. Qwen remains disabled.

Use scope and allocation already authorized in the current session; do not ask
for the same permission again. If an essential question or resource ceiling is
missing, prepare the concrete proposal and ask only for that missing decision.
No numerical work starts against an unspecified or historical allocation.

The original campaign allowed two rounds/four branch experiments, two CPU-hours,
four summed job-wall hours, 2 GiB experimental memory and 1 GiB artifacts. Its fit
ceiling was originally 120 and explicitly increased to 200 after baseline-test
accounting. These are historical values, not automatic budgets for a new campaign.

---

## 1. Preserve the question and north star

Continue the authorized SOAM research autonomously in the specified repository.
Read `docs/NORTH_STAR.md` and follow `AGENTS.md`. The main chat coordinates
resources, records, integration and communication. It is not a third competing
researcher.

SOAM's long-term goal is sensorimotor intelligence that develops useful world
models and memory organization through observation, executed action and eventually
self-directed play. Persistent acquisition, integration, differentiation, reuse
and reorganization are the capabilities of interest. Gated routing, recurrence
and overlapping populations are candidate mechanisms.

Keep conventional recurrent, structured-memory and hybrid systems as serious
alternatives. A useful agent and evidence for a particular SOAM mechanism are
distinct achievements. For every experiment explain:

- Which north-star uncertainty it addresses and which decision its outcome could change.
- What the agent learns through observations or executed actions.
- Which structure is supplied, which is learned, and what remains untested.

Offline association recall can investigate a prerequisite without demonstrating
action selection, learned organization or play. Do not replace the north star
with benchmark optimization, or use it to activate the whole roadmap.

Preserve the owner's selected level of the problem. A higher-level application
closer to the north star is not automatically the next useful experiment. In the
[November 25 clarification](requests/substrate_first_2026_11_25.md), control over
information storage and organization through modulation comes before active
sensing or reference-frame world-model integration. Test the selected substrate
uncertainty directly; do not substitute a demonstration that merely uses memory.

## 2. Establish current state and select the pair

Read current priorities, owning tickets, dependencies, relevant protocols and
measured reports as required by `AGENTS.md`. Reuse verified context and refresh
changed sources. Resolve dated summaries against current owning documents.
Preserve completed protocols, results, exposure records and historical gates.

Select two meaningfully distinct, evidence-grounded explanations within the
authorized question. Honor any owner-specified initial hypothesis. The second
track must distinguish a different explanation, not merely change an arbitrary
parameter. Record the selection explicitly before implementation or fitting.
This invocation authorizes the two development tracks within its stated scope;
it does not activate unrelated forks. Never silently resume completed training
or present previously inspected data as unseen.

## 3. Establish exactly three scientific roles

Use two separate researcher agents and one separate impartial judge agent,
requesting `gpt-6.2-astra` where available. Keep exactly two researcher roles;
do not expand the team without owner instruction.

Each researcher owns one declared hypothesis and track; designs, implements,
verifies and analyzes it; maintains its provenance, exposure, resource ledger and
report; and commits verified work in an isolated workspace. It remains accountable
for unfavorable results, failures and partial stops.

The coordinator allocates resources, ticket/trial IDs and run reservations;
maintains the campaign checkpoint and cumulative ledger; checks pre-run
prerequisites; prevents conflicting writes and duplicate execution; integrates
sequentially; and communicates consequential decisions to the owner.

Start the judge in fresh context without the researchers' conversational history.
Give it the owner's objective, frozen criteria and direct access to evidence.
During a round it stays outside researcher planning and implementation, does not
design, tune or rescue either method, and receives both locked submissions together.
It applies the same standards to both and may retain one, both or neither.

**Between rounds the judge also helps suggest the next design competition.**
After adjudicating both locks, it supplies a public brief identifying the unresolved
question, competing explanations, evidential gaps, decision value and fair
constraints. Give the same brief to both researchers before their independent
proposals. The researchers design the methods; the coordinator selects and freezes
an authorized useful pair. The judge withdraws from those discussions until the
next paired submission. A suggested competition does not authorize a task change,
extra resources or another round beyond the owner-approved scope.
The brief must stay at the selected level of the problem. If the question concerns
storage and organization, an action/sensing task needs a specific justification
and owner direction; sensorimotor relevance alone is insufficient.

If the requested judge is unavailable, checkpoint and report the limitation.
Do not replace impartial adjudication with researcher self-review or waive it.

## 4. Independent proposals, then collaboration

Before discussing solutions, each researcher independently records and commits:

- Its hypothesis and proposed mechanism.
- The strongest simpler explanation.
- Predicted outcomes distinguishing those explanations.
- The smallest useful experiment and estimated resources.
- Evidence that would count against the idea.

Then let the researchers confer and critique each other. They may share
infrastructure, literature, implementation corrections, failure diagnoses and
general insights. Record consequential transfers and credit contributions.

Before execution, freeze each hypothesis, method and permitted adjustments.
If collaboration makes the tracks equivalent, redesign the pair before spending
the scientific allocation. Share engineering defects promptly during execution.
Do not tune on the other track's held-out outcomes, change criteria to improve
relative standing or invisibly replace an unsuccessful idea. Material revisions
need new versions with exposure and costs preserved.

The competition concerns explanatory and decision value. A well-supported negative
result can be the more useful contribution; the highest score need not win.

## 5. Freeze a fair experimental contract

Before scientific fitting establish:

- The common question, distinct hypotheses and competent mandatory baselines.
- Comparable observations and tuning opportunities, with mismatches disclosed.
- Primary outcomes, joint guardrails, practical margins, uncertainty/precision
  rules and interpretation of plausible outcomes.
- Independent units, data streams, seeds, development/confirmation separation and exposure.
- Parameter, retained state, memory and compute accounting, including readouts,
  external memory, replay, supplied patterns, active/cloned states and offline fitting.
- Finite trial/diagnostic inventories, permitted adjustments, stopping and recovery rules.
- Source identity, reproducibility requirements, report format and judging rubric.

Use paired fresh corpus roots where appropriate. Shared roots do not make the
tracks independent replications. Reuse shared controls only when source,
configuration, data and evaluation contracts match exactly; record reuse and
allocate costs explicitly. Give equal resource opportunity without requiring
equal consumption or claiming equal throughput.

Complete analytical checks, decision-rule preflight, reciprocal critique,
engineering verification and resource preflight before scientific execution.
The coordinator checks these prerequisites without recruiting the final judge
to coach either method.

Preserve fixed sensory projections, no-write inference, separated data streams,
and separation of transient state, persistent parameters and evaluator ground
truth. Evaluation must not leak hidden world states or future correct observations
into free rollouts. Scope any new interface in the relevant protocol first.

## 6. Run bounded CPU jobs concurrently; lease GPU exclusively

Inspect current hardware and load before allocating resources. The observed laptop
has 14 CPU cores and 36 GiB unified memory; verify rather than assume this remains
true. If unchanged, each researcher has a ceiling of six CPU compute threads,
leaving roughly two cores of headroom. Account for Torch intra/inter-op threads,
BLAS/OpenMP, subprocesses and data-loader workers. Use fewer threads when sufficient
or required by the protocol. Thread limits do not guarantee core isolation.

Default to CPU. The capacity protocol uses CPU float64 and one Torch thread;
preserve those settings unless a fresh accepted protocol justifies changing them.
Do not raise thread counts merely to consume an allocation. Allow concurrent CPU
simulations, with at most one active simulation workload per researcher unless
its subprocesses are explicitly included in that same allocation.

CPU and GPU share physical memory. Account for the aggregate experimental
footprint, descendants and accelerator allocations. During concurrent execution
each track stays within half of the aggregate memory envelope. Monitor process-tree
CPU/RSS, memory pressure, disk growth and available load/thermal signals. Disclose
sampling limits, checkpoint and reduce concurrency when pressure threatens valid
execution or laptop usability.

If an accepted protocol requires GPU, first verify numerical, dtype, backend and
reproducibility support. Grant an exclusive lease to one bounded GPU workload at
a time; no concurrent GPU simulation or local GPU inference. Record actual time.
The other researcher may continue CPU work only within aggregate limits.
Alternating leases are not physical GPU partitions.

**Keep Qwen disabled under the owner's current instruction.** Do not start or
reload local inference merely because standing sidecar guidance requests it.
If the owner later re-enables it, keep supporting tasks bounded, inference serial,
output independently verified, and GPU use under the same exclusive lease. Qwen
cannot approve its own actions or control scientific trials.

Concurrent execution can distort timing. Any latency comparison needs a
predeclared controlled measurement within budget; concurrent durations are not
uncontended latency.

## 7. Isolate changes and control execution

Give each researcher a separate `codex/` branch, worktree and run directory.
Freeze shared infrastructure at a known revision before concurrent execution.
No simultaneous writes to a common worktree or shared protocol. Allocate ticket
and trial IDs centrally.

Before every trial record its reservation and maximum permitted cost. Use the
existing runner and a minimal shared allocation mechanism as needed; do not build
a general orchestration platform. The coordinator prevents duplicate launches.
Commit generating source before execution and retain exact source fingerprints.
Commit each track independently and integrate sequentially after both locks,
preserving the identity that generated every result.

## 8. Enforce cumulative limits, including verification

Use the fresh owner-authorized campaign ceilings. They are totals across all
researchers and rounds, not per-track allowances. Reserve 10% of fits, CPU,
summed execution-wall time and artifacts for verification/adjudication; split
the remainder equally as opportunity. State integer fit rounding prospectively.
Reserve enough for a meaningful follow-up within the permitted rounds.

Count fixtures, repeats, failed/aborted fits, restarts and fitting tests. Inventory
mandatory regression-suite fits **before** running the suite; include their cost
in the allocation. Do not assume a test suite is free. Use an enforcing job
boundary for stopping; a profiling callback exception alone may disable profiling
while a test runner continues. Preserve any accounting incident and its actual cost.

Predeclare finite diagnostics and count evaluation, audits and recovery attempts.
Record elapsed campaign time and summed job time separately; overlapping jobs
still consume resources. Do not double-count inner fit telemetry already included
in an outer job. Charge artifact copies retained across worktrees/integration and
disclose measurement gaps instead of inventing missing telemetry.

Ceilings are not targets. Historical allocations do not transfer. Do not purchase
compute, change API billing, buy credits or expand the allocation autonomously.
If useful work cannot fit, reduce scope prospectively or present the precise
resource decision to the owner.

## 9. Lock and judge both submissions together

Require the same report structure from each researcher:

1. Frozen hypothesis and predictions.
2. Exact method and deviations.
3. Complete inventory, including failed or stopped runs.
4. All required baselines, outcomes and guardrails.
5. Uncertainty and independent-unit counts.
6. Learning curves and optimization adequacy.
7. Memory, exposure, timing and compute accounting.
8. Reproducibility checks and source fingerprints.
9. Strongest alternative explanation.
10. Conclusions, limitations and proposed follow-up.

Lock both reports and artifact manifests before comparison. A track reaching its
stopping condition submits its partial result. Use neutral labels where practical
without pretending perfect blinding.

The judge evaluates each track separately before comparing, inspects raw evidence,
and independently chooses at least one consequential verification check per track.
Apply the same frozen rubric: execution validity; evidence for the stated claim;
fairness/competence of comparisons; decision value and north-star relevance;
resource efficiency; reproducibility and honest limitations. Do not force a
single score across incomparable objectives.

Allowed conclusions include supported scoped benefit, informative negative,
inconclusive, invalid execution or no justified preference. The judge may request
visible factual clarification or bounded verification from the reserved allocation,
with at most two substantive clarification rounds. New fitting/tuning requires
a prospective follow-up protocol, never a clarification label. Researchers may
rebut with evidence but cannot outvote or replace a disagreeing judge.
Agreement among Astra agents is not empirical replication.

## 10. Use the judge's brief to select useful follow-ups

After adjudication, the judge helps frame the next competition as specified above.
The coordinator records the routing decision and selects the smallest useful
in-scope follow-up pair. Researchers again propose independently, confer, freeze
new protocols and pass preflight before executing.

Useful pairs may test remaining explanations, robustness and a serious alternative,
why both approaches failed, or complementary interventions under a fresh comparison.
Do not automatically elaborate the highest-scoring method or combine ideas because
both researchers contributed. Run one follow-up if only one is useful; stop if
none can change a decision within scope. The judge identifies gaps and constraints
without becoming a competing designer.

Continue authorized in-scope follow-ups without repeated permission requests.
Material architectural changes, new learning/memory contracts, unrelated branches,
confirmation studies, extra rounds or resources require owner direction.

## 11. Checkpoint, resume and prevent drift

Maintain a concise checkpoint in the owning ticket, linking authoritative protocols,
reports and ledgers. Include objective/scope/exclusions and historical gates;
each hypothesis and phase; frozen criteria; allocations and consumption;
source/protocol identities; complete/active/failed/remaining trials; exposure;
consequential collaboration; judge findings and objections; exact next action and
stopping conditions. Update after batches, phase boundaries and before handoff.

After compaction or restart reread the objective, checkpoint and relevant contracts;
verify repository state, processes, artifacts and ledgers; reconcile incomplete
trials before replacement; preserve prior exposure/costs; resume the recorded
action rather than inventing a new objective.

At major decisions ask whether the authorized question remains intact, a convenient
proxy has replaced the capability, criteria or denominators changed after outcomes,
the tracks remain distinct, continuation follows evidence rather than attachment,
and the next result could change a decision. Separate measurements,
interpretations, assumptions and proposals. Summaries navigate evidence; they
do not replace it.

Invalid execution stops dependent interpretation. Preserve partial evidence and
count costs. Correct recoverable engineering defects under reviewed recovery
rules; a software failure is not scientific falsification.

## 12. Commit locally and prepare publication notes only

Commit coherent verified work at protocol, implementation, source-freeze and
reporting milestones. Preserve unrelated user changes and historical evidence.
Follow repository requirements for tests, tickets, provenance and artifact handling.
Each researcher commits its track; the coordinator integrates sequentially.

For substantive findings add a Publication candidate note to the owning report or
ticket: proposed takeaway and significance, supporting evidence/links, limitations
and competing explanations, and checks needed before publication. Notify the
owner. Do not publish, deploy, push remotely or prepare a full blog post without
separate instruction.

## 13. Communicate and finish with a decision

Give concise updates about findings, uncertainty, disagreements and resources.
Avoid raw-log floods or theatrical debate. Continue routine corrections and
authorized work autonomously. Ask only when consequential direction, extra
resources, essential missing information or unresolved scientific disagreement
prevents valid progress. If the judge or account becomes unavailable, preserve
submissions/checkpoint; do not waive adjudication.

Finish with both hypotheses/outcomes and follow-up outcomes; the judge's separate
assessments and comparison; collaboration's contribution; remaining uncertainty
and north-star relevance; actual resources/exposure/tests/commits/artifact links;
publication-candidate notes; and one recommended next decision. Success means
useful evidence and reduced uncertainty, not manufacturing a winner.

## Provenance and example

- [SOAM-112 checkpoint and owner clarifications](../tickets/SOAM-112-paired-optimization-campaign.md).
- [Original campaign contract](GCAP_OPT_CAMPAIGN.md), retained with its historical rules.
- [Final-round contract](GCAP_OPT_ROUND2.md), incorporating the judge's public briefing role.
- [Judge's between-round brief](../reports/gcap-opt-campaign/judge-round2-brief.md).
- [Completed campaign and resource-accounting lesson](../reports/GCAP_OPT_CAMPAIGN.md).

GCAP-D1 and GCAP-OPT are complete. The original initial-pair prescription
(learning-rate decay versus a distinct optimization diagnosis at N=32/M=32)
was executed; it is not the default selection for a new invocation.
