#!/bin/sh
# One existing bounded replay of A modulated ordinary/compatible/unrelated per original bank.
# Reconstruct A's registered donor draw, slot, held-out masks and paired guards from locked data.
# Reconstruct B's eligibility and old ordinary-error opportunity using round-one archived training
# routes, membership tables and old scores only. B has no model or fresh-query execution.
set -eu
export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python scripts/gcap_opt_job.py \
 --id SM2-JUDGE-VERIFY-01 --cwd /Users/spencerneilan/workspace/soam \
 --receipt reports/sparse-modulation-campaign/judge-final/receipt.json \
 --fit-reservation 0 --cpu 180 --wall 360 --memory 1073741824 \
 -- /Users/spencerneilan/workspace/soam/.venv/bin/python reports/sparse-modulation-campaign/judge-final/verify.py
