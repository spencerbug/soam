"""Finite sparse-capacity training and physically single-query recall; CPU only."""

import copy
import hashlib
import json
import os
import platform
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from soam.capacity.data import corpus, patterns
from soam.capacity.data import seed as corpus_seed
from soam.capacity.engine import plateau, qualifies, score, tensor_hash
from soam.capacity.models import bank_recall, fingerprint
from soam.capacity.runner import MANIFEST, digest, dump, now, rss_bytes, save_tensor

ROOT = Path(__file__).resolve().parents[2]
THREAD_ENV = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
MODEL_LIMITS = (3240.0, 6480.0, 1024**3, 200 * 1024**2)
B_CAND = "B-competitive"
B_LOCAL = "B-local"
B_PERM = "B-permuted"
B_FF = "B-route-ff"


def seed(*parts):
    key = "/".join(map(str, ("sm-cap-v1", *parts))).encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % (2**63)


def fixed_map(name, config):
    rows = {"Q16": 16, "P64": 64, "R20": 20, "B-F16": 16}[name]
    gen = np.random.default_rng(seed(config["projection_seed"], name, "projection"))
    q, r = np.linalg.qr(gen.normal(size=(rows, 16)))
    signs = np.sign(np.diag(r)).copy()
    signs[signs == 0] = 1
    return torch.tensor(q * signs, dtype=torch.float64)


def inventory(track, manifest):
    rows = []

    def append(method, phase, root, load, kind="neural", cache=None):
        label = method if kind != "compiler" else "compile-" + method
        qualifier = "" if phase == "screen" else phase + "-"
        ident = f"SM1-{track}-{qualifier}{label}-{root}-M{load}"
        rows.append(
            {
                "id": ident,
                "track": track,
                "method": method,
                "phase": phase,
                "root": root,
                "load": load,
                "kind": kind,
                "allocation_id": cache,
            }
        )
        return ident

    def phase_rows(phase, root, m):
        if track == "A":
            arms = ["modulated"]
            if phase == "screen":
                arms.extend(["ordinary_sparse", "frozen_address"])
                if m == 24:
                    arms.append("controller_only")
                arms.extend(["RNN20", "FF20", "BANK"])
            for method in arms:
                append(method, phase, root, m, "bank" if method == "BANK" else "neural")
        elif track == "B":
            competitive = append("competitive", phase, root, m, "compiler")
            if phase == "screen":
                local = append("local", phase, root, m, "compiler")
            append(B_CAND, phase, root, m, cache=competitive)
            if phase == "screen":
                append(B_LOCAL, phase, root, m, cache=local)
                append(B_PERM, phase, root, m, cache=competitive)
                if m == 24:
                    append(B_FF, phase, root, m, cache=competitive)
        else:
            raise ValueError(track)

    phase_rows("fixture", manifest["fixture_root"], 24)
    for root in manifest["roots"]:
        for m in (8, 24):
            phase_rows("screen", root, m)
    phase_rows("repeat", manifest["repeat_root"], 24)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate inventory ID")
    return rows


def source_identity():
    sourcefiles = [
        "uv.lock",
        "pyproject.toml",
        "docs/SPARSE_MODULATION_CAMPAIGN.md",
        "docs/protocols/gated_capacity_dev_v1.json",
        "soam/__init__.py",
        "soam/capacity/__init__.py",
        "soam/capacity/data.py",
        "soam/capacity/models.py",
        "soam/capacity/engine.py",
        "soam/capacity/runner.py",
        "reports/sparse-modulation-a/reviewed-protocol-v1.md",
        "reports/sparse-modulation-a/preimplementation-contract.md",
        "reports/sparse-modulation-a/scoring-and-implementation.md",
        "reports/sparse-modulation-a/trial-inventory.json",
        "reports/sparse-modulation-b/reviewed-protocol-v1.md",
        "reports/sparse-modulation-b/release-notes-v1.md",
        "reports/sparse-modulation-a/manifest.json",
        "reports/sparse-modulation-b/manifest-v1.json",
        "tests/test_sparse_modulation_common.py",
        "tests/test_sparse_modulation_a.py",
        "tests/test_sparse_modulation_b.py",
    ]
    sourcefiles += [
        f"soam/sparse_modulation/{k}.py"
        for k in ("__init__", "common", "track_a", "track_b", "compiler_b")
    ]
    for args in (["ls-files", "--error-unmatch", "--"], ["diff", "--exit-code", "HEAD", "--"]):
        subprocess.run(
            ["git", *args, *sourcefiles], cwd=ROOT, check=True, stdout=subprocess.DEVNULL
        )
    hashes = {f: digest(ROOT / f) for f in sourcefiles}
    return {
        "hashes": hashes,
        "fingerprint": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "torch": str(torch.__version__),
        "platform": platform.platform(),
        "dtype": "float64",
        "device": "cpu",
        "threads": torch.get_num_threads(),
        "interop_threads": torch.get_num_interop_threads(),
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "thread_env": {k: os.environ.get(k) for k in THREAD_ENV},
    }


@torch.no_grad()
def validate(model, data, check):
    losses = []
    correct = 0
    unions = []
    for start in range(0, len(data["x"]), 128):
        check()
        x, y = data["x"][start : start + 128], data["y"][start : start + 128]
        logits, extra = model(x)
        if not torch.isfinite(logits).all():
            raise FloatingPointError("Nonfinite validation logits")
        losses.append(
            float(F.binary_cross_entropy_with_logits(logits, (y + 1) / 2, reduction="sum"))
        )
        correct += int(((logits >= 0) == (y > 0)).all(-1).sum())
        if extra["routes"] is not None:
            unions.append(int(extra["routes"].unique().numel()))
    return {
        "loss": sum(losses) / data["y"].numel(),
        "exact_recall": correct / len(data["y"]),
        "validation_batch_content_union": unions,
    }


def policy_objective(per_query, extra):
    if "policy_logp" not in extra:
        return per_query.mean()
    detached = per_query.detach()
    baseline = (detached.sum() - detached) / (len(detached) - 1)
    advantage = detached - baseline
    return per_query.mean() + (advantage * extra["policy_logp"]).mean()


@torch.no_grad()
def observe_writes(before, model, active, count):
    for name, p in model.named_parameters():
        delta = before[name] != p
        stats = count.setdefault(name, {"changed": 0, "outside_content_union": 0})
        stats["changed"] += int(delta.sum())
        axes = [j for j, n in enumerate(p.shape) if n == 64]
        if axes and active is not None:
            on = torch.ones_like(delta)
            for axis in axes:
                shape = [1] * p.ndim
                shape[axis] = 64
                on &= active.reshape(shape)
            stats["outside_content_union"] += int((delta & ~on).sum())


def train(model, bank, row, cfg, dest, check):
    root, load = row["root"], row["load"]
    records = corpus(bank, root, "train", cfg)
    dev = corpus(bank, root, "validation", cfg)
    horizon = cfg["fixture_updates"] if row["phase"] == "fixture" else 1200
    presentation_seed = seed(root, load, "presentations")
    exploration_seed = seed(root, load, "address-exploration")
    rng = np.random.default_rng(presentation_seed)
    erng = np.random.default_rng(exploration_seed)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01, betas=(0.9, 0.999), eps=1e-8)
    params = list(model.parameters())
    numparams = sum(p.numel() for p in params)
    inithash = fingerprint(model)
    init_tensors = {k: tensor_hash(v) for k, v in model.state_dict().items()}
    selected = copy.deepcopy(model.state_dict())
    start = time.process_time()
    history = [{"update": 0, **validate(model, dev, check)}]
    val_cpu = time.process_time() - start
    best_loss = history[0]["loss"]
    best_update = 0
    slots = []
    actual_routes = []
    activity_traces = []
    union_counts = []
    training_route_counts = np.zeros(64, dtype=np.int64)
    writes = {}
    sample_dig = hashlib.sha256()
    draws_dig = hashlib.sha256()
    training_cpu = 0.0
    exploration_counts = {
        "flags": 0,
        "support_changed": 0,
        "mean_intersection_total": 0,
        "rank_comparisons": 0,
        "mean_route_comparisons": 0,
    }
    for update in range(1, horizon + 1):
        check()
        idx = rng.integers(0, len(records["x"]), size=32)
        slots.append(idx)
        x, y = records["x"][idx], records["y"][idx]
        start = time.process_time()
        sample_dig.update(idx.astype("<i8").tobytes())
        training_draws = None
        if row["method"] in ("modulated", "ordinary_sparse", "frozen_address"):
            flag = torch.from_numpy(erng.random(32) < 0.25)
            selected_slot = torch.from_numpy(erng.integers(10, size=32))
            noise = torch.from_numpy(erng.normal(size=32))
            training_draws = (flag, selected_slot, noise)
            for value in training_draws:
                draws_dig.update(value.numpy().tobytes())
        optimizer.zero_grad(set_to_none=True)
        logits, extra = model(x, diagnostics=True, training_draws=training_draws)
        counts = torch.stack(
            [
                extra[k]
                for k in (
                    "content_active",
                    "controller_active",
                    "content_nonzero",
                    "controller_nonzero",
                )
            ],
            dim=-1,
        )
        expected = 10 if row["method"] == "controller_only" else 20
        if not torch.all(counts[:, :, :2].sum(-1) == expected):
            raise RuntimeError("Per-example training activity mismatch")
        activity_traces.append(
            torch.stack([counts.amin(0), counts.amax(0), counts.sum(0)], -1)
            .numpy()
            .astype(np.uint16)
        )
        per = F.binary_cross_entropy_with_logits(logits, (y + 1) / 2, reduction="none").mean(-1)
        loss = (
            policy_objective(per, extra) + 1e-4 * sum(p.square().sum() for p in params) / numparams
        )
        if not torch.isfinite(loss):
            raise FloatingPointError("Nonfinite training objective")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1, error_if_nonfinite=True)
        before = {n: p.detach().clone() for n, p in model.named_parameters()}
        routes = extra["routes"]
        active = None
        if routes is not None:
            actual_routes.append(routes.numpy().astype(np.uint8))
            active = torch.zeros(64, dtype=torch.bool)
            active[routes] = True
            union_counts.append(int(active.sum()))
            training_route_counts += np.bincount(routes.numpy().ravel(), minlength=64)
        if "mean_routes" in extra:
            mean = extra["mean_routes"]
            intersection = (routes[:, :, None] == mean[:, None, :]).any(2).sum(1)
            exploration_counts["flags"] += int(flag.sum())
            exploration_counts["support_changed"] += int((intersection < routes.shape[1]).sum())
            exploration_counts["mean_intersection_total"] += int(intersection.sum())
            exploration_counts["rank_comparisons"] += int(extra["rank_comparisons"].sum())
            exploration_counts["mean_route_comparisons"] += int(
                extra["diagnostic_rank_comparisons"].sum()
            )
        optimizer.step()
        observe_writes(before, model, active, writes)
        training_cpu += time.process_time() - start
        if update % 50 == 0:
            start = time.process_time()
            current = {"update": update, **validate(model, dev, check)}
            history.append(current)
            val_cpu += time.process_time() - start
            if current["loss"] < best_loss:
                best_loss = current["loss"]
                selected = copy.deepcopy(model.state_dict())
                best_update = update
            save_tensor(
                dest / "checkpoint.pt",
                {
                    "current": model.state_dict(),
                    "selected": selected,
                    "optimizer": optimizer.state_dict(),
                    "history": history,
                },
            )
    model.load_state_dict(selected)
    save_tensor(dest / "selected.pt", model.state_dict())
    used = np.stack(slots)
    np.savez_compressed(
        dest / "training.npz",
        rows=used,
        content_union=np.array(union_counts),
        route_counts=training_route_counts,
        logical_routes=np.array(actual_routes, dtype=np.uint8),
        activity_min_max_sum=np.stack(activity_traces),
    )
    stops = [h["update"] for j, h in enumerate(history[1:]) if plateau(history[1 : j + 2], cfg)]
    return {
        "initial_hash": inithash,
        "initial_tensor_hashes": init_tensors,
        "selected_hash": fingerprint(model),
        "updates": horizon,
        "presentations": horizon * 32,
        "distinct_records": len(np.unique(used)),
        "distinct_targets": len(bank),
        "record_corpus_size": len(records["x"]),
        "presentations_seed": presentation_seed,
        "exploration_seed": exploration_seed,
        "presentations_hash": sample_dig.hexdigest(),
        "exploration_draws_hash": draws_dig.hexdigest() if training_draws is not None else None,
        "train_cues_hash": tensor_hash(records["x"]),
        "validation_cues_hash": tensor_hash(dev["x"]),
        "train_corpus_bytes": sum(t.numel() * t.element_size() for t in records.values()),
        "validation_corpus_bytes": sum(t.numel() * t.element_size() for t in dev.values()),
        "max_simultaneous_batch_content": max(union_counts) if union_counts else None,
        "mean_simultaneous_batch_content": sum(union_counts) / len(union_counts)
        if union_counts
        else None,
        "changed_parameter_elements": writes,
        "address_exploration": exploration_counts,
        "selected_update": best_update,
        "selected_validation_loss": best_loss,
        "history": history,
        "historical_first_plateau": next(iter(stops), None),
        "historical_terminal_plateau": plateau(history[1:], cfg),
        "training_cpu_seconds": training_cpu,
        "validation_cpu_seconds": val_cpu,
    }


def route_jaccard(routes, ids):
    sets = np.zeros((len(routes), 64), dtype=np.int16)
    sets[np.arange(len(routes))[:, None], routes] = 1
    within, between = [], []
    groups = [sets[ids == i] for i in np.unique(ids)]
    width = routes.shape[1]
    for i, left in enumerate(groups):
        overlap = left @ left.T
        values = overlap / (2 * width - overlap)
        within.append(float(values[np.triu_indices(len(left), 1)].mean()))
        for right in groups[i + 1 :]:
            overlap = left @ right.T
            between.append(float((overlap / (2 * width - overlap)).mean()))
    return {
        "same": float(np.mean(within)),
        "different": float(np.mean(between)),
        "excess": float(np.mean(within) - np.mean(between)),
    }


def score_arrays(pred, screen, bank, cfg):
    value = torch.from_numpy(pred)
    m = score(value, screen["y"], bank, screen["identity"])
    m["qualifies"] = qualifies(m, cfg)
    wrong = (value >= 0) != (screen["y"] > 0)
    omitted = screen["x"] == 0
    m["erased_errors"] = int((wrong & omitted).sum())
    m["visible_errors"] = int((wrong & ~omitted).sum())
    m["exact_hits"] = int((~wrong.any(1)).sum())
    m["identity_hits"] = round(m["identity_accuracy"] * len(value))
    m["exact_hits_per_target"] = [round(v * 64) for v in m["per_association_recall"]]
    return m


@torch.no_grad()
def evaluate(dest, model, bank, row, cfg, check, mode="ordinary", override=None):
    screen = corpus(bank, row["root"], "screen", cfg)
    predictions, logit_rows = [], []
    extras = {}
    before = fingerprint(model) if model is not None else tensor_hash(bank)
    for i, xrow in enumerate(screen["x"]):
        if i % 32 == 0:
            check()
        x = xrow[None, :]
        if model is None:
            pred = bank_recall(x, bank)
        else:
            logits, extra = model(
                x,
                diagnostics=True,
                intervention=mode if mode != "ordinary" else None,
                route_override=None if override is None else override[i : i + 1],
            )
            if not torch.isfinite(logits).all():
                raise FloatingPointError("Nonfinite recall")
            logit_rows.append(logits[0].numpy())
            pred = 2 * torch.sigmoid(logits) - 1
            for k in (
                "routes",
                "codes",
                "content_active",
                "controller_active",
                "content_nonzero",
                "controller_nonzero",
                "rank_comparisons",
            ):
                if extra.get(k) is not None:
                    extras.setdefault(k, []).append(extra[k][0].numpy())
        predictions.append(pred[0].numpy())
    after = fingerprint(model) if model is not None else tensor_hash(bank)
    if after != before:
        raise RuntimeError("Recall modified persistent tensors")
    arr = {k: np.stack(v) for k, v in extras.items()}
    if model is not None:
        if not all(
            k in arr
            for k in (
                "content_active",
                "controller_active",
                "content_nonzero",
                "controller_nonzero",
            )
        ):
            raise ValueError("Missing neural participation receipts")
        exp = 10 if row["method"] == "controller_only" else 20
        if not np.all(arr["content_active"] + arr["controller_active"] == exp):
            raise ValueError("Participation budget mismatch")
        if "routes" in arr and (
            np.any(np.diff(np.sort(arr["routes"], axis=1), axis=1) == 0)
            or np.any(arr["routes"] < 0)
            or np.any(arr["routes"] >= 64)
        ):
            raise ValueError("Invalid recruited indices")
        arr["logits"] = np.stack(logit_rows)
    arr.update(
        prediction=np.stack(predictions),
        target_id=screen["identity"].numpy(),
        mask_id=screen["mask_ids"].numpy(),
    )
    bits = (arr["prediction"] >= 0) != (screen["y"].numpy() > 0)
    erased = screen["x"].numpy() == 0
    arr.update(erased_wrong=(bits & erased).sum(1), visible_wrong=(bits & ~erased).sum(1))
    np.savez_compressed(dest / f"{mode}.npz", **arr)
    metrics = score_arrays(arr["prediction"], screen, bank, cfg)
    result = {
        "scores": metrics,
        "queries": len(bits),
        "batch_size": 1,
        "parameter_hash": after,
        "no_write": True,
        "bank_hash": tensor_hash(bank),
        "screen_cues_hash": tensor_hash(screen["x"]),
    }
    if model is not None:
        result["activity"] = {
            k: {"min": int(arr[k].min()), "max": int(arr[k].max()), "mean": float(arr[k].mean())}
            for k in (
                "content_active",
                "controller_active",
                "content_nonzero",
                "controller_nonzero",
            )
        }
        result["steps_per_query"] = int(arr["content_active"].shape[1])
        if "routes" in arr:
            result["content_population_union_over_screen"] = len(np.unique(arr["routes"]))
            result["content_indices_per_query"] = arr["routes"].shape[1]
            result["addresses_sha256"] = hashlib.sha256(arr["routes"].tobytes()).hexdigest()
        if "rank_comparisons" in arr:
            result["integer_rank_comparisons"] = int(arr["rank_comparisons"].sum())
    return result, arr


def artifact_hashes(folder):
    return {str(p.relative_to(folder)): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def exact_repeat(original, repeated, compiler=False):
    names = lambda d: {p.name for p in d.iterdir() if p.suffix in (".pt", ".npz", ".npy")}
    if not names(original) or names(original) != names(repeated):
        raise RuntimeError("Repeat tensor/array inventory mismatch")

    def equal(a, b):
        if isinstance(a, dict):
            return isinstance(b, dict) and set(a) == set(b) and all(equal(a[k], b[k]) for k in a)
        if isinstance(a, (tuple, list)):
            return (
                type(a) == type(b)
                and len(a) == len(b)
                and all(equal(x, y) for x, y in zip(a, b, strict=True))
            )
        if torch.is_tensor(a):
            return a.dtype == b.dtype and torch.equal(a, b)
        return a == b

    for name in names(original):
        if name.endswith(".pt"):
            ok = equal(
                torch.load(original / name, weights_only=True),
                torch.load(repeated / name, weights_only=True),
            )
        elif name.endswith(".npy"):
            ok = np.array_equal(np.load(original / name), np.load(repeated / name))
        else:
            with np.load(original / name) as a, np.load(repeated / name) as b:
                ok = set(a.files) == set(b.files) and all(
                    np.array_equal(a[k], b[k]) for k in a.files
                )
        if not ok:
            raise RuntimeError(f"Exact repeat mismatch in {name}")
    if not compiler:
        a, b = [json.loads((p / "result.json").read_text()) for p in (original, repeated)]
        for k in ("evaluations", "resources", "jaccard"):
            if a.get(k) != b.get(k):
                raise RuntimeError(f"Repeat metric mismatch in {k}")
        if (
            a["fit"]["history"] != b["fit"]["history"]
            or a["fit"]["selected_hash"] != b["fit"]["selected_hash"]
        ):
            raise RuntimeError("Repeat selected checkpoint differs")


def model_trial(row, cfg, dest, output, ledger, build_model, check, prepare_allocation):
    start, wall = time.process_time(), time.monotonic()
    bank = patterns(row["root"], cfg)[: row["load"]]
    if row["kind"] == "compiler":
        if prepare_allocation is None:
            raise ValueError("Registered compiler required")
        train_data = corpus(bank, row["root"], "train", cfg)
        result = prepare_allocation(row, bank, train_data, cfg, dest, check)
        return {
            "compiler": result,
            "cell": row,
            "bank_hash": tensor_hash(bank),
            "train_hash": tensor_hash(train_data["x"]),
            "target_hash": tensor_hash(train_data["y"]),
            "mask_hash": tensor_hash(train_data["mask_ids"]),
            "cpu_seconds": time.process_time() - start,
            "wall_seconds": time.monotonic() - wall,
            "peak_rss_bytes": rss_bytes(),
        }
    model = None
    alloc = None
    cache_receipt = None
    if row["allocation_id"]:
        from .compiler_b import verify_allocation_scope

        ref = ledger["trials"].get(row["allocation_id"])
        required = "local" if row["method"] == B_LOCAL else "competitive"
        if (
            not ref
            or ref["status"] != "complete"
            or ref["kind"] != "compiler"
            or (ref["root"], ref["load"], ref["method"], ref["phase"], ref["source_fingerprint"])
            != (row["root"], row["load"], required, row["phase"], ledger["source"]["fingerprint"])
        ):
            raise RuntimeError("Missing or wrong cached allocation job")
        alloc = output / row["allocation_id"]
        if artifact_hashes(alloc) != ref["artifacts"]:
            raise RuntimeError("Compiler cache contents changed")
        verify_allocation_scope(alloc, bank, corpus(bank, row["root"], "train", cfg))
        cache_receipt = {"id": row["allocation_id"], "artifacts": ref["artifacts"]}
    if row["kind"] == "neural":
        model = build_model(row["method"], row["root"], row["load"], cfg, alloc)
        resources = model.resources()
        fit = train(model, bank, row, cfg, dest, check)
    else:
        n, d = bank.shape
        fit = None
        resources = {
            "trainable_parameters": 0,
            "persistent_bytes": 8 * n * d,
            "state_bytes": 0,
            "deployment_bytes": 8 * (3 * n * d + 3 * n + 4 * d),
            "retained_state_scalars": 0,
            "packed_bank_lower_bound_bytes": (n * d + 7) // 8,
            "output_coordinates": 16,
            "base_forward_macs_per_query": None,
            "visible_coordinate_comparisons_per_query": n * 12,
        }
    before_eval, ewall = time.process_time(), time.monotonic()
    ordinary, arr = evaluate(dest, model, bank, row, cfg, check)
    mode_cost = {"ordinary": time.process_time() - before_eval}
    result = {
        "cell": row,
        "fit": fit,
        "resources": resources,
        "allocation": cache_receipt,
        "evaluations": {"ordinary": ordinary},
    }
    if row["method"] == "modulated":
        result["jaccard"] = route_jaccard(arr["routes"], arr["target_id"])
        modes = ("content_clamp", "readout_suppression", "route_derangement")
    elif row["method"] == B_CAND:
        modes = ("code_only", "controller_input_only", "code_shift")
    else:
        modes = ()
    for mode in modes:
        c = time.process_time()
        override = None
        if mode == "route_derangement":
            ids = arr["target_id"]
            if not np.array_equal(ids, np.repeat(np.arange(len(bank)), 64)):
                raise ValueError("Cannot align target/mask ordinal")
            override = torch.from_numpy(
                np.roll(arr["routes"].reshape(len(bank), 64, -1), -1, axis=0).reshape(len(ids), -1)
            )
        evidence, probed = evaluate(dest, model, bank, row, cfg, check, mode, override)
        if "routes" in arr and "routes" in probed:
            a, b = np.sort(arr["routes"], axis=1), np.sort(probed["routes"], axis=1)
            evidence["fraction_changed_content_sets"] = float(np.any(a != b, axis=1).mean())
        result["evaluations"][mode] = evidence
        mode_cost[mode] = time.process_time() - c
    result.update(
        evaluation_cpu_seconds=time.process_time() - before_eval,
        evaluation_wall_seconds=time.monotonic() - ewall,
        evaluation_mode_cpu=mode_cost,
        cpu_seconds=time.process_time() - start,
        wall_seconds=time.monotonic() - wall,
        peak_rss_bytes=rss_bytes(),
        streams={
            "bank": corpus_seed(row["root"], "patterns"),
            "projector": cfg["projection_seed"],
            "mask_partitions": [
                corpus_seed(row["root"], j, "mask_partition") for j in range(len(bank))
            ],
            "masks": {
                s: [corpus_seed(row["root"], j, s, "masks") for j in range(len(bank))]
                for s in ("train", "validation", "screen")
            },
        },
    )
    return result


def project(ledger, output, cfg):
    items = ledger["inventory"]
    fixtures = [r for r in items if r["phase"] == "fixture"]
    neural = next(r for r in fixtures if r["kind"] == "neural")

    def read(row):
        return json.loads((output / row["id"] / "result.json").read_text())

    exemplar = read(neural)
    compiler = next((read(r) for r in fixtures if r["kind"] == "compiler"), None)
    f = exemplar["fit"]
    scale = 1200 / f["updates"]
    cpu, wall, bytes_ = 0.0, 0.0, 0
    files = {p.name: p.stat().st_size for p in (output / neural["id"]).iterdir() if p.is_file()}
    for r in items:
        if r["phase"] == "fixture":
            continue
        if r["kind"] == "compiler":
            step = compiler["cpu_seconds"]
            factor = max(1, compiler["wall_seconds"] / max(step, 1e-6))
            field = next(x for x in fixtures if x["kind"] == "compiler")
            size = sum(p.stat().st_size for p in (output / field["id"]).rglob("*") if p.is_file())
        elif r["kind"] == "bank":
            step = exemplar["evaluation_mode_cpu"]["ordinary"]
            factor = max(1, exemplar["wall_seconds"] / max(exemplar["cpu_seconds"], 1e-6))
            size = files["ordinary.npz"] + files["result.json"]
        else:
            diagnostic = r["method"] in ("modulated", B_CAND)
            eval_time = (
                exemplar["evaluation_cpu_seconds"]
                if diagnostic
                else exemplar["evaluation_mode_cpu"]["ordinary"]
            )
            other = max(
                0,
                exemplar["cpu_seconds"]
                - f["training_cpu_seconds"]
                - f["validation_cpu_seconds"]
                - exemplar["evaluation_cpu_seconds"],
            )
            step = (
                f["training_cpu_seconds"] * scale
                + f["validation_cpu_seconds"] / len(f["history"]) * 25
                + eval_time
                + other * scale
            )
            factor = max(1, exemplar["wall_seconds"] / max(exemplar["cpu_seconds"], 1e-6))
            size = files["selected.pt"] + files["checkpoint.pt"] + files["ordinary.npz"]
            size += files["training.npz"] * scale + files["result.json"] * 6
            if diagnostic:
                size += sum(
                    n
                    for k, n in files.items()
                    if k.endswith(".npz") and k not in ("training.npz", "ordinary.npz")
                )
        cpu += 2 * step
        wall += 2 * step * factor
        bytes_ += 2 * size
    used_cpu = sum(s["cpu_seconds"] for s in ledger["sessions"])
    used_wall = sum(s["wall_seconds"] for s in ledger["sessions"])
    used_bytes = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
    limits = {
        "cpu": 0.75 * (MODEL_LIMITS[0] - used_cpu),
        "wall": 0.75 * (MODEL_LIMITS[1] - used_wall),
        "bytes": 0.75 * (MODEL_LIMITS[3] - used_bytes),
    }
    return {
        "projected_cpu": cpu,
        "projected_wall": wall,
        "projected_bytes": int(bytes_),
        "limits": limits,
        "time_safety_factor": 2,
        "byte_safety_factor": 2,
        "used_archive_bytes": used_bytes,
        "passed": cpu <= limits["cpu"]
        and wall <= limits["wall"]
        and bytes_ <= limits["bytes"]
        and exemplar["peak_rss_bytes"] < MODEL_LIMITS[2],
    }


def run(track, phase, output, manifest_path, build_model, prepare_allocation=None):
    if phase not in ("fixture", "screen") or track not in ("A", "B"):
        raise ValueError("Unknown phase/track")
    if any(os.environ.get(k) != "1" for k in THREAD_ENV):
        raise RuntimeError("All thread environment variables must be 1 before interpreter start")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    src = source_identity()
    manifest_path = Path(manifest_path).resolve()
    if str(manifest_path.relative_to(ROOT)) not in src["hashes"]:
        raise ValueError("Unfrozen track manifest")
    manifest = json.loads(manifest_path.read_text())
    if manifest["track"] != track or manifest["roots"] != [25112501, 25112502]:
        raise ValueError("Unexpected manifest")
    inherited = json.loads(MANIFEST.read_text())
    fields = (
        "dimension",
        "minimum_hamming",
        "max_pattern_proposals",
        "erased",
        "mask_pool_sizes",
        "cue_counts",
        "minimum_updates",
        "plateau_checkpoints",
        "plateau_relative_loss",
        "plateau_absolute_loss",
        "plateau_accuracy",
        "recall_target",
        "bit_error_ceiling",
        "worst_association_target",
    )
    cfg = {k: inherited[k] for k in fields}
    cfg.update(
        roots=manifest["roots"],
        loads=[8, 24],
        fixture_root=manifest["fixture_root"],
        fixture_updates=50,
        projection_seed=25112599,
    )
    rows = inventory(track, manifest)
    frozen_rows = json.loads(
        (ROOT / "reports/sparse-modulation-a/trial-inventory.json").read_text()
    )[track]
    if rows != frozen_rows:
        raise ValueError("Enumerated jobs differ from frozen trial IDs")
    output = Path(output).resolve()
    ledger_path = output / "ledger.json"
    if phase == "fixture":
        output.mkdir(parents=True, exist_ok=False)
        ledger = {
            "track": track,
            "source": src,
            "manifest": manifest,
            "config": cfg,
            "inventory": rows,
            "sessions": [],
            "trials": {},
        }
        for f in src["hashes"]:
            d = output / "source" / f
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / f, d)
        dump(output / "source.json", src)
    else:
        ledger = json.loads(ledger_path.read_text())
        if (
            ledger["source"]["fingerprint"] != src["fingerprint"]
            or ledger["config"] != cfg
            or ledger["manifest"] != manifest
            or ledger["inventory"] != rows
        ):
            raise RuntimeError("Scientific configuration or source mismatch")
        if not ledger.get("preflight", {}).get("passed"):
            raise RuntimeError("Passing fixture required")
        if len(ledger["sessions"]) != 1 or ledger["sessions"][0]["status"] != "complete":
            raise RuntimeError("No scientific retries or interrupted-session resume")
        for r in rows:
            if (
                r["phase"] == "fixture"
                and artifact_hashes(output / r["id"]) != ledger["trials"][r["id"]]["artifacts"]
            ):
                raise RuntimeError("Fixture changed after preflight")
    prior_cpu = sum(s["cpu_seconds"] for s in ledger["sessions"])
    prior_wall = sum(s["wall_seconds"] for s in ledger["sessions"])
    session = {
        "phase": phase,
        "started_utc": now(),
        "status": "running",
        "source_commit": src["commit"],
    }
    ledger["sessions"].append(session)
    start = time.monotonic()
    last, size = 0.0, 0

    def check(force=False):
        nonlocal last, size
        t = time.monotonic()
        if force or t - last >= 2:
            size = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
            session.update(
                cpu_seconds=time.process_time(),
                wall_seconds=t - start,
                peak_rss_bytes=rss_bytes(),
                archive_bytes=size,
            )
            dump(ledger_path, ledger)
            last = t
        if (
            prior_cpu + time.process_time() >= MODEL_LIMITS[0]
            or prior_wall + t - start >= MODEL_LIMITS[1]
            or rss_bytes() >= MODEL_LIMITS[2]
            or size >= MODEL_LIMITS[3]
        ):
            raise RuntimeError("Sparse study resource ceiling reached")

    active = None
    try:
        for r in rows:
            if (phase == "fixture") != (r["phase"] == "fixture"):
                continue
            check(True)
            if r["id"] in ledger["trials"]:
                raise RuntimeError("No duplicate trial or implicit restart")
            dest = output / r["id"]
            dest.mkdir(exist_ok=False)
            active = ledger["trials"][r["id"]] = {
                **r,
                "source_fingerprint": src["fingerprint"],
                "status": "running",
                "start_utc": now(),
            }
            dump(ledger_path, ledger)
            result = model_trial(
                r, cfg, dest, output, ledger, build_model, check, prepare_allocation
            )
            result.update(source_fingerprint=src["fingerprint"], source_commit=src["commit"])
            dump(dest / "result.json", result)
            if r["phase"] == "repeat":
                orig = next(
                    x
                    for x in rows
                    if x["phase"] == "screen"
                    and x["method"] == r["method"]
                    and x["root"] == r["root"]
                    and x["load"] == r["load"]
                    and x["kind"] == r["kind"]
                )
                exact_repeat(output / orig["id"], dest, r["kind"] == "compiler")
                ledger["repeat_" + r["kind"]] = True
            active.update(status="complete", end_utc=now(), artifacts=artifact_hashes(dest))
            dump(ledger_path, ledger)
            print(r["id"], "complete", flush=True)
            active = None
        check(True)
        if phase == "fixture":
            ledger["preflight"] = project(ledger, output, cfg)
        session["status"] = "complete"
    except BaseException as exc:
        if active is not None:
            active.update(
                status="failed",
                error=repr(exc),
                end_utc=now(),
                partial_artifacts=artifact_hashes(output / active["id"]),
            )
        session.update(status="failed", error=repr(exc))
        raise
    finally:
        session.update(
            end_utc=now(),
            cpu_seconds=time.process_time(),
            wall_seconds=time.monotonic() - start,
            peak_rss_bytes=rss_bytes(),
            archive_bytes=sum(p.stat().st_size for p in output.rglob("*") if p.is_file()),
        )
        dump(ledger_path, ledger)
