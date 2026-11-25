#!/bin/sh
# SM1-JUDGE-VERIFY-01. From the integrated main repository root. One invocation only.
# Rescore locked arrays, inspect shared controls and exact repeats, raw Jaccard/slot quotas,
# and rerun only A and B ordinary selected inference on each of the two 1,536-cue M24 screens.
set -eu
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python scripts/gcap_opt_job.py \
  --id SM1-JUDGE-VERIFY-01 --cwd /Users/spencerneilan/workspace/soam \
  --receipt reports/sparse-modulation-campaign/judge/verification-receipt.json \
  --fit-reservation 0 --cpu 180 --wall 360 --memory 1073741824 \
  -- /Users/spencerneilan/workspace/soam/.venv/bin/python reports/sparse-modulation-campaign/judge/verify.py
