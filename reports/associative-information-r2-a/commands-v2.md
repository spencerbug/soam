# AI2-A final read experiment commands

Main launches each command through the existing bounded supervisor from the A worktree. Set PYTHONPATH to that absolute worktree and PYTHONDONTWRITEBYTECODE=1. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1 before process start. No bare pytest invocation, external profiler or repeated job.

```sh
/Users/spencerneilan/workspace/soam/.venv/bin/python -m soam.associative_information.read_weight_a check --release "$CHECK_RELEASE"
/Users/spencerneilan/workspace/soam/.venv/bin/python -m soam.associative_information.read_weight_a weight --release "$WEIGHT_RELEASE"
```

The central immutable JSON release supplies campaign SOAM-122, track A, protocol_version 2, phase check/weight, job_id AI2-A-CHECK/AI2-A-WEIGHT, numerical_release true, approved_allocation AI-72-2026-11-25, fits 0 and exact cpu_seconds/wall_seconds/memory_bytes/artifact_bytes from execution-v2.json. Supply generating_commit (exact isolated checkout HEAD), expected_worktree/expected_python, source_hashes relative path → SHA-256 and source_fingerprint equal to SHA-256 of the compact key-sorted JSON source_hashes mapping. The observed commit and module roots are recorded. Release receipts and outputs are outside that source hash recursion. Main retains the central release and external supervisor receipt, including aborted invocations.

The original archive home is the canonical A location in tracked archive-custody.json. Outputs use an exclusive sibling R2-A/job_id directory, with exclusive attempt reservation and finite counters; a completed, identically source-hashed check is required for science. Per science root exactly one NPZ archives alternative int32 votes and int8 signs in flat/square order, original query order. The archive also contains counts.npy, outcomes.json and attempt.json with artifact hashes and resource metadata. Original archive input hashes are verified before reads; original in-memory counters and state file are checked again afterward. Full gated evaluation follows sealing of four NPZ files. Neither Git nor the A worktree stores another copy of the raw archive. On receipt-only failure, preserve incomplete outcomes and all costs.
