# Corrective writer publication — November 27, 2026

The owner requested publication of a particularly visual article covering the
improved writer, its significance, biological analogies, future optimizations,
existing work and future research.

- [Teaching a Memory to Remember Both Twins](https://spencerbug.github.io/blog/soam-corrective-memory-writing/)
- [Corrective Memory Writing: Evidence and Limits](https://spencerbug.github.io/research/soam-corrective-memory-writing/)

Public repository `spencerbug/spencerbug.github.io`, commit
`1199b173ca3469c6fff786e6447a538e2a2548e9`, parent
`7da8ef9b7a73146fe5a7496359d83cd60b8cd39d`. Twenty-one explicitly selected files
were published through the GitHub connector with a checked branch-head lease.
All uploaded blob identities match reviewed local Git hashes. The existing blog
checkout was clean and fast-forwarded to the publication commit.

## Contents and scientific review

The article distinguishes complete prototype formation from writing complete
patterns into shared weights. It explains co-occurrence interference, tie
persistence versus restoration, the symmetric margin projection and its replay
cost. It reports 4→32 locally robust pairs and 578→1,018 resolving responses,
alongside the retained-policy loss and all-accepted/half-wrong ambiguity failure.
The stronger lookup control and four exposed development units stay visible.

Visuals include three plots rendered from archived evidence, separate mobile SVG
compositions, downloadable PNG/SVG charts and count CSVs, two explanatory Mermaid
diagrams, and an interactive single-witness trace. The trace switches writer,
retention policy, recorded stage and inspected group; it displays actual stored
states/fields and labels the evaluator-only truth. It runs no trained model.
The future optimization diagram is explicitly a proposal, not measured behavior.

The companion report includes protocols, per-bank guards, exact counts, pair-map
CSV, resource and storage costs, software/source identities, limitations and a
source-digest manifest. Only plotted data and one trace excerpt are published,
not the full raw banks or a runnable source bundle. Historical gates are unchanged.

Primary literature was checked for the external claims: Hopfield (1982),
Diederich/Opper (1987), Crammer et al. (2006), Schapiro et al. (2018),
Benna/Fusi (2016), Alemi et al. (2015), and Mikulasch et al. (2021).
The nearest mathematical precedent is the one-margin Euclidean projection;
the associative-memory precedents preclude a novelty claim for corrective writing.
Human replay evidence is distinguished from computational synaptic/dendritic
models. None is presented as validation of WR1's exhaustive replay, exact symmetry
or global normalization. The optimization discussion promises neither constant
time nor logarithmic memory and includes summary/audit costs.

A distinct editorial review checked that local support did not become a global
basin guarantee, ambiguous sign matches did not become identified recall, full
replay did not become online biological learning, and a favorable retained witness
did not override the failed aggregate retention comparison. Qwen stayed disabled.
No experiment, fit, extra model trajectory or new confidence estimate was run for
publication; closed numerical allocations were not reused.

## Verification

- Jekyll build passed using locked dependencies restored in temporary directories.
  The incidental local-platform lockfile addition was removed; no Gemfile change
  is in the public commit.
- Source-safe MathJax check passed. Browser checks confirmed rendered inline/display
  math, no MathJax errors and both rendered Mermaid diagrams.
- Twelve existing DOM annotation scenarios passed: persistence, drafts, selection,
  editing, export, resolution/deletion, isolation, legacy keys, navigation and themes.
- 211 internal page/asset/anchor references across five pages passed.
- Eight final local Chrome cases passed: article/report, 390/1280 pixels,
  light/dark. All trace controls, writer/policy outcomes, images and annotations
  worked, with no page errors or page-level horizontal overflow.
- Desktop/mobile screenshots were reviewed; chart labels were enlarged through
  separate mobile compositions and outline fonts preserved SVG rendering.
- [Pages deployment](https://github.com/spencerbug/spencerbug.github.io/actions/runs/46056895066)
  and [MathJax validation](https://github.com/spencerbug/spencerbug.github.io/actions/runs/46056896291)
  succeeded for the publication commit.
- All eight live Chrome cases passed, including trace interactions, typeset math,
  both diagrams, images, annotations, themes and no page-level overflow. Both pages
  return HTTP200. All sixteen published assets match their reviewed SHA-256 hashes.
  Live desktop and mobile screenshots were visually reviewed.
- The synchronized blog checkout is clean and all 21 source files match reviewed
  hashes. `uv run python scripts/check_tickets.py` validates 138 tickets;
  `git diff --check` passes.

Reviewed source, renderer, file-hash manifest, browser checks and screenshots remain
under `runs/publications/writer-2026-11-27/`. Publication has no complete resource
telemetry; the public CPU figures describe original WR1/WR2 execution only.

## Research usefulness

The article makes the intervention understandable without suggesting a wholesale
architecture replacement. It connects the positive writing result to its remaining
access/confidence limits, existing corrective-learning literature and testable
future optimizations. Publication selects no successor experiment.
