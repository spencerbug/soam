"""Audit sealed compiler certificates, model predictions, exposure and aligned outcomes. No fitting."""

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np

MASKS = np.asarray(list(combinations(range(16), 4)))
MODELS = ("B-competitive", "B-local", "B-permuted", "B-route-ff", "RNN20", "FF20", "BANK")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def seed(domain, *parts):
    return (
        int.from_bytes(
            hashlib.sha256("/".join(map(str, (domain, *parts))).encode()).digest()[:8], "little"
        )
        % 2**63
    )


def read(path):
    return json.loads(path.read_text())


def bank_data(root):
    rng = np.random.default_rng(seed("gcap-dev-v1", root, "patterns"))
    selected = []
    for _ in range(100000):
        pattern = 2 * rng.integers(0, 2, 16) - 1
        if all(np.count_nonzero(pattern != old) >= 6 for old in selected):
            selected.append(pattern)
        if len(selected) == 24:
            return np.asarray(selected, dtype=np.float64)
    raise RuntimeError("Corpus is not reconstructible")


def cues(bank, root, split):
    ids, masks = [], []
    n = {"train": 32, "validation": 32, "screen": 64}[split]
    which = {"train": slice(0, 600), "validation": slice(600, 1200), "screen": slice(1200, None)}[
        split
    ]
    for j in range(len(bank)):
        partition = np.random.default_rng(
            seed("gcap-dev-v1", root, j, "mask_partition")
        ).permutation(1820)
        chosen = (
            np.random.default_rng(seed("gcap-dev-v1", root, j, split, "masks"))
            .choice(partition[which], n, replace=False)
            .tolist()
        )
        if split == "train":
            chosen.append(-1)
        ids.extend([j] * len(chosen))
        masks.extend(chosen)
    ids, masks = np.asarray(ids, dtype=np.int64), np.asarray(masks, dtype=np.int64)
    x = bank[ids].copy()
    corrupt = np.flatnonzero(masks != -1)
    x[corrupt[:, None], MASKS[masks[corrupt]]] = 0
    return x, ids, masks


def addresses(x):
    rng = np.random.default_rng(seed("sm-cap-v1", 25112599, "B-F16", "projection"))
    q, r = np.linalg.qr(rng.normal(size=(16, 16)))
    q *= np.where(np.diag(r) < 0, -1, 1)
    return ((x @ q[:4].T >= 0) * np.array([1, 2, 4, 8])).sum(1)


def verify_compiler(folder, root, bank, train):
    cert = read(folder / "certificate.json")
    table = np.load(folder / "table.npy", allow_pickle=False)
    with np.load(folder / "scores.npz") as data:
        score = data["quantized"]
        assert np.array_equal(data["training_codes"], addresses(train[0]))
        assert np.array_equal(data["code_counts"], np.bincount(addresses(train[0]), minlength=16))
    assert cert["root"] == root and cert["bank_sha256"] == sha(bank.tobytes())
    assert cert["training_cues_sha256"] == sha(train[0].tobytes())
    assert cert["training_mask_ids_sha256"] == sha(train[2].tobytes())
    assert cert["training_identities_sha256"] == sha(train[1].tobytes())
    assert cert["training_targets_sha256"] == sha(bank[train[1]].tobytes())
    assert sha(table.tobytes()) == cert["table_sha256"] and table.shape == (16, 16)
    assert np.all(np.diff(table, axis=1) > 0)
    assert cert["quantized_objective"] == score[np.arange(16)[:, None], table].sum()
    chosen = np.zeros((16, 64), dtype=bool)
    chosen[np.arange(16)[:, None], table] = True
    if cert["method"] == "competitive":
        assert np.all(chosen.sum(0) == 4)
        # Verify the archived primal/dual residual inequalities; never solve for a new table.
        pots = np.asarray(cert["solver"]["node_potentials"])
        c, n = pots[1:17], pots[17:81]
        rc = score.max() - score + c[:, None] - n[None, :]
        assert np.all(rc[~chosen] >= 0) and np.all(rc[chosen] <= 0)
        assert np.all(c >= pots[0]) and np.all(n <= pots[-1])
    else:
        for i in range(16):
            lo, hi = score[i, chosen[i]].min(), score[i, ~chosen[i]].max()
            assert lo >= hi
            if lo == hi:
                assert (
                    np.flatnonzero(chosen[i] & (score[i] == lo)).max()
                    < np.flatnonzero(~chosen[i] & (score[i] == lo)).min()
                )
    return table, cert


def aggregate_pair(left, right, ids):
    return [
        {
            "target": int(j),
            "reference_exact": int(left[ids == j].sum()),
            "candidate_exact": int(right[ids == j].sum()),
            "repairs": int((~left[ids == j] & right[ids == j]).sum()),
            "losses": int((left[ids == j] & ~right[ids == j]).sum()),
            "both_wrong": int((~left[ids == j] & ~right[ids == j]).sum()),
        }
        for j in np.unique(ids)
    ]


def audit_mode(path, receipt, bank, screen, routes, expected_active, code_shift=False):
    x, ids, maskids = screen
    with np.load(path) as d:
        predictions = d["prediction"]
        if "logits" in d:
            direct = np.tanh(d["logits"] / 2)
            assert np.allclose(direct, predictions, atol=1e-14, rtol=1e-14)
        assert np.isfinite(predictions).all()
        assert np.array_equal(d["target_id"], ids) and np.array_equal(d["mask_id"], maskids)
        wrong = (predictions >= 0) != (bank[ids] > 0)
        exc = ~wrong.any(1)
        dist = ((predictions[:, None] - bank[None]) ** 2).sum(2)
        identity = (dist.argmin(1) == ids) & ((dist == dist.min(1, keepdims=True)).sum(1) == 1)
        per = exc.reshape(len(bank), 64).sum(1)
        min_rate = per.min() / 64
        m = receipt["scores"]
        assert (
            m["exact_recall"] == exc.mean()
            and m["identity_accuracy"] == identity.mean()
            and m["bit_error"] == wrong.mean()
        )
        assert m["worst_association_recall"] == min_rate and np.array_equal(
            per, m["exact_hits_per_target"]
        )
        assert m["qualifies"] == (
            exc.mean() >= 0.95
            and identity.mean() >= 0.95
            and wrong.mean() <= 0.01
            and min_rate >= 0.90
        )
        assert m["visible_errors"] == int(wrong[x != 0].sum()) and m["erased_errors"] == int(
            wrong[x == 0].sum()
        )
        assert np.array_equal(d["erased_wrong"], (wrong & (x == 0)).sum(1))
        assert np.array_equal(d["visible_wrong"], (wrong & (x != 0)).sum(1))
        assert receipt["no_write"] and receipt["screen_cues_hash"] == sha(x.tobytes())
        activity = {}
        if expected_active:
            content, controller = expected_active
            for k, target in (("content_active", content), ("controller_active", controller)):
                assert np.all(d[k] == target)
            for k in ("content_nonzero", "controller_nonzero"):
                activity[k] = {
                    "min": int(d[k].min()),
                    "max": int(d[k].max()),
                    "mean": float(d[k].mean()),
                }
            activity["matched_nonzero"] = bool(
                np.all(d["content_nonzero"] + d["controller_nonzero"] == 20)
            )
        if routes is not None:
            code = addresses(x)
            assert np.array_equal(d["codes"], code)
            assert np.array_equal(d["routes"], routes[(code + int(code_shift)) % 16])
        return exc.copy(), activity


def allocation_geometry(table, bank, screen):
    x, ids, _ = screen
    code = addresses(x)
    reference = addresses(bank)
    used = table[code]
    clean = table[reference[ids]]
    inter = (used[:, :, None] == clean[:, None, :]).any(2).sum(1)
    counts = np.bincount(used.ravel(), minlength=64)
    contingency = np.zeros((16, len(bank)), dtype=np.int64)
    np.add.at(contingency, (code, ids), 1)
    return {
        "screen_code_counts": contingency.sum(1).tolist(),
        "targets_per_screen_code": (contingency > 0).sum(1).tolist(),
        "clean_to_corrupt_code_agreement": float(np.mean(code == reference[ids])),
        "clean_to_corrupt_support_jaccard": float(np.mean(inter / (32 - inter))),
        "per_neuron_screen_memberships": counts.tolist(),
        "screen_used_neurons": int((counts > 0).sum()),
        "screen_membership_range": [int(counts.min()), int(counts.max())],
        "mean_intersection_distinct_codes": float(
            np.mean([len(set(a) & set(b)) for a, b in combinations(table.tolist(), 2)])
        ),
        "same_code_lookup_exact_ceiling": float(contingency.max(1).sum() / len(x)),
        "code_shift_changed_support_fraction": float(
            (table[code] != table[(code + 1) % 16]).any(1).mean()
        ),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--branch", type=Path, required=True)
    p.add_argument("--shared", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    b, a = read(args.branch / "ledger.json"), read(args.shared / "ledger.json")
    assert b["repeat_compiler"] and b["repeat_neural"] and a["repeat_neural"]
    assert (
        b["source"]["fingerprint"] == a["source"]["fingerprint"]
        and b["source"]["hashes"] == a["source"]["hashes"]
    )
    b_cfg, a_cfg = b["config"].copy(), a["config"].copy()
    assert b_cfg.pop("fixture_root") == 25112592 and a_cfg.pop("fixture_root") == 25112591
    assert b_cfg == a_cfg
    for ledger, folder in ((b, args.branch), (a, args.shared)):
        assert all(s["status"] == "complete" for s in ledger["sessions"])
        for name, digest in ledger["source"]["hashes"].items():
            assert sha((folder / "source" / name).read_bytes()) == digest
    by_root, records, compilers, receipts = {}, {}, {}, {}
    for root in [25112501, 25112502]:
        full = bank_data(root)
        results = {}
        for load in [8, 24]:
            bank = full[:load]
            train = cues(bank, root, "train")
            screen = cues(bank, root, "screen")
            tables = {}
            correct = {}
            rows = {}
            for ledger, folder in ((b, args.branch), (a, args.shared)):
                for row in ledger["inventory"]:
                    if row["phase"] != "screen" or row["root"] != root or row["load"] != load:
                        continue
                    name, key = row["method"], row["id"]
                    if ledger is a and name not in ("RNN20", "FF20", "BANK"):
                        continue
                    path = folder / key
                    receipt = ledger["trials"][key]
                    assert (
                        receipt["status"] == "complete"
                        and receipt["source_fingerprint"] == ledger["source"]["fingerprint"]
                    )
                    assert {
                        f.name: sha(f.read_bytes()) for f in path.iterdir() if f.is_file()
                    } == receipt["artifacts"]
                    data = read(path / "result.json")
                    if row["kind"] == "compiler":
                        t, c = verify_compiler(path, root, bank, train)
                        tables[name] = t
                        compilers[key] = c
                        continue
                    t = None
                    if name in ("B-competitive", "B-permuted", "B-route-ff", "B-local"):
                        t = tables["local" if name == "B-local" else "competitive"]
                        if name == "B-permuted":
                            pm = np.random.default_rng(
                                seed("sm-cap-v1", root, load, "B", "assignment-permutation")
                            ).permutation(64)
                            t = np.sort(pm[t], axis=1)
                    elif name not in ("RNN20", "FF20", "BANK"):
                        raise ValueError(name)
                    held = [16, 4] if t is not None else [20, 0] if name != "BANK" else None
                    activities = {}
                    for mode, metrics in data["evaluations"].items():
                        acc, act = audit_mode(
                            path / (mode + ".npz"),
                            metrics,
                            bank,
                            screen,
                            t,
                            held,
                            mode == "code_shift",
                        )
                        activities[mode] = act
                        if mode == "ordinary":
                            correct[name] = acc
                    if data["fit"] is not None:
                        f = data["fit"]
                        assert (
                            f["presentations"] == 38400
                            and f["updates"] == 1200
                            and len(f["history"]) == 25
                        )
                        assert f["train_cues_hash"] == sha(train[0].tobytes())
                        best = min(f["history"], key=lambda pt: pt["loss"])
                        assert (
                            best["update"] == f["selected_update"]
                            and best["loss"] == f["selected_validation_loss"]
                        )
                        with np.load(path / "training.npz") as traces:
                            rr = traces["rows"]
                            expected = np.random.default_rng(
                                seed("sm-cap-v1", root, load, "presentations")
                            ).integers(0, len(train[0]), (1200, 32))
                            assert np.array_equal(rr, expected)
                            tr = traces["activity_min_max_sum"]
                            assert np.all(tr[:, :, 0, :2] == held[0]) and np.all(
                                tr[:, :, 1, :2] == held[1]
                            )
                            observed_zero = int(
                                np.sum(
                                    32 * 20
                                    - tr[:, :, 2, 2].astype(int)
                                    - tr[:, :, 3, 2].astype(int)
                                )
                            )
                            if t is not None:
                                assert np.array_equal(
                                    t[addresses(train[0])[rr]], traces["logical_routes"]
                                )
                        activities["train_nonzero_deficit_sum"] = observed_zero
                    if t is not None:
                        geom = allocation_geometry(t, bank, screen)
                        assert data["resources"]["routing_table_bytes"] == t.nbytes
                    else:
                        geom = None
                    records[key] = data
                    rows[name] = {
                        "metrics": data["evaluations"]["ordinary"]["scores"],
                        "geometry": geom,
                        "activity": activities,
                        "deployment_bytes": data["resources"]["deployment_bytes"],
                        "modes": {
                            m: v["scores"]["exact_recall"] for m, v in data["evaluations"].items()
                        },
                    }
            comparisons = {
                k: aggregate_pair(correct[k], correct["B-competitive"], screen[1])
                for k in correct
                if k != "B-competitive"
            }
            if load == 8:
                prefix = correct["B-competitive"]
            else:
                comparisons["candidate_low_to_high_prefix"] = aggregate_pair(
                    prefix, correct["B-competitive"][: len(prefix)], screen[1][: len(prefix)]
                )
            results[str(load)] = {"outcomes": rows, "paired_by_target": comparisons}
        by_root[str(root)] = results
    assert len(records) == 26 and len(compilers) == 8
    for row in b["inventory"]:
        if row["phase"] in ("fixture", "repeat"):
            r = b["trials"][row["id"]]
            assert r["status"] == "complete"
            assert {
                f.name: sha(f.read_bytes())
                for f in (args.branch / row["id"]).iterdir()
                if f.is_file()
            } == r["artifacts"]
            receipts[row["id"]] = r
    output = {
        "scientific_source": b["source"],
        "effective_config": b["config"],
        "results": by_root,
        "cells": records,
        "compilers": compilers,
        "engineering": receipts,
    }
    from render import render

    render(output, args.out.parent)
    args.out.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
