# WR2 prespecified failure: a correct seed is lost under partial context

Bank01, final row **q=96**, prefix **p=48**, context **c=1**, member **6**, twin **15**.
This is the first corrective-restart resolving accepted-wrong response in frozen
bank/row/context order. Groups and feature bits are zero-based; categorical symbols
are 1–4, with 0 for missing. The stored `categories` array uses zero-based symbols.

Clean cue: `[4,2,2,1,4,3,2,1,2,2,4,4,3,1,4,2]`.
G1 hides groups 2,3,5,9,12,15. G2 reveals symbol 2 in groups 2 and 9.
The combined observation uniquely identifies the target in the acquired library;
groups 3,5,12,15 are still unobserved. No clean cue is supplied to inference.

## Corrective restart: wrong local completion

The ordinary pivot is group 12. Its fields from observations alone, ordered by
symbols 1–4, are
`[0.10058403015136719,0.04993247985839844,0.44603729248046875,0.5212783813476562]`.
Thus lane 0 seeds symbol 4; lane 1 seeds the correct symbol 3. These are normal
top-two seeds, not diagnostic truth assistance.

Lane 1 visits groups 15,12,5,3. It first restores group15=2. At its first visit to
group12, groups3 and5 are still blank. Fields are
`[0.061801910400390625,0.038288116455078125,0.5400075912475586,0.5627603530883789]`.
Symbol4 strictly exceeds the current symbol3, so the frozen rule changes 3→4.
Group5 then prefers wrong symbol2 (.6285591125488281) over target3
(.540043830871582). Group3 prefers wrong symbol4 (.836085319519043) over target1
(.6561689376831055). Lane0, using ascending visits, reaches the same wrong state.

Both terminals are `[4,2,2,4,4,2,2,1,2,2,4,4,4,1,4,2]`, wrong in groups3,5,12.
On sweep2, group12 fields are
`[0.06947135925292969,0.01990222930908203,0.4732646942138672,0.8459310531616211]`;
the erroneous symbol4 persists. This trace does not test further sweeps or prove
a global basin statement. It does show how missing groups invalidate the
fifteen-correct-groups premise behind WR1's singleton guarantee.

Held-out-observation support scores tie at .006771087646484375, so the two identical
wrong candidates are averaged. Neither lane contains the correct feature vector.
At feature bit1 the drive is −.24430108086641783 although the target is positive.
The first output is −.4531062818821294, the fourth −.6575426500222759. Bits1,3,4,9,15
are wrong; the final minimum magnitude .5949657419403058 exceeds .5, so the
response is accepted. The wrong cue enters the feature stage; settling does not
repair it. The selected trace shows no correct feature vector being destroyed.

## Same case under all four arms

| Arm | Final candidate behavior | Context1 result |
| --- | --- | --- |
| Old restart | Both cues wrong only at group3 (symbol4 instead of1); support .8125/.8125 | Wrong bit1; minimum magnitude .086492, rejected |
| Old retain | Same final candidates/support as old restart | Same wrong rejected response |
| Corrective restart | Both cues wrong at groups3,5,12; support .006771/.006771 | Five wrong bits, accepted |
| Corrective retain | Lane1 preserves the exact G1 memory, lane0 stays wrong; support .006771/1.067930 | Lane1 selected, exact accepted response |

With the correct retained lane, group12 fields are
`[-0.001026153564453125,0.08542728424072266,0.9122905731201172,0.38697338104248047]`.
Here symbol3 wins comfortably: this is the same W operating with a different
state of the other groups. It illustrates the distinction between local storage
and access from incomplete evidence. Retention repairs this case but performs
worse overall; this witness cannot overturn the frozen aggregate comparison.

## Replay addresses and checks

Immutable inputs: PB1-bank01 `parameters.npz` D/R and `observations.npz` x[48],h[96];
WR1-D1 `weights.npz` W. Output arrays are in
[raw/WR2-D1](raw/WR2-D1): each writer's prefix row48 and retain/restart row96.
`states[lane,sweep,group]`, `visit_fields[lane,sweep,group,symbol]`,
`support_fields`, `scores`, `weights`, `drive[lane,c,bit]`,
`feature_states[lane,c,t,bit]` and `feature_fields` retain every computation stage.
[DAG](raw/WR2-D1/dag.json) records the original dependency template and distinct
writer/prefix/terminal sources. [Description](description.json) contains this
case's observations, evaluator-only truth and all six archived traces as JSON.

[verify.py](verify.py) independently reconstructed this prefix and restart path
with scalar categorical fields and four explicit feature updates; cue traces
matched exactly and feature traces passed the frozen tolerance. Its eight selected
paths are listed in [verification.json](verification.json). Exact bank01 repeat and
old-W baseline replay also passed. Re-running inference would require a fresh
allocation; the stored JSON and arrays can be inspected without executing a model.
