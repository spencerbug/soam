"""One archived PB1 root per supervised job. No acquisition or inference-time writes."""
import argparse
import hashlib
import itertools
import math
import json
import os
import platform
from pathlib import Path
import subprocess
import sys

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from soam.passive_branch_lanes import second, symbols


def require(condition, why):
    if not condition:
        raise ValueError(why)


def encoded(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value))


def save(path, value):
    path.write_text(json.dumps(value, default=encoded, separators=(",", ":"), allow_nan=False) + "\n")


def archived(repo, relative, evidence):
    path = repo / relative
    blob = subprocess.check_output(["git", "-C", str(repo), "rev-parse", f"{BASE}:{relative}"], text=True).strip()
    buf = path.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(buf)).encode() + b"\0" + buf).hexdigest()
    require(actual == blob, f"archive custody {relative}")
    evidence[relative] = hashlib.sha256(buf).hexdigest()
    return path


BASE = "3472382267038e6965af3c256fdd1d0e5b4826b8"
TRACE_KEYS = ("preseed", "pivot", "categories", "seed_fields", "states", "terminal",
              "visit", "visit_fields", "energy", "scores", "support_fields", "weights")


def array_digest(value):
    # Canonical PB1 cue-array-v1 encoding, kept independent of training imports.
    a = np.asarray(value, dtype=value.dtype.newbyteorder("<"), order="C")
    h = hashlib.sha256(b"soam-cue-array-v1\0" + a.dtype.str.encode() + b"\0")
    h.update(",".join(map(str, a.shape)).encode() + b"\0" + a.tobytes())
    return h.hexdigest()


def sweep_evidence(traces, free):
    return dict(sweeps=[t["states"] for t in traces],
                last_sweep_unchanged=[bool((t["visit"][1,free]==0).all()) for t in traces])


def arrays(path, names):
    with np.load(path, allow_pickle=False) as archive:
        out = {name: archive[name] for name in names}
    for value in out.values():
        value.flags.writeable = False
    return out


def settle(w, start, visible, free, lane, tally):
    """Frozen two-sweep update for explicitly prepared starts. Visible groups stay clamped."""
    state = start.copy()
    history = [symbols(state)]
    fields = np.zeros((2, 16, 4))
    visits = np.full((2, 16), -1, dtype=np.int8)
    itinerary = free if lane == 0 else free[::-1]
    tally["trajectories"] += 1
    for t in range(2):
        for g in itinerary:
            tally["visits"] += 1
            f = w[4*g:4*g+4] @ state.ravel()
            fields[t, g] = f
            maximum = f.max()
            winners = np.flatnonzero(f == maximum)
            visits[t, g] = 0
            if len(winners) == 1 and maximum > 0 and maximum > f @ state[g]:
                state[g] = 0
                state[g, winners[0]] = 1
                visits[t, g] = winners[0] + 1
        history.append(symbols(state))
        require(np.array_equal(state[visible], start[visible]), "broken clamp")
    return state, dict(states=np.stack(history), visit=visits, visit_fields=fields)


def compatible(obs, keys):
    known = obs.any(1)
    return np.flatnonzero((keys[:, known] == obs[known]).all(axis=(1, 2)))


def masks(root, keys, twins):
    inventory = []
    for i, mate in enumerate(twins):
        if i >= mate:
            continue
        differ = (keys[i] != keys[mate]).any(1)
        diff = np.flatnonzero(differ)
        shared = sorted(np.flatnonzero(~differ), key=lambda g: (
            hashlib.sha256(f"PB1-shared/{root}/{i}/{g}".encode()).digest(), g))
        require(len(diff) == 4 and len(shared) == 12 and twins[mate] == i, "twin schema")
        for k in range(1, 5):
            for pos in itertools.combinations(range(4), k):
                for kind, group in (("distinguishing", diff), ("shared", shared)):
                    inventory.append(dict(pair=[i, mate], kind=kind, size=k,
                                          free=sorted(group[p] for p in pos)))
    require(len(inventory) == 240, "mask census")
    return inventory


def erasures(w, keys, inventory, tally):
    rows = []
    for mask in inventory:
        pair = mask["pair"]
        free = np.array(mask["free"])
        alias_traces = []
        for i in pair:
            obs = keys[i].copy()
            obs[free] = 0
            compatible_ids = compatible(obs, keys)
            alias = mask["kind"] == "distinguishing" and mask["size"] == 4
            require(set(compatible_ids) == (set(pair) if alias else {i}), "identifiability")
            ends = []
            traces = []
            for lane in range(2):
                terminal, trace = settle(w, obs, obs.any(1), free, lane, tally)
                traces.append(trace)
                ends.append(symbols(terminal))
            rows.append(dict(**mask, member=i, compatible=compatible_ids, terminal=ends, **sweep_evidence(traces,free)))
            if alias:
                alias_traces.append(traces)
        if alias_traces:
            for first, other in zip(*alias_traces, strict=True):
                require(all(np.array_equal(first[k], other[k]) for k in first), "alias divergence")
    return rows


def privileged(w, obs, h, truth, blank, tally):
    free = np.flatnonzero(~obs.any(1))
    tally["pivot"] += len(free)
    fields = np.stack([w[4*g:4*g+4] @ obs.ravel() for g in free])
    order = np.argsort(-fields, axis=1, kind="stable")
    ranked = np.take_along_axis(fields, order, axis=1)
    pos = np.argmin(ranked[:, 0] - ranked[:, 1])
    pivot, seeds = free[pos], order[pos, :2]
    supplied = free[free != blank]
    start = obs.copy()
    start[supplied] = truth[supplied]
    ends, traces, support = [], [], []
    for lane in range(2):
        seeded = obs.copy()
        seeded[pivot, seeds[lane]] = 1
        seeded[free] = start[free]
        require(np.array_equal(seeded, start) and not seeded[blank].any(), "postseed override")
        terminal, trace = settle(w, seeded, obs.any(1), free, lane, tally)
        ends.append(symbols(terminal))
        traces.append(trace)
        withheld = terminal.copy()
        late = np.flatnonzero(h.any(1))
        withheld[late] = 0
        tally["support"] += len(late)
        support.append([w[4*g:4*g+4] @ withheld.ravel() for g in late])
    return dict(blank=blank, supplied=supplied, supplied_symbols=symbols(truth)[supplied],
                pivot=pivot, seed_symbols=seeds+1, terminal=ends, support=support,
                seed_overwrite=[dict(lane=l, group=pivot, ordinary_symbol=seeds[l]+1,
                    replacement_symbol=symbols(start)[pivot], ground_truth_supplied=bool(pivot != blank))
                    for l in range(2)], **sweep_evidence(traces,free)), traces


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", choices=["PB1-fixture", *(f"PB1-bank{i:02d}" for i in range(1,5))], required=True)
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    require(all(os.environ.get(v) == "1" for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS")), "single-thread environment")
    root, folder = args.root, args.out.resolve()
    fixture = root == "PB1-fixture"
    require(folder.parent == REPO/"reports/cue-basin-b/raw" and folder.name.startswith("CB1-B-"),
            "unauthorized destination")
    folder.mkdir(parents=True, exist_ok=False)
    tally = dict(visits=0, trajectories=0, support=0, pivot=0)
    fixture_extra = dict(visits=0,trajectories=0)
    status = "failed"
    try:
        run_root(args, folder, root, fixture, tally, fixture_extra)
        status = "complete"
    finally:
        save(folder/"counts.json",dict(root=root,status=status,ordinary_and_probe=tally,
             fixture_helper=fixture_extra,ordinary_accounting="PB1 calls charged in full at dispatch"))


def run_root(args, folder, root, fixture, tally, fixture_extra):
    custody = {}
    consumed, before = {}, {}
    def source(relative, names):
        path = archived(args.archive, relative, custody)
        values = arrays(path, names)
        for key, value in values.items():
            label = f"{relative}/{key}"
            consumed[label] = value
            before[label] = array_digest(value)
            if relative.startswith(shared + "/"):
                require(before[label] == receipt["array_hashes"][f"{path.name}/{key}"],
                        f"shared array receipt {label}")
        if relative.startswith(shared + "/"):
            require(receipt["artifacts"][path.name] == dict(sha256=custody[relative],
                    bytes=path.stat().st_size), f"shared file receipt {relative}")
        return values

    shared = f"reports/passive-branch-campaign/shared/{root}"
    receipt_rel = f"{shared}/receipt.json"
    receipt = json.loads(archived(args.archive,receipt_rel,custody).read_text())
    require(receipt["root"] == root and receipt["status"] == "complete", "shared receipt")
    w = source(f"{shared}/parameters.npz", ["W"])["W"]
    obs = source(f"{shared}/observations.npz", ["x","h","prefix_idx"])
    prior = source(f"{shared}/prefix.npz", ["terminal"])["terminal"]
    ev = source(f"{shared}/evaluator.npz", ["member","stratum","clean","twin_partner"])
    keys, twins = ev["clean"], ev["twin_partner"]
    require(w.dtype == np.float64 and np.array_equal(w,w.T) and np.isfinite(w).all()
            and all(not w[4*g:4*g+4,4*g:4*g+4].any() for g in range(16)), "W integrity")
    require(keys.shape == (16,16,4) and ((keys==0)|(keys==1)).all()
            and (keys.sum(axis=-1)==1).all(), "key integrity")
    raw = {}
    phase = "F" if fixture else "D"
    for tag in ("A","B"):
        path = f"reports/passive-branch-{tag.lower()}/raw/PB1-{tag}-{phase}/{root}/terminal.npz"
        raw[tag] = source(path, TRACE_KEYS)
        prefix = f"reports/passive-branch-{tag.lower()}/"
        manifest = json.loads(archived(args.archive,prefix+"raw-manifest.json",custody).read_text())
        entries = manifest if tag=="A" else manifest["files"]
        sealpath = path.removesuffix("terminal.npz")+"seal.json"
        seal = json.loads(archived(args.archive,sealpath,custody).read_text())
        for name in (path,sealpath):
            require(entries[name.removeprefix(prefix)] == dict(sha256=custody[name],
                    bytes=(args.archive/name).stat().st_size), f"terminal manifest {name}")
        require(seal["terminal_sha256"]==custody[path] and seal["root"]==root
                and seal["shared_receipt_sha256"]==custody[receipt_rel]
                and seal["policy"]==("retain" if tag=="A" else "restart")
                and not seal["inference_used_evaluator"], "terminal seal")
    save(folder/"provenance.json",dict(base=BASE,
         generating_commit=subprocess.check_output(["git","-C",str(REPO),"rev-parse","HEAD"],text=True).strip(),
         python=sys.version,numpy=np.__version__,platform=platform.platform(),dtype=w.dtype.str,
         pb1={k:receipt[k] for k in ("sources","source_commit","acquisition_stream_seeds",
             "seed_key_payload_order","mask_seeds","arrays_bytes")},
         coordinates="Archived PB1 16-group, four-symbol one-hot sensory channels; identity observation clamps.",
         sources={str(path.relative_to(REPO)):hashlib.sha256(path.read_bytes()).hexdigest()
                  for path in (Path(__file__).resolve(),REPO/"soam/passive_branch_lanes.py")}))
    save(folder/"custody.json",custody)
    schedule = masks(root,keys,twins)
    save(folder/"masks.json",schedule)
    erased = erasures(w, keys, schedule, tally)
    save(folder/"erasures.json",erased)
    access = []
    best_trace = None
    best_priority = 3
    resolving = np.flatnonzero(ev["stratum"]==0)
    require(len(resolving)==128, "resolving inventory")
    for q in resolving:
        member = ev["member"][q]
        idx = obs["prefix_idx"][q]
        x,h = obs["x"][idx],obs["h"][q]
        visible = x+h
        free = np.flatnonzero(~visible.any(1))
        require(np.array_equal(compatible(visible,keys),[member]) and len(free)==4, "original compatibility")
        truth = keys[member]
        answer = symbols(truth)
        ordinals = {}
        ordinary_hit = {}
        for tag in ("A","B"):
            tally["trajectories"]+=2
            tally["visits"]+=16
            tally["pivot"]+=4
            tally["support"]+=4
            ordinary = second(w,x,h,prior[idx] if tag=="A" else None)
            for key in TRACE_KEYS:
                require(np.array_equal(ordinary[key],raw[tag][key][q]),f"ordinary mismatch {q}/{tag}/{key}")
            ends = ordinary["states"][:,-1]
            ordinals[tag] = ends
            ordinary_hit[tag] = (ends==answer).all(axis=1).any()
            if fixture:
                for lane in range(2):
                    seeded = np.eye(5)[ordinary["states"][lane,0]][:,1:]
                    _,trace = settle(w,seeded,visible.any(1),free,lane,fixture_extra)
                    for key in trace:
                        require(np.array_equal(trace[key],ordinary[key][lane]),"fixture helper mismatch")
        interventions = []
        local_traces = []
        for blank in free:
            result,traces = privileged(w,visible,h,truth,blank,tally)
            require(result["pivot"]==ordinary["pivot"] and
                    np.array_equal(result["seed_symbols"],ordinary["categories"]+1), "seed mismatch")
            interventions.append(result)
            local_traces.append(traces)
        robust = all(np.array_equal(end,answer) for row in interventions for end in row["terminal"])
        for result,traces in zip(interventions,local_traces,strict=True):
            for lane,trace in enumerate(traces):
                hit = np.array_equal(result["terminal"][lane],answer)
                priority = 0 if robust and not all(ordinary_hit.values()) else 1 if not hit else 2
                if priority < best_priority:
                    best_priority = priority
                    best_trace = dict(root=root,row=q,member=member,blank=result["blank"],lane=lane,
                        priority=priority,robust_privileged_mask=robust,
                        truth=answer,visible=symbols(visible),order=free if lane==0 else free[::-1],
                        oracle=result,steps=trace,ordinary={tag:{k:raw[tag][k][q]
                        for k in TRACE_KEYS} for tag in raw})
        access.append(dict(row=q,member=member,mask=int(q%8),visible=symbols(visible),
                           ordinary=ordinals,privileged=interventions))
    # Each of the four free groups occurs in 2**3 subsets. Derive
    # this independently from the four erasure-size strata and their multiplicities.
    total_sizes = sum(k * math.comb(4,k) for k in range(1,5))
    require(total_sizes == 4*2**3, "subset multiplicities")
    erasure_visits = 16 * 2 * 2 * 2 * total_sizes
    resolving_visits = 128 * 6 * 2 * 2 * 4
    require(erasure_visits == 4096 and resolving_visits == 12288, "static visit inventory")
    require(tally==dict(visits=erasure_visits+resolving_visits,trajectories=2496,
                        support=3072,pivot=3072),"census mismatch")
    require(fixture_extra==dict(visits=4096 if fixture else 0,trajectories=512 if fixture else 0),
            "helper verification inventory")
    save(folder/"access.json",access)
    save(folder/"trace.json",best_trace)
    save(folder/"keys.json",dict(keys=symbols(keys),twins=twins))
    after = {label:array_digest(a) for label,a in consumed.items()}
    require(after==before, "modified input array")
    for relative,sha in custody.items():
        require(hashlib.sha256((args.archive/relative).read_bytes()).hexdigest()==sha,
                f"modified archive {relative}")
    save(folder/"array-custody.json",dict(before=before,after=after))

if __name__=="__main__":
    main()
