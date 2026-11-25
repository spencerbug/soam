#!/bin/sh
set -eu
cd /Users/spencerneilan/workspace/soam-sparse-a
PY=/Users/spencerneilan/workspace/soam/.venv/bin/python
exec "$PY" scripts/gcap_opt_job.py --id SM2-A-DIAGNOSTIC-01 --cwd "$PWD" --receipt reports/sparse-modulation-r2-a/diagnostic-receipt.json --fit-reservation 0 --cpu 120 --wall 240 --memory 1073741824 -- "$PY" -m soam.sparse_modulation.route_diag_a --output reports/sparse-modulation-r2-a/archive
