"""Zero-build custody tests for the completed, integrated PB1 evidence."""

import hashlib
import json
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
ROOTS = ["PB1-fixture"] + [f"PB1-bank{n:02}" for n in range(1, 5)]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def test_each_shared_bank_built_and_sealed_once():
    cue_fingerprints = []
    for batch, roots in (("F", ROOTS[:1]), ("D", ROOTS[1:])):
        ticket = read(CAMPAIGN / "shared-jobs" / f"PB1-S-{batch}" / "job.json")
        assert ticket["status"] == "complete"
        assert len(ticket["attempts"]) == 5 * len(roots)
        for root in roots:
            base = CAMPAIGN / "shared" / root
            bank = read(base / "receipt.json")
            assert bank["clean_exact"] == bank["clean_acquisition_bindings"] == 32
            assert bank["counts"]["prefix_trajectories"] == 128
            assert bank["counts"]["stage2_projections"] == 1040
            assert bank["counts"]["context_feature_updates"] == 8320
            for name, info in bank["artifacts"].items():
                assert digest(base / name) == info["sha256"]
            cue_fingerprints.append(bank["array_hashes"]["parameters.npz/W"])
    assert len(set(cue_fingerprints)) == len(ROOTS)


def test_paired_source_and_observation_identity():
    for batch, roots in (("F", ROOTS[:1]), ("D", ROOTS[1:])):
        a, b = [read(CAMPAIGN / "releases" / f"PB1-{arm}-{batch}.json") for arm in ("A", "B")]
        assert a["roots"] == b["roots"] == roots
        assert a["caps"]["builds"] == b["caps"]["builds"] == 0
        assert a["shared_receipts"] == b["shared_receipts"]
        assert a["protocol_sha256"] == b["protocol_sha256"]
        for name in ("soam/passive_branch_lanes.py", "soam/passive_branch_common.py"):
            assert a["source_hashes"][name] == b["source_hashes"][name]
        for root in roots:
            assert digest(CAMPAIGN / "shared" / root / "receipt.json") == a["shared_receipts"][root]
