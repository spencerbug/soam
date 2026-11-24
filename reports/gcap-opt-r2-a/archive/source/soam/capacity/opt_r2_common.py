"""Round-two fixed inventory and training with the immutable GCAP models and evaluators."""

import copy
import hashlib
import json
import math
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from .data import corpus, patterns, rng, seed
from .engine import evaluate, plateau, tensor_hash, validation
from .models import Memory, fingerprint
from .opt_common import ENV_THREADS, MODELS, Exposure, fixture_projection, selected_diagnostics
from .opt_common import identity as previous_identity
from .opt_r2_evaluation import compare, save_aligned
from .runner import MANIFEST, ROOT, digest, dump, now, rss_bytes, save_tensor

CPU_LIMIT, WALL_LIMIT, RSS_LIMIT, BYTE_LIMIT = 720, 1440, 1024**3, 200 * 1024**2


def identity():
    src = previous_identity()
    files = ["soam/capacity/opt_r2_common.py", "soam/capacity/opt_r2_evaluation.py"]
    for tr in ("a", "b"):
        files.extend(
            [
                f"docs/GCAP_OPT_R2_TRACK_{tr.upper()}.md",
                f"reports/gcap-opt-r2-{tr}/manifest.json",
                f"soam/capacity/opt_r2_{tr}.py",
                f"tests/test_capacity_opt_r2_{tr}.py",
            ]
        )
    for args in (["ls-files", "--error-unmatch", "--"], ["diff", "--exit-code", "HEAD", "--"]):
        subprocess.run(["git", *args, *files], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    src["hashes"].update({k: digest(ROOT / k) for k in files})
    src["fingerprint"] = hashlib.sha256(
        json.dumps(src["hashes"], sort_keys=True).encode()
    ).hexdigest()
    return src


def inventory(track, manifest):
    arm = manifest["intervention"]

    def cell(label, model, policy, root, phase):
        return {
            "id": f"R2-{track}-{label}",
            "phase": phase,
            "model": model,
            "arm": policy,
            "root": root,
        }

    rows = [cell("fixture", "GATE", arm, manifest["fixture_root"], "fixture")]
    for root in manifest["roots"]:
        if track == "A":
            rows.append(cell(f"GATE-anchor-{root}", "GATE", "anchor", root, "screen"))
        rows.extend(cell(f"{m}-{arm}-{root}", m, arm, root, "screen") for m in MODELS)
        if track == "A":
            rows.append(cell(f"BANK-{root}", "BANK", "bank", root, "screen"))
    return [*rows, cell("repeat", "GATE", arm, manifest["repeat_root"], "repeat")]


def stream_plan(root, records, maximum, cfg, order_block):
    stream = rng(root, 32, 32, "presentations")
    original = stream.integers(0, records, size=(maximum, cfg["batch_size"]))
    delivered = original.copy()
    hashes = []
    for j in range(0, maximum, 50):
        src = original[j : j + 50]
        if len(src) != 50:
            raise ValueError("Partial validation block")
        if order_block:
            delivered[j : j + 50] = order_block(src.copy(), cfg["cue_counts"]["train"] + 1)
        dst = delivered[j : j + 50]
        sorted_src = np.sort(src.ravel())
        if not np.array_equal(sorted_src, np.sort(dst.ravel())):
            raise RuntimeError("Changed sampled multiset")
        hashes.append(hashlib.sha256(sorted_src.astype("<i8").tobytes()).hexdigest())
    return original, delivered, hashes


def batch_summary(schedule, slots):
    counts = np.stack([np.bincount(row // slots, minlength=32) for row in schedule])
    distinct = (counts > 0).sum(axis=1)
    max_gaps = []
    for col in counts.T:
        observed = np.r_[-1, np.flatnonzero(col), len(col)]
        max_gaps.append(int((np.diff(observed) - 1).max()))
    return {
        "ordered_sha256": hashlib.sha256(schedule.astype("<i8").tobytes()).hexdigest(),
        "minimum_distinct_per_batch": int(distinct.min()),
        "mean_distinct_per_batch": float(distinct.mean()),
        "distinct_count_histogram": np.bincount(distinct, minlength=33).tolist(),
        "max_consecutive_omitted_updates_per_target": max_gaps,
        "per_target_records": counts.sum(0).tolist(),
        "per_block_target_counts": counts.reshape((-1, 50, 32)).sum(1).tolist(),
    }


def train(dest, row, model, bank, config, check, order_block, gradient_policy):
    root = row["root"]
    train_data = corpus(bank, root, "train", config)
    dev = corpus(bank, root, "validation", config)
    maximum = config["fixture_updates"] if row["phase"] == "fixture" else 1200
    original, delivered, blocks = stream_plan(
        root, len(train_data["x"]), maximum, config, order_block
    )
    params = list(model.parameters())
    optimizer = torch.optim.Adam(params, lr=0.01, betas=(0.9, 0.999), eps=1e-8)
    start = time.process_time()
    history = [{"update": 0, **validation(model, dev, check)}]
    val_cpu = time.process_time() - start
    best_loss = history[0]["loss"]
    best_update = 0
    best = copy.deepcopy(model.state_dict())
    initial = fingerprint(model)
    exposure = Exposure(None, 32, 33)
    train_cpu = 0.0
    energy = 0
    grad_traces = []
    for update, indices in enumerate(delivered, 1):
        check()
        x, y = train_data["x"][indices], train_data["y"][indices]
        exposure(update, indices, x, y, train_data["mask_ids"][indices])
        start = time.process_time()
        optimizer.zero_grad(set_to_none=True)
        logits, _, diagnostic = model(x)
        energy += diagnostic["energy_evaluations"]
        reg = sum((p**2).sum() for p in params) / sum(p.numel() for p in params)
        penalty = config["regularization"]
        loss = F.binary_cross_entropy_with_logits(logits, (y + 1) / 2) + penalty * reg
        if not torch.isfinite(loss):
            raise FloatingPointError("Nonfinite loss")
        if gradient_policy is None:
            loss.backward()
            observe = None
        else:
            elements = F.binary_cross_entropy_with_logits(logits, (y + 1) / 2, reduction="none")
            observe = gradient_policy(elements, x == 0, params, penalty)
        torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
        optimizer.step()
        if observe is not None:
            grad_traces.append(observe())
        train_cpu += time.process_time() - start
        if update % 50 == 0:
            start = time.process_time()
            history.append({"update": update, **validation(model, dev, check)})
            val_cpu += time.process_time() - start
            if history[-1]["loss"] < best_loss:
                best_loss = history[-1]["loss"]
                best_update = update
                best = copy.deepcopy(model.state_dict())
            save_tensor(
                dest / "checkpoint.pt",
                {
                    "update": update,
                    "current": model.state_dict(),
                    "best": best,
                    "optimizer": optimizer.state_dict(),
                    "history": history,
                },
            )
    model.load_state_dict(best)
    save_tensor(dest / "selected.pt", model.state_dict())
    stops = [
        history[i]["update"] for i in range(1, len(history)) if plateau(history[1 : i + 1], config)
    ]
    np.savez_compressed(dest / "presentation-slots.npz", source=original, delivered=delivered)
    grads = {}
    if grad_traces:
        trace = {k: np.array([v[k] for v in grad_traces]) for k in grad_traces[0]}
        if not all(np.isfinite(v).all() for v in trace.values()):
            raise RuntimeError("Nonfinite directional diagnostic")
        np.savez_compressed(dest / "gradient-traces.npz", **trace)
        grads = {k: int(trace[k].sum()) for k in ("conflict", "accepted", "veto", "degenerate")}
        for k in (
            "erased_norm",
            "visible_norm",
            "data_norm",
            "dot",
            "rotation_cosine",
            "actual_step_norm",
        ):
            grads[f"mean_{k}"] = float(trace[k].mean())
        for k in ("erased", "data", "regularized"):
            key = f"actual_{k}_dot"
            grads[f"nonpositive_{key}"] = int((trace[key] <= 0).sum())
    return {
        "updates": maximum,
        "initial_parameter_hash": initial,
        "selected_parameter_hash": fingerprint(model),
        "selected_update": best_update,
        "best_loss": best_loss,
        "validation_history": history,
        "training_presentations": maximum * 32,
        "training_cpu_seconds": train_cpu,
        "validation_cpu_seconds": val_cpu,
        "training_energy_evaluations": energy,
        "historical_first_plateau": next(iter(stops), None),
        "historical_terminal_plateau": plateau(history[1:], config),
        "gradient": grads,
        "training_cue_sha256": tensor_hash(train_data["x"]),
        "validation_cue_sha256": tensor_hash(dev["x"]),
        "exposure": exposure.receipt(),
        "block_multiset_hashes": blocks,
        "source_batches": batch_summary(original, 33),
        "delivered_batches": batch_summary(delivered, 33),
    }


def one_trial(dest, row, config, check, order_block, gradient_policy):
    start_cpu, start_wall = time.process_time(), time.monotonic()
    root, name = row["root"], row["model"]
    bank = patterns(root, config)
    model = None if name == "BANK" else Memory(name, 32, root, config)
    if model is None:
        m, d = bank.shape
        mem = {
            "trainable_parameters": 0,
            "persistent_bytes": m * d * 8,
            "retained_state_scalars": 0,
            "state_bytes": 0,
            "deployment_bytes": 8 * (3 * m * d + 3 * m + 4 * d),
            "packed_bank_lower_bound_bytes": math.ceil(m * d / 8),
        }
        fitted = None
    else:
        mem = model.resources()
        fitted = train(
            dest,
            row,
            model,
            bank,
            config,
            check,
            None if row["arm"] == "anchor" else order_block,
            None if row["arm"] == "anchor" else gradient_policy,
        )
    if mem["deployment_bytes"] > config["deployment_bytes"]["32"]:
        raise RuntimeError("Deployment ceiling breached")
    start = time.process_time()
    result, arrays = evaluate(model, bank, root, config, check)
    if model is not None:
        result["diagnostics"] = selected_diagnostics(model, bank, root, config, arrays, check)
    save_aligned(dest, model, bank, root, config, arrays["prediction"], check)
    np.savez_compressed(dest / "predictions.npz", **{k: v.numpy() for k, v in arrays.items()})
    family = "paired" if name in ("GATE", "MOD", "FLAT") else name
    result.update(
        cell=row,
        fit=fitted,
        resources=mem,
        streams={
            "bank": seed(root, "patterns"),
            "initialization": seed(root, 32, family, "initialization") if model else None,
            "presentations": seed(root, 32, 32, "presentations"),
            "fixed_projection": seed(config["projection_seed"], 32, "projection"),
            "mask_partitions": [seed(root, j, "mask_partition") for j in range(32)],
            "mask_samples": {
                s: [seed(root, j, s, "masks") for j in range(32)]
                for s in ("train", "validation", "screen")
            },
        },
        evaluation_cpu_seconds=time.process_time() - start,
        cpu_seconds=time.process_time() - start_cpu,
        wall_seconds=time.monotonic() - start_wall,
        peak_rss_bytes=rss_bytes(),
    )
    return result


def same_repeat(a, b):
    def read(file):
        return json.loads((file / "result.json").read_text())

    old, new = read(a), read(b)
    for k in (
        "metrics",
        "parameter_hash",
        "screen_cues_sha256",
        "bank_sha256",
        "diagnostics",
        "streams",
        "resources",
    ):
        if old[k] != new[k]:
            raise RuntimeError(f"Repeat divergence in {k}")
    excluded = {"training_cpu_seconds", "validation_cpu_seconds"}
    if {k: v for k, v in old["fit"].items() if k not in excluded} != {
        k: v for k, v in new["fit"].items() if k not in excluded
    }:
        raise RuntimeError("Repeat fit evidence diverged")
    for file in a.glob("*.npz"):
        with np.load(file) as x, np.load(b / file.name) as y:
            if set(x.files) != set(y.files) or any(not np.array_equal(x[k], y[k]) for k in x.files):
                raise RuntimeError(f"Repeat changed {file.name}")


def run_track(track, phase, output, manifest_path, *, order_block=None, gradient_policy=None):
    """Run only pre-enumerated cells after coordinator fixture or scientific release."""
    manifest = json.loads(Path(manifest_path).read_text())
    canonical = ROOT / f"reports/gcap-opt-r2-{track.lower()}/manifest.json"
    if (
        phase not in ("fixture", "screen")
        or track not in ("A", "B")
        or Path(manifest_path).resolve() != canonical.resolve()
        or manifest["track"] != track
    ):
        raise ValueError("Unrecognized track, phase or manifest")
    if any(os.environ.get(name) != "1" for name in ENV_THREADS):
        raise RuntimeError(f"Set all CPU thread controls to 1 before launch: {ENV_THREADS}")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    source = identity()
    output = Path(output).resolve()
    config = json.loads(MANIFEST.read_text())
    config.update(
        sizes=[32],
        loads=[32],
        roots=manifest["roots"],
        fixture_root=manifest["fixture_root"],
        fixture_updates=manifest["fixture_updates"],
    )
    rows = inventory(track, manifest)
    ledger_path = output / "ledger.json"
    if phase == "fixture":
        output.mkdir(parents=True, exist_ok=False)
        ledger = {
            "track": track,
            "inventory": rows,
            "source_fingerprint": source["fingerprint"],
            "sessions": [],
            "trials": {},
            "config": config,
            "track_manifest": manifest,
        }
        for filename in source["hashes"]:
            dst = output / "source" / filename
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / filename, dst)
        dump(output / "source.json", source)
    else:
        ledger = json.loads(ledger_path.read_text())
        if (
            ledger["source_fingerprint"] != source["fingerprint"]
            or ledger["config"] != config
            or ledger["track_manifest"] != manifest
            or ledger["inventory"] != rows
        ):
            raise RuntimeError("Frozen source, configuration or inventory changed")
        if not ledger.get("preflight", {}).get("passes_local_ceilings"):
            raise RuntimeError("A passing fixture is required")
        if len(ledger["sessions"]) != 1 or ledger["sessions"][0]["status"] != "complete":
            raise RuntimeError("No automatic retries or incomplete sessions allowed")
        fixture = ledger["trials"][rows[0]["id"]]
        for filename, expected in fixture["artifacts"].items():
            if digest(output / rows[0]["id"] / filename) != expected:
                raise RuntimeError("Fixture artifacts changed")
    session = {
        "phase": phase,
        "status": "running",
        "started_utc": now(),
        "source_commit": source["commit"],
    }
    prior_cpu = sum(s["cpu_seconds"] for s in ledger["sessions"])
    prior_wall = sum(s["wall_seconds"] for s in ledger["sessions"])
    ledger["sessions"].append(session)
    dump(ledger_path, ledger)
    last_check, current_size = 0.0, 0
    started = time.monotonic()

    def check(force=False):
        nonlocal last_check, current_size
        wall = time.monotonic()
        if force or wall - last_check >= 2:
            current_size = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
            session.update(
                cpu_seconds=time.process_time(),
                wall_seconds=wall - started,
                peak_rss_bytes=rss_bytes(),
                archive_bytes=current_size,
            )
            dump(ledger_path, ledger)
            last_check = wall
        if (
            prior_cpu + time.process_time() >= CPU_LIMIT
            or prior_wall + wall - started >= WALL_LIMIT
            or rss_bytes() >= RSS_LIMIT
            or current_size >= BYTE_LIMIT
        ):
            raise RuntimeError("Track process or cumulative budget reached")

    active = None
    try:
        for row in rows:
            if (row["phase"] == "fixture") != (phase == "fixture"):
                continue
            check(True)
            ident = row["id"]
            if ident in ledger["trials"]:
                raise RuntimeError("No repeated trial ID permitted")
            dest = output / ident
            dest.mkdir(exist_ok=False)
            active = ledger["trials"][ident] = {**row, "status": "running", "started_utc": now()}
            dump(ledger_path, ledger)
            result = one_trial(dest, row, config, check, order_block, gradient_policy)
            result.update(source_fingerprint=source["fingerprint"], source_commit=source["commit"])
            dump(dest / "result.json", result)
            if row["phase"] == "repeat":
                original = output / f"R2-{track}-GATE-{row['arm']}-{row['root']}"
                same_repeat(original, dest)
                ledger["repeat_exact"] = True
            if (
                track == "A"
                and row["phase"] == "screen"
                and row["model"] == "GATE"
                and row["arm"] != "anchor"
            ):
                anchor = output / f"R2-A-GATE-anchor-{row['root']}"
                baseline = json.loads((anchor / "result.json").read_text())
                if (
                    baseline["fit"]["exposure"] != result["fit"]["exposure"]
                    or baseline["fit"]["initial_parameter_hash"]
                    != result["fit"]["initial_parameter_hash"]
                ):
                    raise RuntimeError("Gradient-policy arm changed inputs or initial parameters")
                dump(dest / "paired.json", compare(anchor, dest))
            active.update(
                status="complete",
                finished_utc=now(),
                artifacts={p.name: digest(p) for p in sorted(dest.iterdir())},
            )
            if phase == "fixture":
                ledger["preflight"] = fixture_projection(
                    result, rows, sum(p.stat().st_size for p in dest.iterdir()), config
                )
                projected = ledger["preflight"]
                projected["passes_local_ceilings"] &= (
                    projected["projected_cpu_seconds"] <= 0.75 * 600
                    and projected["projected_wall_seconds"] <= 0.75 * 1200
                    and projected["projected_bytes"] < 0.75 * BYTE_LIMIT
                )
            dump(ledger_path, ledger)
            print(f"{ident} complete", flush=True)
            active = None
        check(True)
        session["status"] = "complete"
    except BaseException as error:
        if active:
            active.update(status="failed", error=repr(error), finished_utc=now())
        session.update(status="failed", error=repr(error))
        raise
    finally:
        session.update(
            finished_utc=now(),
            cpu_seconds=time.process_time(),
            wall_seconds=time.monotonic() - started,
            peak_rss_bytes=rss_bytes(),
            archive_bytes=sum(p.stat().st_size for p in output.rglob("*") if p.is_file()),
        )
        dump(ledger_path, ledger)
