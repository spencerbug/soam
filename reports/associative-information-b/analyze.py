"""Inspect sealed SOAM-124 artifacts, never build data or models or invoke a forward."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch


def read(p):
    return json.loads(p.read_text())


def write(p, data):
    p.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arrhash(a):
    a = np.asarray(a)
    a = np.asarray(a, dtype=a.dtype.newbyteorder("<"), order="C")
    h = hashlib.sha256(b"soam-info-array-v1\0" + a.dtype.str.encode() + b"\0")
    h.update(",".join(map(str, a.shape)).encode() + b"\0" + a.tobytes())
    return h.hexdigest()


def npload(p):
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def contents(d):
    return {p.name: sha(p) for p in d.iterdir() if p.is_file() and p.name != "attempt.json"}


def summary(wrong, ids):
    ex = ~wrong.any(1)
    hits = np.bincount(ids[ex], minlength=16)
    return {
        "exact": int(ex.sum()),
        "n": len(ex),
        "bit_errors": int(wrong.sum()),
        "min": int(hits.min()),
        "per_key": hits.tolist(),
        "per_bit_errors": wrong.sum(0).tolist(),
        "per_key_errors": [int(wrong[ids == t].sum()) for t in range(16)],
    }


def check_scores(m, s):
    assert (
        s["exact_hits"],
        s["queries"],
        s["bit_errors"],
        s["per_key_exact_hits"],
        s["per_key_bit_errors"],
        s["per_bit_errors"],
    ) == (
        m["exact"],
        m["n"],
        m["bit_errors"],
        m["per_key"],
        m["per_key_errors"],
        m["per_bit_errors"],
    )
    assert s["ber"] == m["bit_errors"] / (16 * m["n"])


def paired(arm, ref, subset=None):
    a, b = arm["wrong"], ref["wrong"]
    assert np.array_equal(arm["identity"], ref["identity"])
    take = np.ones(len(a), dtype=bool) if subset is None else subset
    ta, tb = a[take], b[take]
    ids = arm["identity"][take]
    ea, eb = ~ta.any(1), ~tb.any(1)
    repairs, losses = ea & ~eb, ~ea & eb
    rp = np.bincount(ids[repairs], minlength=16)
    ls = np.bincount(ids[losses], minlength=16)
    return {
        "n": len(ids),
        "repairs": int(repairs.sum()),
        "losses": int(losses.sum()),
        "net": int(repairs.sum()) - int(losses.sum()),
        "both_wrong": int((~ea & ~eb).sum()),
        "both_right": int((ea & eb).sum()),
        "ordinary_wrong_opportunity": int((~eb).sum()),
        "delta_bits": int(ta.sum()) - int(tb.sum()),
        "target_repairs": rp.tolist(),
        "target_losses": ls.tolist(),
        "target_nets": (rp - ls).tolist(),
    }


def qualify(cell):
    c, s = cell["clean"], cell["screen"]
    return {
        "clean": c["exact"] == 16,
        "screen": s["exact"] >= 973,
        "bits": s["bit_errors"] <= 163,
        "worst": s["min"] >= 58,
    }


def shared(sd, r1, row):
    d = sd / row["id"]
    a = read(d / "attempt.json")
    assert a["status"] == "complete" and a["artifacts"] == contents(d) and a["row"] == row
    assert a["source"] == r1
    r = read(d / "result.json")
    assert r["no_write"] and r["row"] == row
    out = {
        "runtime": [r["cpu_seconds"], r["wall_seconds"]],
        "persistent_bytes": r["base_bytes"],
        "data_hashes": r["data"],
        "ranked": r["qualifies"],
        "files": a["artifacts"],
        "source": a["source"],
    }
    truth = {}
    for k in ("clean", "screen"):
        v = npload(d / (k + ".npz"))
        m = summary(v["prediction"] != v["payload"], v["id"])
        check_scores(m, r["sets"][k]["scores"])
        assert arrhash(v["prediction"].astype(np.float64)) == r["sets"][k]["prediction_digest"]
        typed = {
            n: v[p].astype(dtype)
            for n, p, dtype in (
                ("x", "x", np.float64),
                ("y", "payload", np.float64),
                ("identity", "id", np.int64),
                ("mask_ids", "mask_id", np.int64),
            )
        }
        assert {n: arrhash(x) for n, x in typed.items()} == r["data"]["splits"][k]
        out[k] = m
        out[k]["access"] = {
            n: value
            for n, value in r["sets"][k].items()
            if n
            in (
                "physical_address_tests",
                "conceptual_complete_address_tests",
                "active_rows_mean",
                "counter_coordinates_read",
                "vote_mass_sum",
                "tie_bits",
                "visible_bit_comparisons",
            )
        }
        truth[k] = typed
    assert all(qualify(out).values()) == out["ranked"]
    return out, truth


def gain_data(z, base):
    label = base + "_gain_min_max_sum"
    if label not in z:
        return None
    g = z[label]
    width = 32 if base == "train" else 128
    assert np.all((g[..., 0] > 0) & (g[..., 0] <= g[..., 1]) & (g[..., 1] < 1))
    mean = g[..., 2] / width
    assert np.all((g[..., 0] - 1e-12 <= mean) & (mean <= g[..., 1] + 1e-12))
    return {
        "min": float(g[..., 0].min()),
        "max": float(g[..., 1].max()),
        "mean": float(mean.mean()),
    }


def neural(d, ref, fingerprint, release):
    row = read(d / "result.json")
    trial = row["trial"]
    attempt = read(d / "attempt.json")
    assert (
        attempt["status"] == "complete"
        and attempt["trial"] == trial
        and attempt["artifacts"] == contents(d)
    )
    assert row["scope"]["source"] == fingerprint
    assert (
        row["scope"]["inventory_sha256"]
        == release["source_hashes"][
            "reports/associative-information-campaign/initial-inventory.json"
        ]
    )
    assert (
        row["scope"]["protocol_sha256"]
        == release["source_hashes"]["docs/ASSOCIATIVE_INFORMATION_CAMPAIGN.md"]
    )
    if ref:
        info = ref["data_hashes"]
        assert row["data_hashes"] == info["splits"]
        assert [row["bank_hashes"][k] for k in ("keys32", "payloads32", "keys", "payloads")] == [
            info[k] for k in ("full_keys", "full_payloads", "keys", "payloads")
        ]
    state = torch.load(d / "selected.pt", weights_only=True, map_location="cpu")
    h = hashlib.sha256()
    for k in sorted(state):
        h.update(k.encode() + state[k].numpy().tobytes())
    assert h.hexdigest() == row["fit"]["selected_hash"]
    table = np.load(d / "preassigned.npy", allow_pickle=False)
    assert arrhash(table) == row["preassigned_hash"] and table.shape == (16, 10)
    assert (
        np.all(np.diff(np.sort(table, axis=1), axis=1) > 0)
        and table.min() >= 0
        and table.max() < 64
    )
    fit = row["fit"]
    tr = npload(d / "training.npz")
    assert {k: arrhash(v) for k, v in tr.items()} == fit["array_hashes"]
    u = trial["updates"]
    assert tr["rows"].shape == (u, 32) and fit["presentations"] == 32 * u
    best = min(fit["history"], key=lambda v: v["loss"])
    assert (
        best["update"] == fit["selected_update"] and best["loss"] == fit["selected_validation_bce"]
    )
    assert [v["update"] for v in fit["history"]] == list(range(0, u + 1, 50))
    methods = trial["method"]
    counts = [20, 0, 20, 0] if methods == "rnn20" else [10, 10, 10, 10]
    for key, batch in (("activity", 32), ("val_activity", 128)):
        aa = tr[key]
        assert (
            np.all(aa[..., 0] == counts)
            and np.all(aa[..., 1] == counts)
            and np.all(aa[..., 2] == np.array(counts) * batch)
        )
    if methods.endswith("_stable"):
        assert np.array_equal(tr["routes"], table[tr["rows"] // 33])
    if methods.startswith("mod_"):
        assert tr["train_u1_first"].shape == tr[f"train_u{u}_first"].shape == (12, 10)
    fsummary = {
        "selected": best,
        "history": fit["history"],
        "last": fit["history"][-1],
        "sampled_bce_first50": float(tr["sampled_payload_bce_and_objective"][:50, 0].mean()),
        "sampled_bce_last50": float(tr["sampled_payload_bce_and_objective"][-50:, 0].mean()),
        "train_gains": gain_data(tr, "train"),
        "validation_gains": gain_data(tr, "val"),
        "unique_practice": len(np.unique(tr["rows"])),
        "schedule_hash": arrhash(tr["rows"]),
        "writes": fit["writes_total_offpath"],
        "union": None,
        "rank_work": None,
    }
    if "batch_unions" in tr:
        fsummary["union"] = [
            int(tr["batch_unions"].min()),
            float(tr["batch_unions"].mean()),
            int(tr["batch_unions"].max()),
        ]
        fsummary["rank_work"] = tr["rank_work"].sum(0).tolist()
    pairs = [len(set(x) & set(y)) for i, x in enumerate(table) for y in table[:i]]
    order = [int((x == y).sum()) for i, x in enumerate(table) for y in table[:i]]
    fsummary["external_table"] = {
        "overlap_mean": float(np.mean(pairs)),
        "overlap_range": [min(pairs), max(pairs)],
        "ordinal_matches_mean": float(np.mean(order)),
        "ordered_collisions": sum(i == 10 for i in order),
        "neuron_membership_range": np.quantile(np.bincount(table.ravel(), minlength=64), [0, 1])
        .astype(int)
        .tolist(),
    }
    out = {
        "fit": fsummary,
        "resources": row["resources"],
        "calls": row["calls"],
        "method": methods,
        "trial": trial,
        "bank_hashes": row["bank_hashes"],
        "preassigned_hash": row["preassigned_hash"],
        "selected_hash": fit["selected_hash"],
        "initial_hash": row["initial_hash"],
        "cpu_seconds": row["cpu_seconds"],
        "wall_seconds": row["wall_seconds"],
    }
    ary = {}
    for mode, r in row["evaluations"].items():
        z = npload(d / (mode + ".npz"))
        assert r["no_write"] and {k: arrhash(v) for k, v in z.items()} == r["array_hashes"]
        true = np.where(z["wrong"], -z["prediction"], z["prediction"])
        assert np.array_equal(z["prediction"], np.where(z["logits"] >= 0, 1.0, -1.0))
        split = "clean" if mode in ("zero", "clean") else "screen"
        if ref:
            shared_data = ref["truth"][split]
            assert np.array_equal(true, shared_data["y"])
            assert np.array_equal(z["identity"], shared_data["identity"]) and np.array_equal(
                z["mask_ids"], shared_data["mask_ids"]
            )
            obs = np.zeros_like(shared_data["x"]) if mode == "zero" else shared_data["x"]
            assert arrhash(obs) == r["actual_input_sha256"]
        else:
            assert arrhash(true) == row["data_hashes"][split]["y"]
        act = z["activity"]
        assert np.all(act[:, :, :2] == counts[:2])
        if mode != "zero":
            assert np.all(act == counts)
        if methods.endswith("_stable"):
            assert np.array_equal(
                z["routes"], table[(z["identity"] + int(mode == "wrong_stable")) % 16]
            )
        m = summary(z["wrong"], z["identity"])
        check_scores(m, r["metrics"])
        bits = np.logaddexp(0, -true * z["logits"]) / np.log(2.0)
        value = 256 - float(bits.sum(1).reshape(16, -1).mean(1).sum())
        assert abs(value - r["predictive_bits_saved_vs_uniform"]) < 1e-8
        m.update(
            predictive_bits=value,
            actual_min=act.min(axis=(0, 1)).tolist(),
            actual_max=act.max(axis=(0, 1)).tolist(),
        )
        if "gates_min_max_sum" in z:
            g = z["gates_min_max_sum"]
            assert g.shape == (12, 10, 3) and np.all(g[..., 0] <= g[..., 1])
            m["gains"] = [
                float(g[..., 0].min()),
                float(g[..., 2].mean() / m["n"]),
                float(g[..., 1].max()),
            ]
        out[mode], ary[mode] = m, z
    if "clean_latch" in ary:
        for mode, off in (("clean_latch", 0), ("cyclic_latch", 1)):
            ids = ary[mode]["identity"]
            assert np.array_equal(ary[mode]["routes"], ary["clean"]["routes"][(ids + off) % 16])
    limits = read(d / "call-limits.json")
    calls = np.load(d / "calls.npy", allow_pickle=False)
    assert {k: calls[i].tolist() for i, k in enumerate(limits["phases"])} == row["calls"]
    assert {k: v[0] for k, v in row["calls"].items()} == limits["max_examples"]
    assert row["calls"]["train"] == [u * 32, u] and row["calls"]["validation"] == [
        (u // 50 + 1) * 512,
        (u // 50 + 1) * 4,
    ]
    out["qualification"] = qualify(out)
    out["qualifies"] = all(out["qualification"].values())
    return out, ary


def comparison(cells, arrays, truth):
    cue, stable = cells["mod_cue"], cells["mod_stable"]
    normal, good, bad = [arrays["mod_cue"][k] for k in ("screen", "clean_latch", "cyclic_latch")]
    effects = {}
    for mod, ref in (
        ("mod_stable", "mod_cue"),
        ("sparse_stable", "sparse_cue"),
        ("mod_cue", "sparse_cue"),
        ("mod_stable", "sparse_stable"),
        ("mod_cue", "rnn20"),
        ("mod_stable", "rnn20"),
    ):
        effects[mod + "_vs_" + ref] = paired(arrays[mod]["screen"], arrays[ref]["screen"])
    for mode, arm, ref in (
        ("correct_vs_ordinary", good, normal),
        ("correct_vs_cyclic", good, bad),
        ("cyclic_vs_ordinary", bad, normal),
    ):
        p = paired(arm, ref)
        change = (arm["routes"] != ref["routes"]).any(1)
        p["changed_wrong_opportunity"] = int((change & ref["wrong"].any(1)).sum())
        p["changed"] = int(change.sum())
        effects[mode] = p

    def movement(z):
        slots = (z["routes"] != normal["routes"]).sum(1)
        overlap = (z["routes"][:, :, None] == normal["routes"][:, None, :]).any(2).sum(1)
        return slots, overlap

    g, go = movement(good)
    b, bo = movement(bad)
    same = (g == b) & (go == bo)
    effects["movement"] = {
        "correct_slot_mean": float(g.mean()),
        "cyclic_slot_mean": float(b.mean()),
        "correct_overlap_mean": float(go.mean()),
        "cyclic_overlap_mean": float(bo.mean()),
        "matched_correct_vs_cyclic": paired(good, bad, same),
        "matched_correct_vs_ordinary": paired(good, normal, same),
        "matched_both_changed": int((same & (g > 0) & (b > 0)).sum()),
    }
    effects["stable_wrong_vs_ordinary"] = paired(
        arrays["mod_stable"]["wrong_stable"], arrays["mod_stable"]["screen"]
    )
    alt = arrays["mod_stable"]["wrong_stable"]
    target = truth["clean"]["y"]
    donor = target[(alt["identity"] + 1) % 16]
    effects["wrong_stable_donor_hits"] = int((alt["prediction"] == donor).all(1).sum())
    effects["wrong_stable_donor_bit_errors"] = int((alt["prediction"] != donor).sum())
    effects["distinct_payloads"] = len(np.unique(target, axis=0))
    s = effects["mod_stable_vs_mod_cue"]
    admission = effects["correct_vs_ordinary"]
    primary = {
        "qualifies": stable["qualifies"],
        "net52": s["net"] >= 52,
        "ber": s["delta_bits"] <= 0,
        "worst": stable["screen"]["min"] >= cue["screen"]["min"],
    }
    test = {
        "clean_all": cue["clean"]["exact"] == 16,
        "ordinary21": admission["net"] >= 21,
        "cyclic21": effects["correct_vs_cyclic"]["net"] >= 21,
        "ber": admission["delta_bits"] <= 0,
        "no_key_loses_over2": min(admission["target_nets"]) >= -2,
    }
    effects.update(
        primary=primary,
        primary_all=all(primary.values()),
        admission=test,
        admission_all=all(test.values()),
    )
    return effects


def charts(results, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    for ax, (root, bank) in zip(axes.flat, results.items(), strict=True):
        for name, c in bank["cells"].items():
            if "fit" not in c:
                continue
            points = c["fit"]["history"]
            ax.plot(
                [v["update"] for v in points],
                [v["loss"] for v in points],
                label=name.replace("_", " "),
                lw=1.4,
            )
        ax.set(title=root, xlabel="Optimizer update", ylabel="Validation BCE")
        ax.grid(alpha=0.2)
    axes.flat[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "validation-curves.png", dpi=140)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    for flag in ("archive", "shared", "out"):
        p.add_argument("--" + flag, type=Path, required=True)
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    arc, ref = args.archive, args.shared
    expected = "bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e"
    ses = read(arc / "bridge-session.json")
    fix = read(arc / "fixture-session.json")
    assert all(
        z["status"] == "complete" and z["source_fingerprint"] == expected for z in (ses, fix)
    )
    release = ses["release"]
    assert all(sha(Path(k)) == v for k, v in release["source_hashes"].items())
    assert (
        sha(ref / "native.json") == release["native_evidence_sha256"]
        and read(ref / "native.json")["passed"]
    )
    inventory = read(Path("reports/associative-information-campaign/initial-inventory.json"))[
        "trials"
    ]
    sharedrows = [
        z for z in inventory if z["track"] == "A" and z["phase"] == "bridge" and z["load"] == 16
    ]
    assert len(sharedrows) == 8
    roots = {}
    index = {}
    for root in (251125101, 251125102, 251125103, 251125104):
        rr = {}
        items = {}
        for row in (r for r in sharedrows if r["root"] == root):
            cell, t = shared(ref, expected, row)
            if rr:
                assert all(np.array_equal(t[k][n], rr[k][n]) for k in t for n in t[k])
            rr = t
            items[row["method"]] = cell
        data = {"data_hashes": items["sdm"]["data_hashes"], "truth": rr}
        raw = {}
        for row in (
            r
            for r in inventory
            if r["track"] == "B" and r["root"] == root and r["phase"] == "bridge"
        ):
            c, a = neural(arc / row["id"], data, expected, release)
            assert c["trial"] == row
            index[row["id"]] = c
            items[row["method"]] = c
            raw[row["method"]] = a
        assert len(items) == 7
        assert len({c["fit"]["schedule_hash"] for c in items.values() if "fit" in c}) == 1
        assert (
            len({c["initial_hash"] for k, c in items.items() if k.startswith(("mod_", "sparse_"))})
            == 1
        )
        assert len({c["preassigned_hash"] for c in items.values() if "preassigned_hash" in c}) == 1
        effects = comparison(items, raw, rr)
        roots[str(root)] = {"cells": items, "effects": effects}
    for row in (r for r in inventory if r["track"] == "B" and r["phase"] != "bridge"):
        c, _ = neural(arc / row["id"], None, expected, release)
        assert c["trial"] == row
        if row["phase"] == "repeat":
            prev = read(arc / row["repeats"] / "result.json")
            rep = read(arc / row["id"] / "result.json")
            for k in ("data_hashes", "bank_hashes", "preassigned_hash", "initial_hash", "seeds"):
                assert rep[k] == prev[k]
            assert rep["exact_repeat"] and rep["fit"]["array_hashes"] == prev["fit"]["array_hashes"]
            assert (
                rep["fit"]["selected_hash"] == prev["fit"]["selected_hash"]
                and rep["fit"]["history"] == prev["fit"]["history"]
            )
            assert all(
                rep["evaluations"][s]["array_hashes"] == prev["evaluations"][s]["array_hashes"]
                for s in prev["evaluations"]
            )
    args.out.mkdir(parents=True, exist_ok=False)
    files = {
        str(f.relative_to(arc)): {"bytes": f.stat().st_size, "sha256": sha(f)}
        for f in sorted(arc.rglob("*"))
        if f.is_file()
    }
    write(
        args.out / "raw-manifest.json",
        {
            "files": files,
            "file_count": len(files),
            "total_bytes": sum(v["bytes"] for v in files.values()),
            "canonical_repository_path": "runs/associative-information/B",
            "fingerprint": expected,
        },
    )
    write(
        args.out / "evidence.json",
        {
            "banks": roots,
            "checked_neural_attempts": 22,
            "shared_reference_cells": 8,
            "repeat_exact": True,
            "source_fingerprint": expected,
            "generating_commit": ses["generating_commit"],
        },
    )
    lines = [
        "# M16 independent-payload retrieval",
        "",
        "Each bank contributes 16 full keys and 1,024 erased queries per method.",
        "",
        "| Bank | Method | Clean /16 | Masked /1,024 | Wrong bits /16,384 | Worst /64 | Qualifies |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for root, result in roots.items():
        for name, c in result["cells"].items():
            lines.append(
                f"| {root} | {name} | {c['clean']['exact']} | {c['screen']['exact']} | {c['screen']['bit_errors']} | {c['screen']['min']} | {all(qualify(c).values())} |"
            )
    (args.out / "cell-outcomes.md").write_text("\n".join(lines) + "\n")
    charts(roots, args.out)


if __name__ == "__main__":
    main()
