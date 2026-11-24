"""Independent B audit of recorded predictions, replay order, and hard-target repair."""

import argparse
import hashlib
import json
import runpy
from pathlib import Path

import numpy as np

# The already-locked GCAP-D1 task reconstruction is independent of the scientific runner.
prior = runpy.run_path(str(Path(__file__).resolve().parents[1] / "gcap-opt-b/audit.py"))
rng, reconstruct = prior["rng"], prior["reconstruct"]


def digest(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def independently_deal(source):
    batches = []
    hashes = []
    for start in range(0, len(source), 50):
        block = source[start : start + 50]
        flat = block.flatten()
        target_positions = {}
        for pos, slot in enumerate(flat):
            target_positions.setdefault(slot // 33, []).append(pos)
        ordered = [p for ps in target_positions.values() for p in ps]
        destination = np.array([flat[sorted(ordered[j::50])] for j in range(50)])
        assert np.array_equal(np.sort(flat), np.sort(destination.flatten()))
        counts = np.stack([np.bincount(row // 33, minlength=32) for row in destination])
        assert np.all(np.ptp(counts, axis=0) <= 1)
        hashes.append(digest(np.sort(flat).astype("<i8")))
        batches.append(destination)
    return np.vstack(batches), hashes


def verify_cell(path, bank, screen, queries, validation_queries):
    result = json.loads((path / "result.json").read_text())
    assert result["bank_sha256"] == digest(bank)
    assert result["screen_cues_sha256"] == digest(screen) and result["no_write_verified"]
    ids = np.repeat(np.arange(32), 64)
    with np.load(path / "predictions.npz") as archive:
        prediction = archive["prediction"]
    assert np.isfinite(prediction).all()
    wrong = (prediction >= 0) != (bank[ids] > 0)
    erased = np.sum(wrong & (screen == 0), axis=1)
    visible = np.sum(wrong & (screen != 0), axis=1)
    exact = (~wrong.any(axis=1)).reshape(32, 64)
    distance = ((prediction[:, None] - bank[None]) ** 2).sum(2)
    ident = distance.argmin(1) == ids
    ident &= (distance == distance.min(1, keepdims=True)).sum(1) == 1
    m = result["metrics"]
    assert m["identity_accuracy"] == ident.mean() and m["exact_recall"] == exact.mean()
    assert m["bit_error"] == wrong.mean() and m["worst_association_recall"] == exact.mean(1).min()
    assert np.array_equal(m["per_association_recall"], exact.mean(1))
    assert m["qualifies"] == (
        exact.mean() >= 0.95
        and ident.mean() >= 0.95
        and wrong.mean() <= 0.01
        and exact.sum(1).min() >= 58
    )
    with np.load(path / "aligned.npz") as aligned:
        assert np.array_equal(aligned["ids"], ids)
        assert np.array_equal(aligned["masks"], queries)
        assert np.array_equal(aligned["validation_ids"], np.repeat(np.arange(32), 32))
        assert np.array_equal(aligned["validation_masks"], validation_queries)
        assert np.array_equal(aligned["erased"], erased)
        assert np.array_equal(aligned["visible"], visible)
        val = aligned["validation_correct"].reshape(32, 32).sum(1)
    return result, {
        "exact": exact,
        "erased": erased.reshape(32, 64),
        "visible": visible.reshape(32, 64),
        "val": val,
    }


def paired(anchor, candidate):
    a, b = anchor["exact"], candidate["exact"]
    repaired, lost, failed = ~a & b, a & ~b, ~a & ~b
    rows = []
    for i in range(32):
        row = {
            "target": i,
            "anchor_exact": int(a[i].sum()),
            "candidate_exact": int(b[i].sum()),
            "repairs": int(repaired[i].sum()),
            "losses": int(lost[i].sum()),
            "both_wrong": int(failed[i].sum()),
            "net": int(repaired[i].sum() - lost[i].sum()),
            "expected_both_wrong_at_marginals": float((~a[i]).sum() * (~b[i]).sum() / 64),
            "threshold_crossing": int(b[i].sum() >= 58) - int(a[i].sum() >= 58),
            "anchor_validation_correct": int(anchor["val"][i]),
            "candidate_validation_correct": int(candidate["val"][i]),
        }
        for label, arm in (("anchor", anchor), ("candidate", candidate)):
            for kind in ("erased", "visible"):
                row[f"{label}_{kind}_errors"] = int(arm[kind][i].sum())
        for tag, event, arm in (("repairs", repaired[i], anchor), ("losses", lost[i], candidate)):
            e, v = arm["erased"][i] > 0, arm["visible"][i] > 0
            for typ, mask in (("missing_only", e & ~v), ("visible_only", v & ~e), ("mixed", e & v)):
                row[f"{typ}_{tag}"] = int((event & mask).sum())
        assert row["net"] == row["candidate_exact"] - row["anchor_exact"]
        rows.append(row)
    hard = sorted(range(32), key=lambda i: (anchor["val"][i], i))[:8]
    mirror = sorted(range(32), key=lambda i: (candidate["val"][i], i))[:8]

    def group(ids):
        return {
            "ids": ids,
            "positive": sum(rows[i]["net"] > 0 for i in ids),
            "anchor_wrong_targets": sum(rows[i]["anchor_exact"] < 64 for i in ids),
            **{
                key: sum(rows[i][key] for i in ids)
                for key in (
                    "repairs",
                    "losses",
                    "net",
                    "anchor_exact",
                    "candidate_exact",
                    "both_wrong",
                    "expected_both_wrong_at_marginals",
                    "anchor_erased_errors",
                    "candidate_erased_errors",
                    "anchor_visible_errors",
                    "candidate_visible_errors",
                )
            },
        }

    return {
        "rows": rows,
        "all": group(list(range(32))),
        "hard": group(hard),
        "mirror": group(mirror),
        "complement": group([i for i in range(32) if i not in hard]),
        "hard_mirror_intersection": sorted(set(hard) & set(mirror)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anchors", type=Path, required=True)
    parser.add_argument("--treatment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ledgers, configs, sources = {}, {}, {}
    for name, loc in (("anchor", args.anchors), ("balanced", args.treatment)):
        ledger = json.loads((loc / "ledger.json").read_text())
        assert ledger["repeat_exact"] and all(x["status"] == "complete" for x in ledger["sessions"])
        config = ledger["config"].copy()
        assert config.pop("fixture_root") == (24112493 if name == "anchor" else 24112494)
        ledgers[name], configs[name], sources[name] = ledger, config, ledger["source_fingerprint"]
        src = json.loads((loc / "source.json").read_text())
        assert src["fingerprint"] == sources[name]
        for file, sha in src["hashes"].items():
            assert hashlib.sha256((loc / "source" / file).read_bytes()).hexdigest() == sha
    assert configs["anchor"] == configs["balanced"] and sources["anchor"] == sources["balanced"]
    all_records, comparisons = {}, {}
    for root in (24112403, 24112404):
        bank, mask_coords, _, fixed_masks, screen = reconstruct(root)
        perms = [rng(root, i, "mask_partition").permutation(1820) for i in range(32)]
        queries = np.concatenate(
            [
                rng(root, i, "screen", "masks").choice(p[1200:], 64, replace=False)
                for i, p in enumerate(perms)
            ]
        )
        validation_queries = np.concatenate(
            [
                rng(root, i, "validation", "masks").choice(p[600:1200], 32, replace=False)
                for i, p in enumerate(perms)
            ]
        )
        source = rng(root, 32, 32, "presentations").integers(0, 1056, size=(1200, 32))
        balanced, block_hashes = independently_deal(source)
        gate_data = {}
        for name, loc in (("anchor", args.anchors), ("balanced", args.treatment)):
            for row in ledgers[name]["inventory"]:
                if (
                    row["phase"] != "screen"
                    or row["root"] != root
                    or row["arm"] not in (name, "bank")
                ):
                    continue
                key = row["id"]
                path = loc / key
                receipt = ledgers[name]["trials"][key]
                assert receipt["status"] == "complete"
                for filename, sha in receipt["artifacts"].items():
                    assert hashlib.sha256((path / filename).read_bytes()).hexdigest() == sha
                result, data = verify_cell(path, bank, screen, queries, validation_queries)
                assert result["source_fingerprint"] == sources[name]
                all_records[key] = result
                fit = result["fit"]
                if fit:
                    assert fit["source_batches"]["ordered_sha256"] == digest(source.astype("<i8"))
                    assert fit["block_multiset_hashes"] == block_hashes and len(block_hashes) == 24
                    delivered = balanced if name == "balanced" else source
                    with np.load(path / "presentation-slots.npz") as archive:
                        assert np.array_equal(archive["source"], source)
                        assert np.array_equal(archive["delivered"], delivered)
                    ids, slots = np.divmod(delivered.ravel(), 33)
                    clean = slots == 32
                    masked = np.flatnonzero(~clean)
                    masks = np.full(len(ids), -1, dtype=np.int64)
                    masks[masked] = fixed_masks[ids[masked], slots[masked]]
                    cues = bank[ids].copy()
                    cues[masked[:, None], mask_coords[masks[masked]]] = 0
                    assert fit["exposure"]["pattern_mask"] == digest(
                        np.column_stack((ids, masks)).astype("<i8")
                    )
                    assert fit["exposure"]["pattern_clean"] == digest(
                        np.column_stack((ids, clean)).astype("<i8")
                    )
                    assert fit["exposure"]["cues"] == digest(cues)
                    assert fit["delivered_batches"]["ordered_sha256"] == digest(
                        delivered.astype("<i8")
                    )
                    assert (
                        fit["source_batches"]["per_block_target_counts"]
                        == fit["delivered_batches"]["per_block_target_counts"]
                    )
                    selected = min(fit["validation_history"], key=lambda row: row["loss"])
                    assert (
                        selected["update"] == fit["selected_update"]
                        and selected["loss"] == fit["best_loss"]
                    )
                    assert selected["exact_recall"] == data["val"].sum() / 1024
                if row["model"] == "GATE":
                    gate_data[name] = data
        contrast = paired(gate_data["anchor"], gate_data["balanced"])
        left = all_records[f"R2-A-GATE-anchor-{root}"]
        right = all_records[f"R2-B-GATE-balanced-{root}"]
        assert (
            left["streams"] == right["streams"]
            and left["fit"]["initial_parameter_hash"] == right["fit"]["initial_parameter_hash"]
        )
        assert left["fit"]["training_cue_sha256"] == right["fit"]["training_cue_sha256"]
        assert left["fit"]["validation_cue_sha256"] == right["fit"]["validation_cue_sha256"]
        lm, rm = left["metrics"], right["metrics"]
        common = {
            "practical_gain": contrast["all"]["net"] >= 41,
            "lower_bce": right["fit"]["best_loss"] < left["fit"]["best_loss"],
            "worst_guard": rm["worst_association_recall"]
            >= lm["worst_association_recall"] - 1 / 64,
            "ber_guard": rm["bit_error"] <= lm["bit_error"] + 0.001,
        }
        hard = contrast["hard"]
        possible = 512 - hard["anchor_exact"] >= 16 and hard["anchor_wrong_targets"] >= 6
        specific = {
            "sufficient_opportunity": possible,
            "six_improve": hard["positive"] >= 6,
            "net_repair_16": hard["net"] >= 16,
        }
        contrast.update(
            common=common,
            specific=specific,
            common_pass=all(common.values()),
            joint_mechanism_pass=all(common.values()) and all(specific.values()),
            qualifies=rm["qualifies"],
        )
        comparisons[str(root)] = contrast
    assert len(all_records) == 16
    args.output.write_text(
        json.dumps(
            {
                "source_fingerprint": sources["anchor"],
                "source_config": configs["anchor"],
                "comparisons": comparisons,
                "records": all_records,
            },
            sort_keys=True,
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
