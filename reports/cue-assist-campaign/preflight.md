# SOAM-127 numerical preflight

The owner approved the fresh allocation after checking storage. The root labels are fixture00 for engineering, and bank01 through bank04 for scored development, in the separate SOAM-127/cue-assist-v1 namespace. Key construction, payload sampling, previously unseen masks and the acquisition permutation have separate named random streams. Scoring rows use a fixed order. Pure readers receive sensory arrays without row IDs. Scored banks have zero prior exposure. No numerical library defaults may silently select an accelerator. The existing one-job resource supervisor caps the process tree and supplies one-thread BLAS/OpenMP settings. There are no simulator subprocesses, loader workers or local inference.

| Job | Physical builds reserved | CPU s | Summed wall s | Scope |
| --- | ---: | ---: | ---: | --- |
| SC1-S-F | 1 | 15 | 30 | Generate fixture, acquire decoder, verify all 32 clean labels |
| SC1-A-F | 1 | 30 | 60 | Symmetric fixture, one/full with each input, inspect trajectory and source guards |
| SC1-B-F | 1 | 30 | 60 | Lookup fixture, raw and lookup with each input, check exact solvability and collisions |
| SC1-S-D | 4 | 30 | 60 | Materialize four immutable development banks and receivers |
| SC1-A-D | 4 | 100 | 200 | One acquisition per bank, score four symmetric reads |
| SC1-B-D | 4 | 100 | 200 | One acquisition per bank, score four raw/lookup reads |
| SC1-A-R, SC1-B-R | 0 | 25 each | 50 each | Read-only bank/guard summaries, up to one pass per submitted raw package |
| Engineering recovery | Up to 5 total | Residual nonreserve | Residual nonreserve | Register a specific job before launch. Preserve attempts, source and exposure. |
| Independent verification | Up to 4 total | 60 total | 120 total | Judge-selected checks and reproducibility, fixed source and banks. Up to two clarification rounds. |

These rows set maximum booked costs per job. Charge actual supervisor CPU and wall. The common jobs cost half to each researcher. Development and fixture jobs use at most 1 GiB each. Run a maximum of one A and one B process tree together. A fixture comprises 384 distinct earlier/current observations with two contexts, just as one development bank does. Each research track gets exactly 1,536 physical two-block decoder calls per bank, 3,072 labeled outputs. B gets 768 full codebook scans per bank. A gets 768 trajectories per bank, at most 23,040 free-group visits. A first/full pair shares the first sweep. The common job evaluates 16 clean codes per bank and caches the two outputs, for 32 labels. No fitting or acquiring a new bank solely to generate a report. The separate analysis and independent verification allocations cover enumeration of persisted outputs.

Existing historical tests and their populated fixtures were inventoried in earlier campaigns. This campaign adds isolated source files. Static checks, source identity and new registered engineering fixtures exercise the changed entry points. The full historical suite would exceed the new allocation. No unrelated source change is in scope.

The raw files, track working copies, git objects and retained integrated copies share a 128 MiB envelope. The two sparse worktrees initially account for approximately 11.4 MiB together. Keep shared bank arrays in one coordinator-owned location. Record actual paths, physical/archive sizes and measurement limits at close. Historical files are excluded from consumption. Inspect process-tree RSS with the existing supervisor and check system memory pressure, load, disk and thermal signals at release and after the concurrent batch. The one-second sampling interval can miss peaks and count shared resident pages twice. Concurrent timings describe observed consumption only.
