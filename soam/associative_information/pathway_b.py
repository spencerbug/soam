"""Frozen single-query, fixed-route crossover on four previously scored checkpoints."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from soam.capacity.models import fingerprint
from soam.capacity.runner import rss_bytes
from soam.sparse_modulation.common import THREAD_ENV
from soam.sparse_modulation.track_a import build_model, gather_mv

from .data import array_digest
from .neural_b import CONFIG, require_activity, summaries
from .run_b import verify_modules

ROOTS = (251125101, 251125102, 251125103, 251125104)
MODES = ("E", "G", "C+", "H+", "C-", "H-")
SOURCES = {
    "E": ("x", "x"),
    "G": ("k", "k"),
    "C+": ("k", "x"),
    "H+": ("x", "k"),
    "C-": ("a", "x"),
    "H-": ("x", "a"),
}
BASE = Path("reports/associative-information-campaign")
LOCKS = {
    "A": Path("reports/associative-information-a/archive-manifest.json"),
    "B": Path("reports/associative-information-b/analysis/raw-manifest.json"),
}
R1 = "bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e"
PROTOCOL = "docs/ASSOCIATIVE_INFORMATION_ROUND2.md"
REGISTRATION = "reports/associative-information-r2-b/execution-v1.json"
R1_FREEZE = BASE / "source-freeze-v1.json"
ARTIFACT_SCOPE = None


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def obj(path):
    return json.loads(path.read_text())


def write(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    encoded = (json.dumps(data, sort_keys=True, allow_nan=False, indent=1) + "\n").encode()
    if ARTIFACT_SCOPE and path.is_relative_to(ARTIFACT_SCOPE[0]):
        check_artifacts(*ARTIFACT_SCOPE, reserve=len(encoded))
    tmp.write_bytes(encoded)
    tmp.replace(path)


def arrays(path):
    with np.load(path, allow_pickle=False) as f:
        return {name: f[name] for name in f.files}


def identical(actual, expected, what):
    a, b = np.asarray(actual), np.asarray(expected)
    require(a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes(), what)


def gate(root, release_path, job, output=None):
    r = obj(release_path)
    main = Path(r["canonical_main"]).resolve(strict=True)
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    spec = obj(root / REGISTRATION)["jobs"][job]
    for k, val in dict(
        campaign="SOAM-122",
        protocol_version=2,
        numerical_release=True,
        track="B",
        approved_allocation="AI-72-2026-11-25",
        job_id=job,
        expected_worktree=str(root),
        expected_python=sys.executable,
        roots=list(ROOTS),
        generating_commit=checkout,
        **spec,
    ).items():
        require(r.get(k) == val, f"Conflicting numerical release field {k}")
    require(root == Path.cwd().resolve() and os.environ.get("PYTHONPATH") == str(root), "worktree")
    require(all(os.environ.get(k) == "1" for k in THREAD_ENV), "thread environment")
    roster = r["source_hashes"]
    frozen = obj(root / R1_FREEZE)
    require(frozen["source_fingerprint"] == R1, "historical source identity")
    for path, digest in frozen["source_hashes"].items():
        require(sha(root / path) == digest, f"Historical scientific source changed: {path}")
    require(
        set(obj(root / REGISTRATION)["required_source_paths"]) <= roster.keys(),
        "incomplete scientific provenance",
    )
    digest = hashlib.sha256(
        json.dumps(roster, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    require(digest == r["source_fingerprint"], "source fingerprint")
    for name, expected in roster.items():
        p = (root / name).resolve(strict=True)
        require(p.is_relative_to(root) and sha(p) == expected, f"Source differs: {name}")
    verify_modules(root, roster)
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--"], cwd=root, check=True)
    subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", *roster],
        cwd=root,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    out = Path(r["output"])
    require(
        out.is_absolute() and out == out.resolve() and (output is None or output.absolute() == out),
        "output custody",
    )
    require(out == main / "runs/associative-information/R2-B" / job, "canonical target mismatch")
    require(not out.exists(), "output already exists")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    require(torch.get_num_threads() == torch.get_num_interop_threads() == 1, "torch threads")
    out.mkdir(parents=True)
    global ARTIFACT_SCOPE
    ARTIFACT_SCOPE = out, spec["caps"]["artifact_bytes"]
    return r, out


class Counter:
    """Bound ordered calls before each invocation; checkpoint progress without a query-level file."""

    def __init__(self, plan, limit, dest=None, caps=None):
        self.plan = plan
        self.limit = limit
        self.counts = {k: 0 for k in plan}
        self.constructed = 0
        self.total = 0
        self.current = None
        self.dest = dest
        self.caps = caps
        self.index = {key: i for i, key in enumerate(plan)}
        self.durable = None
        if dest:
            self.durable = np.lib.format.open_memmap(
                dest / "counts.npy", mode="w+", dtype=np.int64, shape=(len(plan),)
            )
            self.durable[:] = 0
        self.started = time.monotonic()
        self.cpu = time.process_time()
        self.status = "running"
        self.persist()

    def construct(self):
        require(self.constructed < self.limit, "constructor limit")
        self.constructed += 1
        self.persist()

    def begin(self, key):
        require(
            key in self.plan
            and self.counts[key] == 0
            and (self.current is None or self.counts[self.current] == self.plan[self.current]),
            "unknown, duplicate or incomplete condition",
        )
        require(
            key == next(k for k, n in self.plan.items() if self.counts[k] < n), "condition order"
        )
        self.current = key
        self.persist()

    def take(self, key, ordinal):
        require(
            self.current == key and ordinal == self.counts[key] and ordinal < self.plan[key],
            "duplicate, unregistered or exhausted call",
        )
        self.counts[key] += 1
        self.total += 1
        if self.durable is not None:
            self.durable[self.index[key]] = self.counts[key]
        if self.total % 32 == 0:
            self.check_limits()
            self.persist()

    def check_limits(self):
        if self.caps:
            require(
                time.process_time() - self.cpu < self.caps["cpu_seconds"]
                and time.monotonic() - self.started < self.caps["wall_seconds"]
                and rss_bytes() <= self.caps["rss_bytes"],
                "job resource limit",
            )
            check_artifacts(self.dest, self.caps["artifact_bytes"], reserve=4096)

    def persist(self, error=None):
        if self.dest:
            write(
                self.dest / "attempt.json",
                {
                    "status": self.status,
                    "counts": self.counts,
                    "constructors": self.constructed,
                    "forwards": self.total,
                    "fits": 0,
                    "error": error,
                    "process_cpu_seconds": time.process_time() - self.cpu,
                    "wall_seconds": time.monotonic() - self.started,
                },
            )

    def finish(self):
        require(self.counts == self.plan and self.constructed == self.limit, "incomplete job")
        self.check_limits()
        self.status = "complete"
        self.persist()


def antithetic(x, k):
    absent = x == 0
    require(
        x.shape == k.shape
        and x.shape[-1] == 16
        and np.all(abs(k) == 1)
        and np.all(absent.sum(-1) == 4)
        and np.array_equal(x[~absent], k[~absent]),
        "mask or clean key",
    )
    return np.where(absent, -k, x)


def controller_drive(model, key):
    return ((key / 4) @ model.q.T) @ model.encoder.T + model.encoder_bias


def content_drive(model, key, routes):
    return gather_mv(model.p[routes], key) + model.hb[routes]


@torch.no_grad()
def split_forward(model, controller_key, content_key, routes):
    """Preserve assignment, simultaneous update order and readout of Addressed.forward."""
    require(
        controller_key.shape == content_key.shape == (1, 16) and routes.shape == (1, 10),
        "single-query contract",
    )
    mu = controller_drive(model, controller_key)
    drive = content_drive(model, content_key, routes)
    c = torch.tanh(mu)
    h = content_key.new_zeros((1, 10))
    hh = model.hh[routes[:, :, None], routes[:, None, :]]
    hc = model.hc[routes]
    ch = model.ch.T[routes].transpose(1, 2)
    trace, gates = [], []
    for _ in range(12):
        qc = c @ model.cc.T + 4 * mu + model.cb
        qc = qc + gather_mv(ch, h)
        qh = gather_mv(hh, h) + gather_mv(hc, c) + drive
        g = torch.sigmoid(c)
        h = 0.5 * h + 0.5 * torch.tanh(qh * g)
        c = 0.5 * c + 0.5 * torch.tanh(qc)
        trace.append(torch.stack(((h != 0).sum(-1), (c != 0).sum(-1)), dim=-1))
        gates.append(g)
    logits = c @ model.dc.T + model.output_bias
    logits = logits + gather_mv(model.dh.T[routes].transpose(1, 2), h)
    nonzero = torch.stack(trace, dim=1).numpy()
    activity = np.concatenate((np.full_like(nonzero, 10), nonzero), axis=-1).astype(np.uint8)
    require_activity(activity, "modulated")
    gs = torch.stack(gates, 1).numpy()
    require(torch.isfinite(logits).all().item() and np.all((0 < gs) & (gs < 1)), "nonfinite read")
    return logits.numpy()[0], activity[0], gs[0], mu.numpy()[0], drive.numpy()[0]


def checked_file(raw, manifests, track, trial, name, receipt):
    rel = f"{trial}/{name}"
    p = raw / track / rel
    expected = manifests[track][rel]
    require(
        p.resolve(strict=True) == p
        and p.stat().st_size == expected["bytes"]
        and sha(p) == expected["sha256"],
        f"Unsealed input {track}/{rel}",
    )
    receipt[f"{track}/{rel}"] = expected
    return p


def load_bank(root, raw, manifests, counter, receipt):
    idx = ROOTS.index(root) + 1
    atrial, btrial = f"AI1-A-C{idx:02d}-M16-TABLE", f"AI1-B-C{idx:02d}-M16-MOD-CUE"

    def source(track, name):
        return checked_file(
            raw, manifests, track, atrial if track == "A" else btrial, name, receipt
        )

    b = obj(source("B", "result.json"))
    ar = obj(source("A", "result.json"))
    a_attempt = obj(source("A", "attempt.json"))
    require(
        a_attempt["source"] == R1
        and a_attempt["status"] == "complete"
        and ar["no_write"]
        and obj(source("B", "attempt.json"))["status"] == "complete"
        and b["scope"]["source"] == R1,
        "original trial provenance",
    )
    require(
        b["trial"]["id"] == btrial
        and b["trial"]["root"] == root
        and b["config"] == CONFIG
        and ar["row"]["id"] == atrial
        and ar["row"]["root"] == root,
        "bank custody",
    )
    anchors = {
        k: arrays(source("B", n + ".npz"))
        for k, n in (("O", "screen"), ("E", "clean_latch"), ("G", "clean"))
    }
    ds = {}
    for split, anchor in (("clean", "G"), ("screen", "E")):
        v = arrays(source("A", split + ".npz"))
        dataset = {
            "x": v["x"].astype(np.float64),
            "y": v["payload"].astype(np.float64),
            "identity": v["id"].astype(np.int64),
            "mask_ids": v["mask_id"].astype(np.int64),
        }
        n = 16 if split == "clean" else 1024
        require(
            dataset["x"].shape == dataset["y"].shape == (n, 16)
            and np.array_equal(dataset["identity"], np.repeat(np.arange(16), n // 16))
            and np.all(abs(dataset["y"]) == 1),
            "shared input shape/order",
        )
        hashes = {k: array_digest(val) for k, val in dataset.items()}
        require(hashes == b["data_hashes"][split] == ar["data"]["splits"][split], "data mismatch")
        require(np.array_equal(v["prediction"], dataset["y"]), "direct table baseline")
        for letter in ("G",) if anchor == "G" else ("E", "O"):
            z = anchors[letter]
            mode = {"G": "clean", "O": "screen", "E": "clean_latch"}[letter]
            ev = b["evaluations"][mode]
            require(
                ev["no_write"]
                and {k: array_digest(val) for k, val in z.items()} == ev["array_hashes"],
                "archived array provenance",
            )
            require(
                ev["actual_input_sha256"] == hashes["x"]
                and np.array_equal(z["mask_ids"], dataset["mask_ids"])
                and np.array_equal(z["identity"], dataset["identity"])
                and np.array_equal(z["prediction"] != dataset["y"], z["wrong"])
                and np.array_equal(z["logits"] >= 0, z["prediction"] > 0),
                "archive scoring",
            )
        ds[split] = dataset
    s = ds["screen"]
    ids = s["identity"]
    require(np.array_equal(s["y"], ds["clean"]["y"][ids]), "target mismatch")
    k = ds["clean"]["x"][ids]
    opposite = antithetic(s["x"], k)
    rt = anchors["G"]["routes"].astype(np.int64)
    require(
        rt.shape == (16, 10)
        and np.all((rt >= 0) & (rt < 64))
        and np.all(np.diff(np.sort(rt, axis=1), axis=1) > 0)
        and np.array_equal(rt[ids], anchors["E"]["routes"]),
        "ordered support mismatch",
    )
    counter.construct()
    model = build_model("modulated", root, 16, CONFIG, None)
    model.load_state_dict(
        torch.load(source("B", "selected.pt"), map_location="cpu", weights_only=True), strict=True
    )
    model.eval()
    require(fingerprint(model) == b["fit"]["selected_hash"], "selected tensor mismatch")
    return {
        "model": model,
        "anchors": anchors,
        "ds": ds,
        "routes": torch.from_numpy(rt),
        "inputs": {n: torch.from_numpy(v) for n, v in {"x": s["x"], "k": k, "a": opposite}.items()},
        "clean_key": torch.from_numpy(ds["clean"]["x"]),
        "selected": b["fit"]["selected_hash"],
        "resources": b["resources"],
        "predictions": {},
        "condition_receipts": {},
        "projections": {},
    }


def run_condition(bank, root, mode, counter):
    ids = bank["ds"]["screen"]["identity"]
    n = 16 if mode == "G" else len(ids)
    key = f"{root}/{mode}"
    counter.begin(key)
    model = bank["model"]
    require(fingerprint(model) == bank["selected"], "pre-read model")
    p = bank["predictions"][mode] = np.empty((n, 16), np.float64)
    if mode != "G":
        # Save actual preactivations for the three distinct inputs on both projections.
        mu_name, drive_name = SOURCES[mode]
        for name in (f"mu_{mu_name}", f"drive_{drive_name}"):
            if name not in bank["projections"]:
                bank["projections"][name] = np.empty((n, 10), np.float64)
    anchor = bank["anchors"].get(mode)
    agg = None
    count_min, count_max = np.full(4, 255), np.zeros(4, dtype=np.int64)
    gate_min, gate_max = 1.0, 0.0
    for i in range(n):
        t = i if mode == "G" else ids[i]
        route = bank["routes"][t : t + 1]
        if mode == "G":
            xc = xh = bank["clean_key"][i : i + 1]
        else:
            xc, xh = (bank["inputs"][name][i : i + 1] for name in SOURCES[mode])
        counter.take(key, i)
        val, activity, g, mu, drive = split_forward(model, xc, xh, route)
        p[i] = val
        np.minimum(count_min, activity.min(0), out=count_min)
        np.maximum(count_max, activity.max(0), out=count_max)
        gate_min, gate_max = min(gate_min, float(g.min())), max(gate_max, float(g.max()))
        if mode != "G":
            bank["projections"][f"mu_{mu_name}"][i] = mu
            bank["projections"][f"drive_{drive_name}"][i] = drive
        if anchor is not None:
            identical(val, anchor["logits"][i], "diagonal raw logit bytes")
            identical(activity, anchor["activity"][i], "stepwise participation")
            require(np.array_equal(route.numpy()[0], anchor["routes"][i]), "anchor support")
            if i == 0:
                identical(g, anchor["first_actual_gates"], "anchor gains")
                agg = summaries(g[None])
            else:
                np.minimum(agg[..., 0], g, out=agg[..., 0])
                np.maximum(agg[..., 1], g, out=agg[..., 1])
                agg[..., 2] += g
    if agg is not None:
        identical(agg, anchor["gates_min_max_sum"], "diagonal gate sums")
    after = fingerprint(model)
    require(after == bank["selected"], "post-read model")
    bank["condition_receipts"][mode] = {
        "physical_queries": n,
        "steps_per_query": 12,
        "state_sha256_before_and_after": after,
        "ordered_inputs": SOURCES[mode],
        "activity_order": [
            "content_served",
            "controller_served",
            "content_nonzero",
            "controller_nonzero",
        ],
        "activity_min": count_min.tolist(),
        "activity_max": count_max.tolist(),
        "actual_gate_min": gate_min,
        "actual_gate_max": gate_max,
        "rank_comparisons": 0,
    }


def projection_stats(base, correct, opposite):
    pos, neg = correct - base, opposite - base
    residual = np.max(abs(pos + neg), axis=1)
    scale = np.maximum(
        1, np.maximum.reduce([np.max(abs(m), axis=1) for m in (correct, opposite, base)])
    )
    require(np.all(residual <= 1e-12 * scale), "signed projection arithmetic")
    p, n = np.linalg.norm(pos, axis=1), np.linalg.norm(neg, axis=1)
    dot = (pos * neg).sum(1)
    keep = (p > 0) & (n > 0)

    def desc(v):
        return [float(v.min()), float(v.mean()), float(v.max())] if v.size else None

    return {
        "correct_norm_min_mean_max": desc(p),
        "opposite_norm_min_mean_max": desc(n),
        "dot_min_mean_max": desc(dot),
        "sum_norm_min_mean_max": desc(np.linalg.norm(pos + neg, axis=1)),
        "cosine_min_mean_max": desc(dot[keep] / (p[keep] * n[keep])),
        "exact_zero_either": int((~keep).sum()),
        "near_zero_either": int(((p <= 1e-12) | (n <= 1e-12)).sum()),
    }


def score(logits, truth, ids):
    wrong = (logits >= 0) != (truth > 0)
    hit = ~wrong.any(1)
    cnt = np.bincount(ids[hit], minlength=16)
    return (
        wrong,
        hit,
        {
            "exact": int(hit.sum()),
            "errors": int(wrong.sum()),
            "per_key": cnt.tolist(),
            "worst": int(cnt.min()),
            "worst_keys": np.flatnonzero(cnt == cnt.min()).tolist(),
            "per_bit_errors": wrong.sum(0).tolist(),
            "per_key_errors": [int(wrong[ids == t].sum()) for t in range(16)],
        },
    )


def paired(a, b, ids, take=None):
    take = np.ones(len(ids), bool) if take is None else take
    wa, ha, _ = a
    wb, hb, _ = b
    repaired, lost = take & ha & ~hb, take & ~ha & hb
    return {
        "queries": int(take.sum()),
        "opportunities": int((take & ~hb).sum()),
        "repaired": int(repaired.sum()),
        "lost": int(lost.sum()),
        "net": int(repaired.sum() - lost.sum()),
        "both_wrong": int((take & ~ha & ~hb).sum()),
        "both_right": int((take & ha & hb).sum()),
        "per_key_opportunity": np.bincount(ids[take & ~hb], minlength=16).tolist(),
        "per_key_both_wrong": np.bincount(ids[take & ~ha & ~hb], minlength=16).tolist(),
        "per_key_repaired": np.bincount(ids[repaired], minlength=16).tolist(),
        "per_key_lost": np.bincount(ids[lost], minlength=16).tolist(),
        "per_bit_repaired": (~wa[take] & wb[take]).sum(0).tolist(),
        "per_bit_lost": (wa[take] & ~wb[take]).sum(0).tolist(),
    }


def pass_guards(m, threshold):
    c, e, h, neg, o = (m[z] for z in ("C+", "E", "H+", "C-", "O"))
    return {
        "residual_half": c["exact"] - e["exact"] >= threshold,
        "lower_ber_e": c["errors"] <= e["errors"],
        "lower_ber_h": c["errors"] <= h["errors"],
        "advantage_content": c["exact"] - h["exact"] >= 21,
        "advantage_antithetic": c["exact"] - neg["exact"] >= 21,
        "worst": c["worst"] >= e["worst"],
        "key_e": all(v >= w - 2 for v, w in zip(c["per_key"], e["per_key"], strict=True)),
        "key_ordinary": all(v >= w - 2 for v, w in zip(c["per_key"], o["per_key"], strict=True)),
    }


def assess(bank, root, dest):
    pred = dict(bank["predictions"])
    truth = bank["ds"]["screen"]["y"]
    ids = bank["ds"]["screen"]["identity"]
    pred["G"] = pred["G"][ids]
    pred["O"] = bank["anchors"]["O"]["logits"]
    scores = {m: score(v, truth, ids) for m, v in pred.items()}
    metrics = {m: s[2] for m, s in scores.items()}
    require(metrics["G"]["exact"] == 1024, "lost clean anchor")
    ix = ROOTS.index(root)
    require(
        metrics["E"]["exact"] == (943, 951, 923, 968)[ix]
        and metrics["O"]["exact"] == (874, 820, 846, 867)[ix],
        "exposed anchor metrics",
    )
    order = np.lexsort((np.arange(16), metrics["E"]["per_key"]))
    harmed = np.flatnonzero(
        np.array(metrics["E"]["per_key"]) < np.array(metrics["O"]["per_key"]) - 2
    )
    groups = {
        "hard": order[:4],
        "hard_complement": order[4:],
        "harmed": harmed,
        "harmed_complement": np.setdiff1d(np.arange(16), harmed),
    }
    guard = pass_guards(metrics, (41, 37, 51, 28)[ix])
    clean = metrics["G"]["exact"] == 1024
    qualified = {
        m: {
            "clean": clean,
            "exact": v["exact"] >= 973,
            "bits": v["errors"] <= 163,
            "worst": v["worst"] >= 58,
        }
        for m, v in metrics.items()
    }
    contrasts = [
        (m, ref)
        for m in ("C+", "H+")
        for ref in (("E", "H+", "C-", "O") if m == "C+" else ("E", "C+", "H-", "O"))
    ]
    contrasts.extend((m, "E") for m in ("C-", "H-", "G", "O"))
    paired_results = {f"{m}_vs_{ref}": paired(scores[m], scores[ref], ids) for m, ref in contrasts}
    group_scores = {
        name: {
            "keys": keys.tolist(),
            "conditions": {
                m: paired(sc, scores["E"], ids, np.isin(ids, keys)) for m, sc in scores.items()
            },
        }
        for name, keys in groups.items()
    }
    bits = {m: logits * truth for m, logits in pred.items()}
    margin = bits["G"] - bits["C+"] - bits["H+"] + bits["E"]
    hits = {m: s[1].astype(np.int16) for m, s in scores.items()}
    effect = hits["G"] - hits["C+"] - hits["H+"] + hits["E"]
    contingency = {
        f"E{e}_C{c}_H{h}": int(((hits["E"] == e) & (hits["C+"] == c) & (hits["H+"] == h)).sum())
        for e in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    }
    projection = bank["projections"]
    projstats = {
        p: projection_stats(*(projection[f"{p}_{src}"] for src in ("x", "k", "a")))
        for p in ("mu", "drive")
    }
    fields = (
        list(bank["predictions"].values())
        + [ids, bank["ds"]["screen"]["mask_ids"]]
        + list(projection.values())
    )
    check_artifacts(*ARTIFACT_SCOPE, reserve=sum(v.nbytes for v in fields) + 65536)
    np.savez_compressed(
        dest / f"{root}.npz",
        **bank["predictions"],
        identity=ids,
        mask_ids=bank["ds"]["screen"]["mask_ids"],
        **projection,
    )
    return {
        "metrics": metrics,
        "guards": guard,
        "mechanism_pass": all(guard.values()),
        "qualification": qualified,
        "paired": paired_results,
        "subgroups": group_scores,
        "contingency": contingency,
        "exact_interaction_sum": int(effect.sum()),
        "per_key_exact_interaction": [int(effect[ids == t].sum()) for t in range(16)],
        "mean_margin_interaction": float(margin.mean()),
        "per_bit_mean_margin_interaction": margin.mean(0).tolist(),
        "projection": projstats,
        "state_sha256": bank["selected"],
        "readout_and_core": bank["resources"],
        "condition_receipts": bank["condition_receipts"],
        "array_digest": {m: array_digest(v) for m, v in bank["predictions"].items()},
    }


def check_artifacts(dest, cap, reserve=0):
    size = sum(p.stat().st_size for p in dest.rglob("*") if p.is_file())
    require(size + reserve <= cap, "output artifact limit")
    return size


def metadata(r, release):
    return {
        "argv": sys.argv,
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "intra_interop": [torch.get_num_threads(), torch.get_num_interop_threads()],
        "module_paths": {
            k: str(Path(v.__file__).resolve())
            for k, v in sys.modules.items()
            if k == "soam" or k.startswith("soam.")
        },
        "entry_file": str(Path(__file__).resolve()),
        "release_sha256": sha(release),
        "source_fingerprint": r["source_fingerprint"],
        "generating_commit": r["generating_commit"],
        "python": sys.executable,
        "python_version": platform.python_version(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "threads": {k: os.environ[k] for k in THREAD_ENV},
        "job_id": r["job_id"],
        "old_source": R1,
        "fits": 0,
        "caps": r["caps"],
        "worktree": r["expected_worktree"],
    }


def science(release, output):
    root = Path.cwd().resolve()
    r, dest = gate(root, release, "AI2-B-CROSSOVER", output)
    plan = {
        f"{rt}/{m}": 16 if m == "G" else 1024
        for modes in (("E", "G"), MODES[2:])
        for rt in ROOTS
        for m in modes
    }
    counter = Counter(plan, 4, dest, r["caps"])
    try:
        main = Path(r["canonical_main"]).resolve(strict=True)
        check = main / "runs/associative-information/R2-B/AI2-B-CHECK"
        detail = obj(check / "job.json")
        attempt = obj(check / "attempt.json")
        require(
            attempt["counts"] == {"diagonal": 4, "branch": 4}
            and attempt["fits"] == 0
            and attempt["status"] == "complete"
            and attempt["forwards"] == 8
            and attempt["constructors"] == 2
            and detail["source_fingerprint"] == r["source_fingerprint"]
            and detail["job_id"] == "AI2-B-CHECK"
            and sha(check / "attempt.json") == r["check_attempt_sha256"]
            and sha(check / "job.json") == r["check_job_sha256"],
            "no matched successful prior check",
        )
        write(dest / "job.json", metadata(r, release))
        raw = main / "runs/associative-information"
        custody = obj(root / BASE / "archive-custody.json")["tracks"]
        for track, path in LOCKS.items():
            require(
                str(raw / track) == custody[track]["canonical_path"]
                and sha(root / path) == custody[track]["manifest_sha256"],
                "canonical archive identity",
            )
        manifests = {track: obj(root / path)["files"] for track, path in LOCKS.items()}
        receipt = {}
        banks = {rt: load_bank(rt, raw, manifests, counter, receipt) for rt in ROOTS}
        write(dest / "inputs.json", receipt)
        for rt in ROOTS:
            for m in ("E", "G"):
                run_condition(banks[rt], rt, m, counter)
        write(
            dest / "diagonals.json",
            {"calls": counter.total, "all_four_banks_exact_before_mixed": True},
        )
        result = {}
        for rt in ROOTS:
            for m in MODES[2:]:
                run_condition(banks[rt], rt, m, counter)
            result[str(rt)] = assess(banks[rt], rt, dest)
            check_artifacts(dest, r["caps"]["artifact_bytes"])
        write(
            dest / "summary.json",
            {"banks": result, "joint": all(v["mechanism_pass"] for v in result.values())},
        )
        for rel, info in receipt.items():
            require(sha(raw / rel) == info["sha256"], "raw input changed during study")
        write(
            dest / "evidence-manifest.json",
            {
                p.name: {"bytes": p.stat().st_size, "sha256": sha(p)}
                for p in dest.iterdir()
                if p.is_file() and p.name != "attempt.json"
            },
        )
        check_artifacts(dest, r["caps"]["artifact_bytes"], reserve=4096)
        counter.finish()
    except BaseException as exc:
        counter.status = "stopped"
        counter.persist(repr(exc))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    science(args.release, args.output)


if __name__ == "__main__":
    main()
