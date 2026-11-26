"""Read-only custody regression for the two integrated SOAM-127 submissions."""

import hashlib
import json
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
REPORTS = CAMPAIGN.parent
ROOTS = ("fixture00", "bank01", "bank02", "bank03", "bank04")


def record(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def test_shared_corpus_and_source_receipts():
    seeds = []
    hashes = []
    for root in ROOTS:
        directory = CAMPAIGN / "shared" / root
        bank = record(directory / "receipt.json")
        hashes.append(bank["array_hashes"]["clean_codes"])
        for block in bank["seed_namespaces"].values():
            seeds.extend(block if isinstance(block, list) else [block])
        assert bank["masked_training_views"] == 0
        assert bank["distinct_keys"] == 16 and bank["clean_bindings"] == 32
        for name, info in bank["artifacts"].items():
            assert digest(directory / name) == info["sha256"]
    assert len(set(seeds)) == len(seeds)
    assert len(set(hashes)) == len(ROOTS)


def test_both_locked_readers_used_the_same_immutable_evidence():
    for root in ROOTS:
        batch = "F" if root == "fixture00" else "D"
        shared = CAMPAIGN / "shared" / root / "receipt.json"
        a = REPORTS / "cue-assist-a" / "raw" / f"SC1-A-{batch}" / root
        b = REPORTS / "cue-assist-b" / "raw" / f"SC1-B-{batch}" / root
        first = record(a / "result.json")
        second = record(b / "scores.json")
        sealed = record(b / "pre-score.json")
        original = record(shared)
        assert first["shared_receipt_sha256"] == second["shared_receipt_sha256"] == digest(shared)
        assert (
            first["upstream_array_hashes"]
            == second["shared_array_hashes"]
            == original["array_hashes"]
        )
        assert digest(a / "arms.npz") == first["arm_file_sha256"]
        assert digest(b / "arms.npz") == sealed["sha256"]
        assert sealed["stage_hashes"] == second["no_write_hashes_after"]
        assert set(sealed["ordinary_input_fields"]) == {"clean_codes", "decoder", "h", "x"}
        assert second["cached_clean_exact_per_context"] == [16, 16]
