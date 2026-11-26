"""PB1 ordinary observation acquisition, shared first response, controls and feature recurrence."""

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from .cue_assist_common import (
    DOMAIN as ACQUISITION_DOMAIN,
)
from .cue_assist_common import (
    THREADS,
    array_hash,
    bank_arrays,
    file_info,
    fit_receiver,
    need,
    read_json,
    stream_seed,
    write_json,
)
from .cue_assist_lookup import build_table

NAMESPACE = "SOAM-130/passive-branch-v1"
ARCHIVES = ("parameters.npz", "observations.npz", "prefix.npz", "controls.npz", "evaluator.npz")
BANKS = [f"PB1-bank{i:02}" for i in range(1, 5)]
BUILDS = ("W", "D", "R0", "R1", "packed")


def feature_read(D, R, z):
    """One physical projection, both tested contexts, two sets of four actual recurrent updates."""
    need(
        D.shape == (64, 32)
        and R.shape == (2, 16, 16)
        and z.shape == (16, 4)
        and D.dtype == R.dtype == z.dtype == np.float64,
        "Feature interface",
    )
    u = (z.reshape(64) @ D).reshape(2, 16)
    states = np.zeros((2, 5, 16))
    fields = np.empty((2, 4, 16))
    for t in range(4):
        for c in (0, 1):
            fields[c, t] = 2 * (u[c] + 0.5 * (R[c] @ states[c, t]))
            states[c, t + 1] = np.tanh(fields[c, t])
    need(np.isfinite(fields).all() and np.isfinite(states).all(), "Nonfinite recurrent response")
    return {"drive": u, "feature_fields": fields, "feature_states": states}


def feature_weights(patterns):
    f = patterns.astype(np.float64)
    r = f.T @ f / len(f)
    np.fill_diagonal(r, 0)
    r /= max(1.0, float(abs(r).sum(1).max()))
    need(
        np.array_equal(r, r.T) and not np.any(r.diagonal()) and np.max(abs(r).sum(1)) <= 1 + 1e-14,
        "Feature coupling normalization",
    )
    return r


def lookup(packed, cue):
    symbols = ((packed[:, None] >> (2 * np.arange(16, dtype=np.uint32))) & 3).astype(np.uint8)
    vis = cue.any(-1)
    d = (symbols[:, vis] != cue.argmax(1)[vis]).sum(1)
    keep = d == d.min()
    need(d.min() == 0, "Missing compatible acquisition")
    z = np.zeros((16, 4))
    for record in symbols[keep]:
        z[np.arange(16), record] += 1
    z /= keep.sum()
    z[vis] = cue[vis]
    return z, keep


def load_fields(bank_dir, root, phase, expected_receipt_sha, requests):
    bank_dir = Path(bank_dir)
    path = bank_dir / "receipt.json"
    need(
        path.resolve() == path and file_info(path)["sha256"] == expected_receipt_sha,
        "Shared receipt custody",
    )
    r = read_json(path)
    need(r["status"] == "complete" and r["root"] == root and r["phase"] == phase, "Bank provenance")
    out = {}
    for name, names in requests.items():
        need(name in ARCHIVES, "Unregistered shared archive")
        p = bank_dir / name
        need(p.resolve() == p and file_info(p) == r["artifacts"][name], "Shared file identity")
        with np.load(p, allow_pickle=False) as f:
            for key in names:
                v = f[key]
                need(
                    key not in out and array_hash(v) == r["array_hashes"][f"{name}/{key}"],
                    "Shared array identity",
                )
                v.flags.writeable = False
                out[key] = v
    return out


def mask_rng(root, pair):
    key = f"{NAMESPACE}/{root}/unseen-masks/{pair}".encode()
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "little")
    return np.random.Generator(np.random.PCG64(seed)), seed


def observations(root, clean, twins, order):
    import itertools

    codes = clean.argmax(-1)
    schedules = {}
    seeds = {}
    for i, p in enumerate(order):
        pair = int(p) // 2
        if pair in schedules:
            continue
        diff = np.flatnonzero(codes[i] != codes[twins[i]])
        common = np.flatnonzero(codes[i] == codes[twins[i]])
        need(len(diff) == 4 and len(common) == 12, "Twin spacing")
        gen, seed = mask_rng(root, pair)
        seeds[pair] = seed
        choices = list(itertools.combinations(common, 2))
        rows = []
        for j in gen.choice(len(choices), 8, replace=False):
            shared = choices[j]
            rows.append((tuple(diff) + shared, (gen.choice(diff), gen.choice(shared)), shared))
        schedules[pair] = rows
    x = np.empty((128, 16, 4))
    h = np.zeros((256, 16, 4))
    members = np.repeat(np.arange(16, dtype=np.int64), 16)
    strata = np.tile(np.repeat(np.arange(2, dtype=np.int64), 8), 16)
    masks = np.tile(np.arange(8, dtype=np.int64), 32)
    idx = members * 8 + masks
    for i, (m, s, k) in enumerate(zip(members, strata, masks, strict=True)):
        missing, resolves, alias = schedules[int(order[m]) // 2][k]
        if s == 0:
            x[idx[i]] = clean[m]
            x[idx[i], list(missing)] = 0
        observed = list(resolves if s == 0 else alias)
        h[i, observed] = clean[m, observed]
    first = x[idx]
    need(
        np.all(first.sum((1, 2)) == 10) and np.all(h.sum((1, 2)) == 2) and not (first * h).any(),
        "View geometry",
    )
    mates = twins[members] * 16 + strata * 8 + masks
    for view, nmatch in ((first, np.full(256, 2)), (first + h, 1 + strata)):
        compatible = ((view[:, None] == clean[None]).all(-1) | ~view.any(-1)[:, None]).all(-1)
        need(
            np.all(compatible[np.arange(256), members])
            and np.array_equal(compatible.sum(1), nmatch),
            "Identifiability mismatch",
        )
        need(np.array_equal((view == view[mates]).all((1, 2)), nmatch == 2), "Twin equivalence")
    return (
        {"x": x, "h": h, "prefix_idx": idx},
        {
            "member": members,
            "stratum": strata,
            "mask": masks,
            "twin_partner": twins,
            "clean": clean,
        },
        seeds,
    )


def collect(rows):
    return {k: np.stack([r[k] for r in rows]) for k in rows[0]}


def receiver_scores(features, truth):
    good = ((features >= 0) == (truth >= 0)).all(-1)
    accept = abs(features).min(-1) >= 0.5
    return {
        "n": good.size,
        "exact": int(good.sum()),
        "errors": int(((features >= 0) != (truth >= 0)).sum()),
        "accepted": int(accept.sum()),
        "accepted_wrong": int((accept & ~good).sum()),
        "min_member_exact": int(good.reshape(16, -1).sum(1).min()),
        "member_exact": good.reshape(16, -1).sum(1).tolist(),
    }


class Materializer:
    def __init__(self, path):
        self.start_cpu = time.process_time()
        self.start_wall = time.monotonic()
        r = read_json(path)
        root = Path.cwd().resolve()
        names = ["PB1-fixture"] if r["phase"] == "fixture" else BANKS
        need(
            r["campaign"] == "SOAM-130"
            and r["numerical_release"] is True
            and r["phase"] in ("fixture", "science")
            and r["roots"] == names
            and r["module"] == "soam.passive_branch_common"
            and r["caps"]["builds"] == 5 * len(names),
            "Release",
        )
        need(
            r["expected_worktree"] == str(root)
            and os.environ.get("PYTHONPATH") == str(root)
            and r["expected_python"] == sys.executable
            and all(os.environ.get(k) == "1" for k in THREADS),
            "Launch environment",
        )
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        need(head == r["source_commit"], "Source commit")
        roster = r["source_hashes"]
        expected = {
            "soam/__init__.py",
            "soam/passive_branch_common.py",
            "soam/passive_branch_lanes.py",
            "soam/cue_assist_common.py",
            "soam/cue_assist_lookup.py",
            "docs/PASSIVE_BRANCH_COMPLETION.md",
        }
        need(expected <= roster.keys(), "Missing frozen source paths")
        for n, v in roster.items():
            p = (root / n).resolve()
            need(p.is_relative_to(root) and file_info(p)["sha256"] == v, "Changed source: " + n)
        for n, m in list(sys.modules.items()):
            if n == "soam" or n.startswith("soam."):
                need(
                    Path(m.__file__).resolve().relative_to(root).as_posix() in roster,
                    "Unexpected imported source",
                )
        need(
            Path(__file__).resolve() == root / "soam/passive_branch_common.py", "Entry file custody"
        )
        subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *roster], check=True)
        self.release = r
        self.output = Path(r["output_dir"])
        self.shared = Path(r["shared_dir"])
        need(
            all(p.is_absolute() and p.resolve() == p for p in (self.output, self.shared))
            and not self.output.is_relative_to(self.shared)
            and not self.shared.is_relative_to(self.output),
            "Output paths",
        )
        need(all(not (self.shared / bank).exists() for bank in names), "Bank previously attempted")
        self.output.mkdir(parents=True, exist_ok=False)
        self.dirs = [self.output]
        self.receipt = {
            "status": "started",
            "job_id": r["job_id"],
            "source_commit": head,
            "source_hashes": roster,
            "source_fingerprint": hashlib.sha256(
                json.dumps(roster, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            "release_sha256": file_info(path)["sha256"],
            "phase": r["phase"],
            "roots": names,
            "attempts": [],
            "banks": {},
            "numpy": np.__version__,
            "python": sys.version,
            "torch": str(torch.__version__),
            "executable": sys.executable,
            "worktree": str(root),
            "argv": sys.argv,
            "caps": r["caps"],
        }
        self.persist()
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        torch.use_deterministic_algorithms(True)

    def persist(self):
        self.receipt["cpu_seconds"] = time.process_time() - self.start_cpu
        self.receipt["wall_seconds"] = time.monotonic() - self.start_wall
        write_json(self.output / "job.json", self.receipt)

    def guard(self):
        cap = self.release["caps"]
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
        size = sum(p.stat().st_size for d in self.dirs for p in d.rglob("*") if p.is_file())
        need(
            time.process_time() - self.start_cpu <= cap["cpu_seconds"]
            and time.monotonic() - self.start_wall <= cap["wall_seconds"]
            and rss <= cap["rss_bytes"]
            and size + 65536 <= cap["artifact_bytes"],
            "Resource reservation",
        )

    def take_build(self, root, k):
        a = self.receipt["attempts"]
        i = len(a)
        need(
            i < self.release["caps"]["builds"]
            and self.release["roots"][i // 5] == root
            and BUILDS[i % 5] == k,
            "Duplicate, out-of-order or over-budget build",
        )
        a.append({"root": root, "structure": k})
        self.persist()
        self.guard()


def normalized(value):
    return np.asarray(value, dtype=np.float64)


def build_bank(job, root):
    from .passive_branch_lanes import first, fit_cue

    dest = job.shared / root
    dest.mkdir(parents=True, exist_ok=False)
    job.dirs.append(dest)
    rec = {"root": root, "phase": job.release["phase"], "status": "started", "domain": NAMESPACE}
    job.receipt["banks"][root] = rec
    job.persist()
    clean, y, twins, order = bank_arrays(f"{NAMESPACE}/{root}", rec)
    observations_data, ev, mask_seeds = observations(root, clean, twins, order)
    x, h, index = (observations_data[k] for k in ("x", "h", "prefix_idx"))
    ev["payloads"] = y
    params = {}
    job.take_build(root, "W")
    params["W"] = fit_cue(clean)
    job.take_build(root, "D")
    D, singular = fit_receiver(clean, y)
    params["D"] = D
    rs = []
    for c in (0, 1):
        job.take_build(root, "R" + str(c))
        rs.append(feature_weights(y[:, c]))
    R = params["R"] = np.stack(rs)
    job.take_build(root, "packed")
    params["packed"] = build_table(clean)
    for v in params.values():
        v.flags.writeable = False
    start_parameter_hashes = {k: array_hash(v) for k, v in params.items()}
    counts = {
        "prefix_trajectories": 0,
        "pivot_group_fields": 0,
        "cue_update_group_fields": 0,
        "stage2_projections": 0,
        "context_feature_updates": 0,
        "lookup_scans": 0,
    }
    limits = {
        "prefix_trajectories": 128,
        "pivot_group_fields": 128 * 6,
        "cue_update_group_fields": 128 * 24,
        "stage2_projections": 1040,
        "context_feature_updates": 8320,
        "lookup_scans": 384,
    }

    def charge(k, n=1):
        need(counts[k] + n <= limits[k], "Exceeded registered work: " + k)
        counts[k] += n

    def featurize(z):
        charge("stage2_projections")
        charge("context_feature_updates", 8)
        return feature_read(D, R, z)

    rec["counts"] = counts
    p_rows = []
    for i, cue in enumerate(x):
        if i % 32 == 0:
            job.guard()
            job.persist()
        charge("prefix_trajectories")
        charge("pivot_group_fields", 6)
        charge("cue_update_group_fields", 24)
        trace = first(params["W"], cue)
        need(
            trace["terminal"].shape == (2, 16, 4) and np.array_equal(trace["weights"], [0.5, 0.5]),
            "Prefix lane contract",
        )
        features = collect([featurize(z) for z in trace["terminal"]])
        trace.update(features)
        trace["mixed_features"] = features["feature_states"][:, :, -1].mean(0)
        trace["mixed_cue"] = trace["terminal"].mean(0)
        p_rows.append(trace)
    prefix = collect(p_rows)
    prefix_twin = twins[np.repeat(np.arange(16), 8)] * 8 + np.tile(np.arange(8), 16)
    for key, v in prefix.items():
        need(
            v.tobytes() == v[prefix_twin].tobytes(),
            "Unequal states for identical first inputs: " + key,
        )
    controls = {}
    for name, views in (
        ("raw_first", x),
        ("kv_first", x),
        ("raw_final", x[index] + h),
        ("kv_final", x[index] + h),
        ("clean", clean),
    ):
        recon = []
        fdata = []
        matches = []
        for i, view in enumerate(views):
            if i % 32 == 0:
                job.guard()
                job.persist()
            if name.startswith("kv"):
                charge("lookup_scans")
                z, good = lookup(params["packed"], view)
                matches.append(good)
            else:
                z = view
            recon.append(z)
            fdata.append(featurize(z))
        z = np.stack(recon)
        blocks = collect(fdata)
        controls[name + "_cue"] = z
        controls[name + "_features"] = blocks["feature_states"][:, :, -1]
        for k, v in blocks.items():
            controls[name + "_" + k] = v
        if matches:
            controls[name + "_matches"] = np.asarray(matches)
    need(counts == limits, "Finite inventory mismatch")
    need(
        all(start_parameter_hashes[k] == array_hash(v) for k, v in params.items()),
        "Persistent mutation",
    )
    pub = {
        "parameters.npz": params,
        "observations.npz": observations_data,
        "prefix.npz": prefix,
        "controls.npz": controls,
    }
    for name, fields in pub.items():
        np.savez_compressed(dest / name, **fields)
    sealed = {name: file_info(dest / name) for name in pub}
    write_json(dest / "pre-score.json", sealed)
    # Only after sealing actual cue/feature reads, diagnose using evaluator identity and features.
    clean_read = controls["clean_features"]
    need(
        np.array_equal(clean_read >= 0, y >= 0) and np.all(abs(clean_read) >= 0.5),
        "Clean recurrent calibration",
    )
    need(np.allclose(controls["clean_drive"], y, atol=1e-10, rtol=0), "Clean D interpolation")
    member = ev["member"]
    strata = ev["stratum"]
    mask = ev["mask"]
    final_twin = twins[member] * 16 + strata * 8 + mask
    for name, scope in (
        ("raw_first", "first"),
        ("kv_first", "first"),
        ("raw_final", "final"),
        ("kv_final", "final"),
    ):
        matches = controls.get(name + "_matches")
        if scope == "first":
            truth = y[np.repeat(np.arange(16), 8)]
            pred = controls[name + "_features"]
            mate = prefix_twin
            alias = np.ones(128, dtype=bool)
        else:
            truth = y[member]
            pred = controls[name + "_features"]
            mate = final_twin
            alias = strata == 1
        if matches is not None:
            need(np.array_equal(matches.sum(1), 1 + alias.astype(int)), "Lookup alias count")
            if scope == "final":
                need(np.array_equal(pred[~alias], clean_read[member[~alias]]), "Resolvable ceiling")
        for suffix in ("features", "cue", "feature_fields", "feature_states", "drive"):
            v = controls[name + "_" + suffix]
            need(v[alias].tobytes() == v[mate[alias]].tobytes(), "Identical-control divergence")
        by = rec.setdefault("control_scores", {})[name] = {}
        for label, take in (
            (("first", alias),) if scope == "first" else (("resolves", ~alias), ("still", alias))
        ):
            s = receiver_scores(pred[take], truth[take])
            if label != "resolves":
                need(
                    2 * s["exact"] <= s["n"] and 2 * s["accepted_wrong"] >= s["accepted"],
                    "Ambiguity",
                )
            by[label] = s
    truth = y[np.repeat(np.arange(16), 8)]
    first_scores = receiver_scores(prefix["mixed_features"], truth)
    need(
        2 * first_scores["exact"] <= first_scores["n"]
        and 2 * first_scores["accepted_wrong"] >= first_scores["accepted"],
        "Shared prefix ambiguity bound",
    )
    np.savez_compressed(dest / "evaluator.npz", **ev)
    pub["evaluator.npz"] = ev
    # Indexed provenance for every emitted prefix/control error. Parent templates specify actual source arrays.
    dag = {
        "schema": "PB1 indexed shared provenance v1",
        "root": root,
        "templates": {
            "prefix": "observations.x[i] -> W + first pivot/seeds -> prefix.states[i,lane,0..2] & visit -> terminal; D + terminal -> drive -> R[c] + feature_states[i,lane,c,t=0..4] and feature_fields[t=0..3] -> weights/equal mix -> mixed_features[i,c] -> sign/accept -> evaluator-only truth",
            "raw_first": "observations.x[i] -> raw_first_cue[i] -> D/drive -> four R[c] fields/states -> features[i,c] -> sign/accept -> truth",
            "kv_first": "observations.x[i] + packed acquired cues -> kv_first_matches[i,:] -> tied mean/clamp -> cue -> D/drive -> four R[c] fields/states -> features[i,c] -> sign/accept -> truth",
            "raw_final": "observations.x[prefix_idx[i]] + h[i] -> clamped union -> raw_final_cue -> D/drive -> four R[c] fields/states -> features[i,c] -> sign/accept -> truth",
            "kv_final": "observations.x[prefix_idx[i]] + h[i] + packed cues -> exact compatibility mask -> tied mean/clamp -> kv_final_cue -> D/drive -> four R[c] fields/states -> features[i,c] -> sign/accept -> truth",
        },
        "errors": {},
    }
    for name in dag["templates"]:
        pred = prefix["mixed_features"] if name == "prefix" else controls[name + "_features"]
        ids = member if name.endswith("final") else np.repeat(np.arange(16), 8)
        accepted = abs(pred).min(-1) >= 0.5
        wrong = ((pred >= 0) != (y[ids] >= 0)).any(-1)
        dag["errors"][name] = np.argwhere(accepted & wrong).tolist()
    write_json(dest / "shared-dag.json", dag)
    need(all(file_info(dest / n) == v for n, v in sealed.items()), "Unsealed scoring inputs")
    rec.update(
        status="complete",
        sources=job.receipt["source_hashes"],
        source_commit=job.receipt["source_commit"],
        receipt_scope="one physical materialization, no scientific bank reuse",
        first_shared_scores=first_scores,
        clean_exact=32,
        clean_acquisition_bindings=32,
        seed_key_payload_order=f"{ACQUISITION_DOMAIN}/{NAMESPACE}/{root}",
        acquisition_stream_seeds={
            "keys_per_pair": [stream_seed(f"{NAMESPACE}/{root}", "keys", i) for i in range(8)],
            "payloads_per_pair": [
                stream_seed(f"{NAMESPACE}/{root}", "payloads", i) for i in range(8)
            ],
            "acquisition_order": stream_seed(f"{NAMESPACE}/{root}", "acquisition-order"),
        },
        mask_seeds=mask_seeds,
        singular_values=singular.tolist(),
        arrays_bytes={k: v.nbytes for k, v in params.items()},
        array_hashes={
            f"{n}/{k}": array_hash(v) for n, part in pub.items() for k, v in part.items()
        },
        artifacts={p.name: file_info(p) for p in sorted(dest.iterdir()) if p.is_file()},
    )
    write_json(dest / "receipt.json", rec)
    for p in dest.iterdir():
        if p.is_file():
            p.chmod(0o444)
    job.guard()
    job.persist()


def main():
    from . import passive_branch_lanes  # verify the actual shared cue module before materialization

    need(callable(passive_branch_lanes.first), "Missing cue-stage primitive")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    job = Materializer(args.release)
    try:
        for root in job.release["roots"]:
            build_bank(job, root)
        need(
            len(job.receipt["attempts"]) == job.release["caps"]["builds"],
            "Unfinished build inventory",
        )
        job.receipt["status"] = "complete"
        job.guard()
    except BaseException as exc:
        job.receipt.update(status="stopped", error=repr(exc))
        raise
    finally:
        job.persist()


if __name__ == "__main__":
    main()
