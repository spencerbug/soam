#!/bin/sh
set -eu
cd /Users/spencerneilan/workspace/soam-sparse-a
PY=/Users/spencerneilan/workspace/soam/.venv/bin/python
exec "$PY" scripts/gcap_opt_job.py --id SM2-A-CHECK-01 --cwd "$PWD" --receipt reports/sparse-modulation-r2-a/check-receipt.json --fit-reservation 0 --cpu 15 --wall 30 --memory 1073741824 -- "$PY" -c 'import sys, torch, pytest; torch.set_num_threads(1); torch.set_num_interop_threads(1); torch.use_deterministic_algorithms(True); sys.exit(pytest.main(["-q", "tests/test_sparse_route_common.py", "tests/test_sparse_route_a.py"]))'
