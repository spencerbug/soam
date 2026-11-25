"""SOAM-120 final diagnostic. Run once on exact released cells; no fit or optimizer."""

import argparse
import hashlib
import os
import platform
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch

from soam.capacity.data import corpus, patterns
from soam.capacity.engine import tensor_hash
from soam.capacity.models import fingerprint
from soam.capacity.runner import digest, dump, rss_bytes

from .common import THREAD_ENV
from .route_diag_common import (
    ACTIVITY,
    MODELS,
    R1,
    R2,
    forward_rows,
    fresh_screen,
    json_file,
    load_locked,
    locked_file,
    score_predictions,
    stream,
    verify_source,
)


def donor_positions(rows, identities, masks, u, root, width=64):
    """Rows are 1200x32. Return flattened positions into original logged trajectories."""
    if not 100 <= u <= len(rows):
        raise ValueError("Bad selected checkpoint")
    window = np.arange((u - 100) * 32, u * 32)
    id_win = identities[rows.ravel()[window]]
    valid = masks[rows.ravel()[window]] != -1
    donor = np.full((24, width), -1, dtype=np.int32)
    for t in range(24):
        pool = window[(id_win == t) & valid]
        if len(pool):
            for j in range(width):
                g = np.random.default_rng(stream(root, t, j, "A-training-donor"))
                donor[t, j] = pool[g.integers(len(pool))]
    return donor


def choose_slot(s, h, l, order):
    active = set(s.tolist())
    return next(
        (int(k) for k in order if h[k] != l[k] and h[k] not in active and l[k] not in active), -1
    )


def assign(normal, training, donors, root):
    nxt = np.roll(donors, -1, axis=0)
    who = np.stack([donors.ravel(), nxt.ravel()], 1)
    if not np.array_equal(np.sort(who[:, 0]), np.sort(who[:, 1])):
        raise ValueError("Donor multiset mismatch")
    hybrid = np.repeat(normal[:, None], 2, axis=1)
    slot = np.full(len(normal), -1, dtype=np.int8)
    for i, (a, b) in enumerate(who):
        if a < 0 or b < 0:
            continue
        t, j = divmod(i, donors.shape[1])
        k = choose_slot(
            normal[i],
            training[a],
            training[b],
            np.random.default_rng(stream(root, t, j, "A-slot")).permutation(10),
        )
        if k >= 0:
            hybrid[i, 0, k] = training[a, k]
            hybrid[i, 1, k] = training[b, k]
            slot[i] = k
    e = slot >= 0
    for a, b in ((normal, hybrid[:, 0]), (normal, hybrid[:, 1]), (hybrid[:, 0], hybrid[:, 1])):
        if not np.array_equal((a != b).sum(1), e.astype(int)) or not np.array_equal(
            (a[:, :, None] == b[:, None, :]).any(2).sum(1), 10 - e.astype(int)
        ):
            raise ValueError("Edited route magnitude mismatch")
    return {"slot": slot, "eligible": e, "donors": who, "hybrids": hybrid, "ordinary": normal}


def original_draws(f):
    erng = np.random.default_rng(f["exploration_seed"])
    hashed = hashlib.sha256()
    flags = []
    for _ in range(f["updates"]):
        flag = erng.random(32) < 0.25
        for a in (flag, erng.integers(10, size=32), erng.normal(size=32)):
            hashed.update(a.tobytes())
        flags.append(flag)
    if hashed.hexdigest() != f["exploration_draws_hash"]:
        raise ValueError("Archived exploration stream differs")
    return np.concatenate(flags)


def exposure(plan, rows, routes, train, f, model):
    """Selection already sealed. Inspect historical exposure and readout/input row strength."""
    u = f["selected_update"]
    source_rows = rows.ravel()
    actual = routes[: 32 * u]
    tid = train["identity"].numpy()[source_rows[: 32 * u]]
    freq = np.bincount(actual.ravel(), minlength=64)
    pos = np.zeros((10, 64), int)
    tpos = np.zeros((24, 10, 64), int)
    tuples = Counter()
    ttuples = Counter()
    rowkeys = set()
    for i, (t, route) in enumerate(zip(tid, actual, strict=True)):
        key = route.tobytes()
        tuples[key] += 1
        ttuples[int(t), key] += 1
        rowkeys.add((source_rows[i], key))
    for k in range(10):
        np.add.at(pos[k], actual[:, k], 1)
        np.add.at(tpos[:, k, :], (tid, actual[:, k]), 1)
    distinct = Counter(key for _, key in rowkeys)
    flags = original_draws(f)
    who = plan["donors"]
    # -1 sentinels never enter a lookup or get counted as donor observations.
    real = who >= 0
    lookup = np.maximum(who, 0)
    donor_rows = np.where(real, source_rows[lookup], -1)
    mask = train["mask_ids"].numpy()
    name = plan["slot"]
    n = len(name)
    meta = {
        "source_row": donor_rows,
        "source_age": np.where(real, u - (lookup // 32 + 1), -1),
        "source_target": np.where(real, train["identity"].numpy()[source_rows[lookup]], -1),
        "source_mask": np.where(real, mask[source_rows[lookup]], -1),
        "source_explored": np.where(real, flags[lookup].astype(int), -1),
        "source_route": np.where(real[:, :, None], routes[lookup].astype(np.int16), -1),
    }
    # Columns are ordinary, compatible and unrelated. -1 denotes no edited index.
    for field in (
        "index",
        "global_frequency",
        "ordinal_frequency",
        "target_ordinal_frequency",
        "tuple_count",
        "target_tuple_count",
        "tuple_distinct_records",
    ):
        meta[field] = np.full((n, 3), -1, np.int32)
    for field in ("sensory_norm", "readout_norm"):
        meta[field] = np.full((n, 3), np.nan)
    sensory = model.p.detach().norm(dim=1).numpy()
    output = model.dh.detach().norm(dim=0).numpy()
    for i in range(n):
        t = i // 64
        k = int(name[i])
        for col, route in enumerate((plan["ordinary"][i], *plan["hybrids"][i])):
            key = route.tobytes()
            meta["tuple_count"][i, col] = tuples[key]
            meta["target_tuple_count"][i, col] = ttuples[t, key]
            meta["tuple_distinct_records"][i, col] = distinct[key]
            if k >= 0:
                idx = int(route[k])
                for field, arr in (
                    ("index", idx),
                    ("global_frequency", freq[idx]),
                    ("ordinal_frequency", pos[k, idx]),
                    ("target_ordinal_frequency", tpos[t, k, idx]),
                    ("sensory_norm", sensory[idx]),
                    ("readout_norm", output[idx]),
                ):
                    meta[field][i, col] = arr
    return meta


def summarize(q, include):
    size = int(include.sum())
    return {
        "n": size,
        "exact": int(q["exact"][include].sum()),
        "identity": int(q["id_correct"][include].sum()),
        "erased": int(q["erased_wrong"][include].sum()),
        "visible": int(q["visible_wrong"][include].sum()),
    }


def compare(a, b, include):
    aa, bb = a["exact"][include], b["exact"][include]
    return {
        "n": int(include.sum()),
        "repairs": int((aa & ~bb).sum()),
        "losses": int((~aa & bb).sum()),
        "both_wrong": int((~aa & ~bb).sum()),
        "both_right": int((aa & bb).sum()),
        "net": int(aa.sum()) - int(bb.sum()),
        "delta_erased": int(a["erased_wrong"][include].sum())
        - int(b["erased_wrong"][include].sum()),
        "delta_visible": int(a["visible_wrong"][include].sum())
        - int(b["visible_wrong"][include].sum()),
    }


def guards(a, o, l, eligible, ids, hard):
    all_rows = np.ones(len(ids), bool)
    hh = np.isin(ids, hard)
    opt = {"eligible": int(eligible.sum()), "hard_eligible": int((eligible & hh).sum())}
    for label, c in (("ordinary", o), ("unrelated", l)):
        w = eligible & ~c["exact"]
        opt[label + "_wrong"] = int(w.sum())
        opt[label + "_wrong_hard"] = int((w & hh).sum())
        opt[label + "_hard_targets_wrong"] = len(np.unique(ids[w & hh]))
    enough = (
        opt["eligible"] >= 768
        and opt["hard_eligible"] >= 256
        and opt["ordinary_wrong"] >= 31
        and opt["unrelated_wrong"] >= 31
        and opt["ordinary_wrong_hard"] >= 11
        and opt["unrelated_wrong_hard"] >= 11
        and opt["ordinary_hard_targets_wrong"] >= 4
    )
    ab, al = compare(a, o, all_rows), compare(a, l, all_rows)
    counts_a = np.bincount(ids[a["exact"]], minlength=24)
    counts_o = np.bincount(ids[o["exact"]], minlength=24)
    delta = counts_a - counts_o
    g = {
        "net_vs_ordinary": ab["net"] >= 31,
        "net_vs_unrelated": al["net"] >= 31,
        "erased_no_increase": ab["delta_erased"] <= 0,
        "visible_max_increase": ab["delta_visible"] <= 20,
        "worst_preserved": bool(counts_a.min() >= counts_o.min()),
        "hard_net_vs_ordinary": compare(a, o, hh)["net"] >= 11,
        "hard_net_vs_unrelated": compare(a, l, hh)["net"] >= 11,
        "positive_hard_targets": int((delta[hard] > 0).sum()) >= 4,
        "no_target_loses_over_four": bool(delta.min() >= -4),
    }
    return {
        "opportunity_counts": opt,
        "opportunity_sufficient": enough,
        "guards": g,
        "strict_visible_no_increase": ab["delta_visible"] <= 0,
        "joint": enough and all(g.values()),
    }


def scopes(ids, hard, eligible, reference_hard):
    fields = {
        "whole": np.ones(len(ids), bool),
        "hard": np.isin(ids, hard),
        "remaining": ~np.isin(ids, hard),
        "eligible": eligible,
        "eligible_hard": eligible & np.isin(ids, hard),
        "ineligible": ~eligible,
        "modulated_hard": np.isin(ids, reference_hard),
    }
    fields.update({f"target_{i:02d}": ids == i for i in range(24)})
    return fields


def donor_summary(plan, meta, scopes):
    out = {}
    for name, inc in {**scopes, **{f"slot_{i}": plan["slot"] == i for i in range(10)}}.items():
        out[name] = {}
        for k in (
            "source_age",
            "source_explored",
            "global_frequency",
            "ordinal_frequency",
            "target_ordinal_frequency",
            "tuple_count",
            "target_tuple_count",
            "tuple_distinct_records",
            "sensory_norm",
            "readout_norm",
        ):
            summaries = []
            for col in meta[k].T:
                values = col[inc & np.isfinite(col) & (col >= 0)]
                summaries.append(
                    {
                        "n": len(values),
                        "mean": float(values.mean()),
                        "min": float(values.min()),
                        "max": float(values.max()),
                    }
                    if len(values)
                    else {"n": 0}
                )
            out[name][k] = summaries
        out[name]["unique_donor_presentations"] = [
            len(np.unique(v[inc & (v >= 0)])) for v in plan["donors"].T
        ]
        out[name]["tuple_seen"] = [int((v[inc] > 0).sum()) for v in meta["tuple_count"].T]
        out[name]["target_tuple_seen"] = [
            int((v[inc] > 0).sum()) for v in meta["target_tuple_count"].T
        ]
    return out


def hard_ids(old):
    hits = old["evaluations"]["ordinary"]["scores"]["exact_hits_per_target"]
    return sorted(range(24), key=lambda i: (hits[i], i))[:8]


def build_plan(trial, old, root, train, outputs):
    before = time.process_time()
    p = locked_file(trial / "training.npz")
    with np.load(p, allow_pickle=False) as f:
        rows = f["rows"]
        original = f["logical_routes"].reshape(-1, 10)
    fit = old["fit"]
    if tensor_hash(train["x"]) != fit["train_cues_hash"]:
        raise ValueError("Training observation digest mismatch")
    d = donor_positions(
        rows, train["identity"].numpy(), train["mask_ids"].numpy(), fit["selected_update"], root
    )
    plan = assign(outputs["routes"], original, d, root)
    return (
        plan,
        rows,
        original,
        {
            "selection_cpu": time.process_time() - before,
            "trajectories_source_bytes": p.stat().st_size,
            "selection_plan_bytes": sum(v.nbytes for v in plan.values()),
            "loaded_rows_routes_bytes": rows.nbytes + original.nbytes,
            "selected_window_presentations_read": 3200,
            "donor_query_assignments": 2 * len(plan["slot"]),
        },
    )


def work(output):
    if any(os.environ.get(k) != "1" for k in THREAD_ENV):
        raise RuntimeError("Thread environment must be 1")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.set_grad_enabled(False)
    src = verify_source()
    cfg = json_file(locked_file(R1 / "archive/ledger.json"))["config"]
    inventory = json_file(R2 / "inventory.json")
    output.mkdir(parents=True, exist_ok=False)
    dump(
        output / "source.json",
        {
            **src,
            "python": platform.python_version(),
            "torch": str(torch.__version__),
            "numpy": np.__version__,
            "torch_threads": 1,
            "interop_threads": 1,
            "device": "cpu",
            "dtype": "float64",
            "env": list(THREAD_ENV),
        },
    )
    ledger = {
        "status": "running",
        "job": "SM2-A-DIAGNOSTIC-01",
        "fits": 0,
        "compilers": 0,
        "cells": {},
    }
    start, wall = time.process_time(), time.monotonic()

    def check():
        if (
            time.process_time() - start > 120
            or time.monotonic() - wall > 240
            or rss_bytes() > 1024**3
        ):
            raise RuntimeError("Numerical reservation exhausted")

    def save():
        dump(output / "ledger.json", ledger)
        if sum(p.stat().st_size for p in output.rglob("*") if p.is_file()) > 32 * 1024**2:
            raise RuntimeError("Artifact budget exhausted")

    save()
    try:
        for root in (25112501, 25112502):
            bank = patterns(root, cfg)
            data = fresh_screen(bank, root, cfg)
            train = corpus(bank, root, "train", cfg)
            ids = data["identity"].numpy()
            directory = output / str(root)
            directory.mkdir()
            np.savez_compressed(
                directory / "queries.npz",
                bank=bank.numpy(),
                **{k: v.numpy() for k, v in data.items()},
            )
            for method in MODELS:
                begin = time.process_time()
                folder = directory / method
                folder.mkdir()
                model, p, old = load_locked(method, root, cfg, bank, data)
                oldhash = fingerprint(model) if model is not None else tensor_hash(bank)
                labels = (
                    ("ordinary", "compatible", "unrelated")
                    if method in ("modulated", "ordinary_sparse")
                    else ("ordinary",)
                )
                names = [f"SM2-A-{root}-{method}-{label}" for label in labels]
                for ID in names:
                    if ID not in inventory["cells"] or ID in ledger["cells"]:
                        raise ValueError("Undeclared or duplicate cell")
                    ledger["cells"][ID] = {
                        "status": "pending",
                        "represented": 1536,
                        "actual_calls": 0,
                    }

                def calls(cell_id):
                    cell = ledger["cells"][cell_id]
                    cell["status"] = "running"

                    def increment():
                        cell["actual_calls"] += 1
                        if cell["actual_calls"] % 256 == 0:
                            save()
                        if cell["actual_calls"] > 1536:
                            raise RuntimeError("Forward budget exceeded")

                    return increment

                save()
                runtimes = {}
                tm = time.process_time()
                ordinary, _ = forward_rows(
                    model, bank, data, method, check, counted=calls(names[0])
                )
                runtimes["ordinary"] = time.process_time() - tm
                if (fingerprint(model) if model is not None else tensor_hash(bank)) != oldhash:
                    raise RuntimeError("Ordinary inference write")
                sets = {"ordinary": ordinary}
                donors = {}
                plan_info = {}
                if len(labels) > 1:
                    plan, rows, routes, plan_info = build_plan(p, old, root, train, ordinary)
                    np.savez_compressed(folder / "assignment.npz", **plan)
                    sealed = digest(folder / "assignment.npz")
                    tm = time.process_time()
                    meta = exposure(plan, rows, routes, train, old["fit"], model)
                    np.savez_compressed(folder / "exposure.npz", **meta)
                    own_hard = hard_ids(old)
                    if method == "modulated":
                        reference_hard = own_hard
                    inc = scopes(ids, own_hard, plan["eligible"], reference_hard)
                    donors = donor_summary(plan, meta, inc)
                    plan_info.update(
                        assignment_sha256=sealed,
                        evaluator_metadata_bytes=sum(v.nbytes for v in meta.values()),
                        exposure_cpu=time.process_time() - tm,
                        hard=own_hard,
                        reference_hard=reference_hard,
                    )
                    for j, label in enumerate(labels[1:]):
                        tm = time.process_time()
                        sets[label], _ = forward_rows(
                            model,
                            bank,
                            data,
                            method,
                            check,
                            plan["hybrids"][:, j],
                            ordinary,
                            plan["eligible"],
                            calls(names[j + 1]),
                        )
                        runtimes[label] = time.process_time() - tm
                        if fingerprint(model) != oldhash:
                            raise RuntimeError("Counterfactual inference write")
                    if digest(folder / "assignment.npz") != sealed:
                        raise ValueError("Sealed route choices changed")
                else:
                    own_hard = hard_ids(old)
                    inc = scopes(ids, own_hard, np.ones(len(ids), bool), reference_hard)
                summaries = {}
                qs = {}
                for ID, (label, arr) in zip(names, sets.items(), strict=True):
                    if (fingerprint(model) if model is not None else tensor_hash(bank)) != oldhash:
                        raise RuntimeError("Inference write")
                    metrics, q = score_predictions(arr["prediction"], data, bank, cfg)
                    qs[label] = q
                    np.savez_compressed(
                        folder / f"{label}.npz",
                        target_id=ids,
                        mask_id=data["mask_ids"].numpy(),
                        **arr,
                        **q,
                    )
                    participation = (
                        {
                            k: [
                                int(arr["activity"][:, :, j].min()),
                                int(arr["activity"][:, :, j].max()),
                            ]
                            for j, k in enumerate(ACTIVITY)
                        }
                        if model is not None
                        else {}
                    )
                    summaries[label] = {
                        "metrics": metrics,
                        "participation_min_max": participation,
                        "strata": {name: summarize(q, inc1) for name, inc1 in inc.items()},
                    }
                    ledger["cells"][ID].update(
                        status="complete",
                        no_write=True,
                        cell_cpu=runtimes[label],
                        query_hash=tensor_hash(data["x"]),
                        selected_hash=oldhash,
                        file_sha256=digest(folder / f"{label}.npz"),
                        actual_rank_comparisons=(
                            int(arr["rank_comparisons"].sum())
                            if label == "ordinary" and "rank_comparisons" in arr
                            else 0
                        ),
                    )
                comparisons = {}
                criteria = {}
                if len(labels) > 1:
                    for a, b in (
                        ("compatible", "ordinary"),
                        ("compatible", "unrelated"),
                        ("unrelated", "ordinary"),
                    ):
                        comparisons[a + "_vs_" + b] = {
                            k: compare(qs[a], qs[b], v) for k, v in inc.items()
                        }
                    criteria = guards(
                        qs["compatible"],
                        qs["ordinary"],
                        qs["unrelated"],
                        plan["eligible"],
                        ids,
                        own_hard,
                    )
                dump(
                    folder / "summary.json",
                    {
                        "method": method,
                        "root": root,
                        "queries": 1536,
                        "ordinary_source": str(p.relative_to(R1)),
                        "selected_hash": oldhash,
                        "bank_hash": tensor_hash(bank),
                        "fresh_cue_hash": tensor_hash(data["x"]),
                        "resources": old["resources"],
                        "cpu_seconds": time.process_time() - begin,
                        "selection": plan_info,
                        "hard_ids": own_hard,
                        "modulated_hard_ids": reference_hard,
                        "donor_summary": donors,
                        "conditions": summaries,
                        "comparisons": comparisons,
                        "criteria": criteria,
                    },
                )
                save()
        if set(ledger["cells"]) != set(inventory["cells"]):
            raise ValueError("Incomplete inventory")
        ledger["status"] = "complete"
    except BaseException as err:
        ledger.update(status="stopped", error=repr(err))
        raise
    finally:
        ledger.update(
            cpu_seconds=time.process_time() - start,
            wall_seconds=time.monotonic() - wall,
            actual_calls=sum(c["actual_calls"] for c in ledger["cells"].values()),
            peak_process_rss=rss_bytes(),
        )
        save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    work(parser.parse_args().output)
