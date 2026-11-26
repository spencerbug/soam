"""Read-only, CPU-only diagnostics on one already built PB1 bank per invocation."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from soam.cue_assist_common import array_hash
from soam.passive_branch_common import load_fields
from soam.passive_branch_lanes import digest, symbols

GROUPS = tuple(range(16))
ORDERS = (GROUPS, GROUPS[::-1])
INPUTS = {"parameters.npz": ["W"], "evaluator.npz": ["clean", "twin_partner"]}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def step(fields, old):
    """PB1 categorical update. Codes 1..4 are active; 0 means inactive."""
    top = fields.max()
    best = np.flatnonzero(fields == top)
    old_field = fields[old - 1] if old else 0.0
    if len(best) == 1 and top > 0 and top > old_field:
        return int(best[0]) + 1
    return old


def read_fields(w, state, group):
    return w[4 * group : 4 * group + 4] @ state.reshape(64)


def trajectory(w, initial, itinerary):
    state = initial.copy()
    before = symbols(state).tolist()
    visits = []
    energy_change = 0.0
    for sweep in range(2):
        for group in itinerary:
            fields = read_fields(w, state, group)
            old = int(state[group].argmax()) + 1 if state[group].any() else 0
            new = step(fields, old)
            if new != old:
                old_field = fields[old - 1] if old else 0.0
                new_field = fields[new - 1]
                require(new_field > 0 and new_field > old_field, "non-descending PB1 transition")
                energy_change -= float(new_field - old_field)
                state[group] = 0
                state[group, new - 1] = 1
            visits.append([sweep, group, old, new, fields.tolist()])
    final = symbols(state).tolist()
    require(all(before[g] == final[g] for g in GROUPS if g not in itinerary), "clamp changed")
    return {"start": before, "visits": visits, "terminal": final,
            "last_sweep_unchanged": all(old == new for sweep, _, old, new, _ in visits if sweep == 1),
            "energy_change_from_field_gains": energy_change}


def probe_member(w, clean, distinguishing):
    target = symbols(clean).tolist()
    full = [trajectory(w, clean, order) for order in ORDERS]
    fixed = all(old == new for lane in full for _, _, old, new, _ in lane["visits"])
    rows = []
    for g, stored in enumerate(target):
        field = read_fields(w, clean, g)
        candidates = {i: float(x) for i, x in enumerate([0, *field]) if i != stored}
        rival = max(candidates.values())
        margin = float(field[stored - 1]) - rival
        blank = clean.copy()
        blank[g] = 0
        trial = trajectory(w, blank, [g])
        result = trial["terminal"][g]
        require((result == stored) == (margin > 0), "strict repair and margin disagree")
        require(all(v[4] == field.tolist() for v in trial["visits"]), "self-field mismatch")
        clean_next = step(field, stored)
        if clean_next != stored:
            status = "wrong_update"
        elif margin > 0:
            status = "strict_persistence"
        elif margin == 0:
            status = "tie_persistence"
        else:
            status = "persistence_despite_losing_margin"
        outcome = "omission" if result == 0 else ("strict_restoration" if result == stored else "wrong_update")
        rows.append({
            "group": g, "distinguishing": g in distinguishing, "stored": stored,
            "fields": [0.0, *field.tolist()], "target_field": float(field[stored-1]),
            "best_competitor_field": rival, "margin": margin,
            "best_competitors": [i for i, x in candidates.items() if x == rival],
            "clean_coordinate": status, "erased_outcome": outcome,
            "nonpositive_top": bool(field.max() <= 0),
            "multiple_active_maxima": int(np.count_nonzero(field == field.max())) > 1,
            "erased_trajectory": trial,
        })
    return {"fixed": fixed, "clean_trajectories": full, "coordinates": rows}


def validate(w, keys, twins):
    require(w.shape == (64, 64) and w.dtype == np.float64, "W shape/dtype")
    require(np.isfinite(w).all() and np.array_equal(w, w.T), "W symmetry/finite")
    require(all(not w[4*g:4*g+4, 4*g:4*g+4].any() for g in GROUPS), "self blocks")
    require(keys.shape == (16, 16, 4) and keys.dtype == np.float64, "key shape/dtype")
    require(np.isin(keys, [0,1]).all() and (keys.sum(-1) == 1).all(), "key coding")
    require(len(np.unique(keys.reshape(16, 64), axis=0)) == 16, "duplicate key")
    ids = np.arange(16)
    require(twins.shape == (16,) and np.issubdtype(twins.dtype, np.integer), "twin type")
    require(((twins >= 0) & (twins < 16) & (twins != ids)).all(), "twin range")
    require(np.array_equal(twins[twins], ids), "twin symmetry")


def reduce_member(member, distinguishing):
    rows = [r for r in member["coordinates"] if distinguishing is None or r["distinguishing"] == distinguishing]
    return {"strict": sum(r["erased_outcome"] == "strict_restoration" for r in rows),
            "min_margin": min(r["margin"] for r in rows)}


def diagnose(arrays):
    w, keys, twins = (arrays[k] for k in ("W", "clean", "twin_partner"))
    validate(w, keys, twins)
    pairs = []
    members = {}
    for first, twin in enumerate(twins.tolist()):
        if first > twin:
            continue
        diff = np.flatnonzero((keys[first] != keys[twin]).any(-1)).tolist()
        require(len(diff) == 4, "twin distance")
        summary = {}
        for member in (first, twin):
            data = probe_member(w, keys[member], diff)
            members[member] = data
            summary[member] = {"fixed": data["fixed"], "distinguishing": reduce_member(data, True),
                               "shared": reduce_member(data, False), "all": reduce_member(data, None)}
        worst = {kind: {metric: min(s[kind][metric] for s in summary.values())
                        for metric in ("strict", "min_margin")} for kind in ("distinguishing", "shared", "all")}
        robust = all(s["fixed"] for s in summary.values()) and worst["distinguishing"]["strict"] == 4 and worst["shared"]["strict"] == 12
        pairs.append({"members": [first, twin], "distinguishing": diff, "summary": summary,
                      "worse_member_values": worst, "robust": robust,
                      "distinguishing_write_failure": worst["distinguishing"]["strict"] < 4,
                      "shared_only_failure": worst["distinguishing"]["strict"] == 4 and worst["shared"]["strict"] < 12})
    clean_visits = sum(len(t["visits"]) for m in members.values() for t in m["clean_trajectories"])
    erased_visits = sum(len(r["erased_trajectory"]["visits"]) for m in members.values() for r in m["coordinates"])
    static_fields = sum(len(m["coordinates"]) for m in members.values())
    require((static_fields, clean_visits, erased_visits) == (256, 1024, 512), "inventory")
    return {"members": members, "pairs": pairs, "counts": {"static_fields": static_fields,
            "clean_group_visits": clean_visits, "erased_group_visits": erased_visits,
            "clean_trajectories": 32, "singleton_trajectories": 256,
            "total_group_fields": static_fields + clean_visits + erased_visits}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bank", choices=["PB1-fixture", *(f"PB1-bank{i:02}" for i in range(1,5))], required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path, default=ROOT / "reports/passive-branch-campaign")
    parser.add_argument("--receipt-sha256", required=True)
    args = parser.parse_args()
    archive = args.archive.resolve()
    fixture = args.bank == "PB1-fixture"
    release = json.loads((archive / "releases" / ("PB1-A-F.json" if fixture else "PB1-A-D.json")).read_bytes())
    receipt = release["shared_receipts"][args.bank]
    require(receipt == args.receipt_sha256, "unregistered receipt")
    for name in ("soam/passive_branch_lanes.py", "soam/passive_branch_common.py", "soam/cue_assist_common.py"):
        require(digest(ROOT / name) == release["source_hashes"][name], "PB1 source changed")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as destination:
        arrays = load_fields(archive / "shared" / args.bank, args.bank, release["phase"], receipt, INPUTS)
        hashes = {name: array_hash(a) for name, a in arrays.items()}
        results = diagnose(arrays)
        require(hashes == {name: array_hash(a) for name, a in arrays.items()}, "input mutated")
        results.update(root=args.bank, receipt_sha256=receipt, input_array_hashes=hashes,
                       pb1_source_commit=release["source_commit"], diagnostic_sha256=digest(Path(__file__)),
                       numpy=np.__version__, python=sys.version, comparison="exact float64; no random stream")
        raw = json.dumps(results, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
        destination.write(gzip.compress(raw, mtime=0))
        print(json.dumps({"root": args.bank, "counts": results["counts"], "sha256_uncompressed": hashlib.sha256(raw).hexdigest()}))


if __name__ == "__main__":
    main()
