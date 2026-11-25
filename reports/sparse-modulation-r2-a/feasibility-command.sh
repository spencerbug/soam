#!/bin/sh
set -eu
cd /Users/spencerneilan/workspace/soam-sparse-a
/Users/spencerneilan/workspace/soam/.venv/bin/python scripts/gcap_opt_job.py --id SM2-A-FEASIBILITY-01 --cwd /Users/spencerneilan/workspace/soam-sparse-a --receipt reports/sparse-modulation-r2-a/feasibility-receipt.json --fit-reservation 0 --cpu 5 --wall 15 --memory 1073741824 -- /Users/spencerneilan/workspace/soam/.venv/bin/python reports/sparse-modulation-r2-a/feasibility.py
