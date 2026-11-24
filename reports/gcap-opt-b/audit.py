"""Re-score saved GCAP-OPT outputs and reconstruct exposure, without fitting or inference."""

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def rng(*parts):
    key = "/".join(map(str, ("gcap-dev-v1", *parts))).encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % 2**63)


def reconstruct(root):
    stream = rng(root, "patterns")
    bank = []
    for _ in range(100000):
        candidate = 2 * stream.integers(0, 2, size=16) - 1
        if all(np.count_nonzero(candidate != old) >= 6 for old in bank):
            bank.append(candidate)
        if len(bank) == 32:
            break
    assert len(bank) == 32
    bank = np.asarray(bank, dtype=np.float64)
    masks = np.asarray(list(combinations(range(16), 4)))
    partitions = np.stack([rng(root, j, "mask_partition").permutation(1820) for j in range(32)])
    original = np.stack(
        [
            rng(root, j, "train", "masks").choice(p[:600], 32, replace=False)
            for j, p in enumerate(partitions)
        ]
    )
    queries = np.stack(
        [
            rng(root, j, "screen", "masks").choice(p[1200:], 64, replace=False)
            for j, p in enumerate(partitions)
        ]
    )
    screen = np.repeat(bank, 64, axis=0)
    screen[np.arange(len(screen))[:, None], masks[queries.reshape(-1)]] = 0
    return bank, masks, partitions[:, :600], original, screen


def exposure(root, arm, bank, coords, pool, original):
    slots = rng(root, 32, 32, "presentations")
    extra = rng(root, "gcap-opt-b", "coverage_draws")
    hashes = {name: hashlib.sha256() for name in ["pattern_clean", "pattern_mask", "cues"]}
    seen = [set() for _ in bank]
    clean_count = 0
    for _ in range(1200):
        ids, slot = np.divmod(slots.integers(0, 32 * 33, size=32), 33)
        clean = slot == 32
        rows = np.flatnonzero(~clean)
        clean_count += int(clean.sum())
        actual = np.full(32, -1, dtype=np.int64)
        if arm == "constant":
            actual[rows] = original[ids[rows], slot[rows]]
        else:
            actual[rows] = pool[ids[rows], extra.integers(600, size=len(rows))]
        cues = bank[ids].copy()
        cues[rows[:, None], coords[actual[rows]]] = 0
        hashes["pattern_clean"].update(np.column_stack((ids, clean)).astype("<i8").tobytes())
        hashes["pattern_mask"].update(np.column_stack((ids, actual)).astype("<i8").tobytes())
        hashes["cues"].update(cues.tobytes())
        for index, mask in zip(ids, actual, strict=True):
            seen[index].add(int(mask))
    return {
        **{k: h.hexdigest() for k, h in hashes.items()},
        "clean_presentations": clean_count,
        "distinct_records_including_clean": sum(map(len, seen)),
        "distinct_erased_masks_per_target": [len(s - {-1}) for s in seen],
    }


def audit_result(path, row, bank, screen, expected_exposure):
    saved = json.loads((path / "result.json").read_text())
    ids = np.repeat(np.arange(32), 64)
    assert saved["bank_sha256"] == sha_bytes(bank.tobytes())
    assert saved["screen_cues_sha256"] == sha_bytes(screen.tobytes())
    assert saved["no_write_verified"]
    with np.load(path / "predictions.npz") as data:
        decoded = data["prediction"]
        assert np.isfinite(decoded).all()
        wrong = (decoded >= 0) != (bank[ids] > 0)
        exact = ~wrong.any(axis=1)
        distances = ((decoded[:, None] - bank[None]) ** 2).sum(axis=2)
        unique = (distances == distances.min(1, keepdims=True)).sum(1) == 1
        score = {
            "exact_recall": float(exact.mean()),
            "bit_error": float(wrong.mean()),
            "identity_accuracy": float(((distances.argmin(1) == ids) & unique).mean()),
            "worst_association_recall": float(exact.reshape(32, 64).mean(1).min()),
        }
        for key, value in score.items():
            assert saved["metrics"][key] == value
        assert np.array_equal(
            saved["metrics"]["per_association_recall"], exact.reshape(32, 64).mean(1)
        )
        if row["model"] != "BANK":
            for name, mask in (("erased", screen == 0), ("visible", screen != 0)):
                parts = saved["diagnostics"]["screen_bit_partitions"][name]
                assert parts["wrong"] == int(wrong[mask].sum()) and parts["count"] == int(
                    mask.sum()
                )
                assert parts["ber"] == float(wrong[mask].mean())
            for key, value in expected_exposure.items():
                assert saved["exposure"][key] == value, key
            history = saved["fit"]["validation_history"]
            selected = min(history, key=lambda p: p["loss"])
            assert selected["update"] == saved["fit"]["selected_update"]
            assert selected["loss"] == saved["diagnostics"]["validation"]["loss"]
            assert selected["exact_recall"] == saved["diagnostics"]["validation"]["exact_recall"]
    return saved


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--shared", required=True, type=Path)
    p.add_argument("--coverage", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    records, fingerprints, inventories = {}, set(), {}
    contracts, source_lists = {}, {}
    for arm, directory in (("constant", args.shared), ("coverage", args.coverage)):
        ledger = json.loads((directory / "ledger.json").read_text())
        assert ledger["repeat_exact"] and all(x["status"] == "complete" for x in ledger["sessions"])
        fingerprints.add(ledger["source_fingerprint"])
        config = ledger["config"].copy()
        fixture_root = config.pop("fixture_root")
        assert fixture_root == (24112491 if arm == "constant" else 24112492)
        contracts[arm] = config
        source = json.loads((directory / "source.json").read_text())
        source_lists[arm] = source["hashes"]
        assert source["fingerprint"] == ledger["source_fingerprint"]
        assert source["dtype"] == "float64" and source["device"] == "cpu"
        assert source["torch_threads"] == source["interop_threads"] == 1 and source["deterministic"]
        assert set(source["thread_environment"].values()) == {"1"}
        for name, digest in source["hashes"].items():
            assert sha_bytes((directory / "source" / name).read_bytes()) == digest
        inventories[arm] = {
            "sessions": ledger["sessions"],
            "preflight": ledger["preflight"],
            "trial_count": len(ledger["trials"]),
        }
        for root in (24112401, 24112402):
            bank, masks, pools, fixed, screen = reconstruct(root)
            expected = exposure(root, arm, bank, masks, pools, fixed)
            for row in ledger["inventory"]:
                if (
                    row["root"] != root
                    or row["phase"] != "screen"
                    or row["arm"] not in (arm, "bank")
                ):
                    continue
                label = row["id"]
                receipt = ledger["trials"][label]
                assert receipt["status"] == "complete"
                base = directory / label
                for name, sha in receipt["artifacts"].items():
                    assert sha_bytes((base / name).read_bytes()) == sha
                result = audit_result(base, row, bank, screen, expected)
                assert result["source_fingerprint"] == ledger["source_fingerprint"]
                records[label] = result
    assert len(fingerprints) == 1 and len(records) == 26
    assert contracts["constant"] == contracts["coverage"]
    assert source_lists["constant"] == source_lists["coverage"]
    pairs = []
    for root in (24112401, 24112402):
        for model in ("GATE", "MOD", "FLAT", "RNN", "RNN2", "FF"):
            left = records[f"R1-A-{model}-constant-{root}"]
            right = records[f"R1-B-{model}-coverage-{root}"]
            assert (
                left["fit"]["initial_parameter_hash"] == right["fit"]["initial_parameter_hash"]
                and left["exposure"]["pattern_clean"] == right["exposure"]["pattern_clean"]
                and left["fit"]["presentations_sha256"] == right["fit"]["presentations_sha256"]
                and left["fit"]["validation_cues_sha256"] == right["fit"]["validation_cues_sha256"]
            )
            assert left["exposure"]["pattern_mask"] != right["exposure"]["pattern_mask"]
            delta = {
                key: right["metrics"][key] - left["metrics"][key]
                for key in (
                    "exact_recall",
                    "worst_association_recall",
                    "bit_error",
                    "identity_accuracy",
                )
            }
            dl, dr = left["diagnostics"], right["diagnostics"]
            common = {
                "exact_gain": delta["exact_recall"] >= 0.02,
                "lower_bce": dr["validation"]["loss"] < dl["validation"]["loss"],
                "worst_guard": delta["worst_association_recall"] >= -1 / 64,
                "ber_guard": delta["bit_error"] <= 0.001,
            }
            specific = {
                "nondecreasing_worst": delta["worst_association_recall"] >= 0,
                "smaller_gap": dr["practice_minus_validation_exact"]
                < dl["practice_minus_validation_exact"],
                "higher_validation": dr["validation"]["exact_recall"]
                > dl["validation"]["exact_recall"],
                "nonworsening_erased_ber": dr["screen_bit_partitions"]["erased"]["ber"]
                <= dl["screen_bit_partitions"]["erased"]["ber"],
            }
            pairs.append(
                {
                    "model": model,
                    "root": root,
                    "deltas": delta,
                    "common_components": common,
                    "mechanism_components": specific,
                    "common_signal": all(common.values()),
                    "coverage_evidence": all(common.values()) and all(specific.values()),
                    "usable": right["metrics"]["qualifies"],
                }
            )
    output = {
        "source_fingerprint": fingerprints.pop(),
        "inventory": inventories,
        "effective_config": contracts["constant"],
        "config_difference_excluded": {"fixture_root": [24112491, 24112492]},
        "paired": pairs,
        "records": records,
    }
    args.output.write_text(json.dumps(output, sort_keys=True, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
