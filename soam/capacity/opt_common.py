"""Finite, paired GCAP optimization inventory, training and evidence archive."""

import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import torch

from .data import corpus, patterns
from .engine import evaluate, fit, plateau, tensor_hash, validation
from .models import Memory, fingerprint
from .runner import MANIFEST, ROOT, digest, dump, now, rss_bytes, save_tensor

MODELS = ("GATE", "MOD", "FLAT", "RNN", "RNN2", "FF")
ENV_THREADS = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
# The coordinator independently enforces aggregate process trees and all session costs.
CPU_LIMIT, WALL_LIMIT, RSS_LIMIT, BYTE_LIMIT = 3000, 6000, 1024**3, 420 * 1024**2


def inventory(track, manifest):
    arm, fixture = manifest["intervention"], manifest["fixture_root"]
    rows = [
        {
            "id": f"R1-{track}-fixture",
            "phase": "fixture",
            "model": "GATE",
            "arm": arm,
            "root": fixture,
        }
    ]
    for root in manifest["roots"]:
        for model in MODELS:
            for policy in ("constant", arm) if track == "A" else (arm,):
                rows.append(
                    {
                        "id": f"R1-{track}-{model}-{policy}-{root}",
                        "phase": "screen",
                        "model": model,
                        "arm": policy,
                        "root": root,
                    }
                )
        if track == "A":
            rows.append(
                {
                    "id": f"R1-A-BANK-{root}",
                    "phase": "screen",
                    "model": "BANK",
                    "arm": "bank",
                    "root": root,
                }
            )
    rows.append(
        {
            "id": f"R1-{track}-repeat",
            "phase": "repeat",
            "model": "GATE",
            "arm": arm,
            "root": manifest["repeat_root"],
        }
    )
    return rows


def identity():
    files = [
        "pyproject.toml",
        "uv.lock",
        "docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md",
        "docs/protocols/gated_capacity_dev_v1.json",
        "soam/capacity/__init__.py",
        "soam/capacity/data.py",
        "soam/capacity/engine.py",
        "soam/capacity/models.py",
        "soam/capacity/runner.py",
        "soam/capacity/opt_common.py",
        "tests/test_capacity.py",
    ]
    for track in ("a", "b"):
        files.extend(
            [
                f"soam/capacity/opt_{track}.py",
                f"tests/test_capacity_opt_{track}.py",
                f"docs/GCAP_OPT_TRACK_{track.upper()}.md",
                f"reports/gcap-opt-{track}/manifest.json",
            ]
        )
    hashes = {name: digest(ROOT / name) for name in sorted(files)}
    for args in (["ls-files", "--error-unmatch", "--"], ["diff", "--exit-code", "HEAD", "--"]):
        subprocess.run(["git", *args, *files], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    return {
        "hashes": hashes,
        "fingerprint": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "torch": str(torch.__version__),
        "device": "cpu",
        "dtype": "float64",
        "torch_threads": torch.get_num_threads(),
        "interop_threads": torch.get_num_interop_threads(),
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "thread_environment": {name: os.environ.get(name) for name in ENV_THREADS},
    }


def content_hash(item):
    """Stable typed digest for optimizer/state/history trees, independent of torch.save format."""
    if torch.is_tensor(item):
        item = ["tensor", str(item.dtype), list(item.shape), tensor_hash(item)]
    elif isinstance(item, dict):
        item = [
            "mapping",
            [
                (str(k), content_hash(v))
                for k, v in sorted(item.items(), key=lambda entry: str(entry[0]))
            ],
        ]
    elif isinstance(item, (tuple, list)):
        item = ["sequence", [content_hash(value) for value in item]]
    return hashlib.sha256(json.dumps(item, allow_nan=False).encode()).hexdigest()


class Exposure:
    def __init__(self, provider, count, slots):
        self.provider, self.slots = provider, slots
        self.unique = [set() for _ in range(count)]
        self.digests = {
            name: hashlib.sha256() for name in ("pattern_clean", "pattern_mask", "cues")
        }
        self.clean = 0

    def __call__(self, update, indices, x, y, fixed_masks):
        masks = fixed_masks.numpy()
        if self.provider is not None:
            x, masks = self.provider(update, indices, x, y)
        masks = np.asarray(masks, dtype="<i8")
        ids = indices // self.slots
        if masks.shape != ids.shape or not np.array_equal(masks == -1, fixed_masks.numpy() == -1):
            raise ValueError("Wrong mask shape or clean-slot sequence")
        if x.shape != y.shape or x.dtype != torch.float64 or x.device.type != "cpu":
            raise ValueError("Wrong training cue format")
        if not torch.isfinite(x).all() or not torch.all((x == 0) | (x == y)):
            raise ValueError("Training cues must be erasures of the intended targets")
        self.clean += int((masks == -1).sum())
        self.digests["pattern_clean"].update(
            np.column_stack((ids, masks == -1)).astype("<i8").tobytes()
        )
        self.digests["pattern_mask"].update(np.column_stack((ids, masks)).astype("<i8").tobytes())
        self.digests["cues"].update(x.contiguous().numpy().tobytes())
        for ident, mask in zip(ids.tolist(), masks.tolist(), strict=True):
            self.unique[ident].add(mask)
        return x

    def hashes(self):
        return {key: value.hexdigest() for key, value in self.digests.items()}

    def receipt(self):
        return {
            **self.hashes(),
            "clean_presentations": self.clean,
            "distinct_records_including_clean": sum(map(len, self.unique)),
            "distinct_erased_masks_per_target": [len(row - {-1}) for row in self.unique],
            "provider_bytes": getattr(self.provider, "resource_bytes", 0),
        }


@torch.no_grad()
def selected_diagnostics(model, bank, root, config, arrays, check):
    before = fingerprint(model)
    practice = corpus(bank, root, "train", config)
    erased = practice["mask_ids"] != -1
    practice_score = validation(model, {k: practice[k][erased] for k in ("x", "y")}, check)
    dev = validation(model, corpus(bank, root, "validation", config), check)
    screen = corpus(bank, root, "screen", config)
    wrong = (arrays["prediction"] >= 0) != (screen["y"] > 0)
    missing = screen["x"] == 0
    if fingerprint(model) != before:
        raise RuntimeError("Diagnostic inference changed persistent tensors")
    return {
        "practice": practice_score,
        "validation": dev,
        "practice_minus_validation_exact": practice_score["exact_recall"] - dev["exact_recall"],
        "screen_bit_partitions": {
            k: {
                "wrong": int(wrong[mask].sum()),
                "count": int(mask.sum()),
                "ber": float(wrong[mask].double().mean()),
            }
            for k, mask in (("erased", missing), ("visible", ~missing))
        },
    }


def same_repeat(original, repeated):
    def read(path):
        return json.loads((path / "result.json").read_text())

    a, b = read(original), read(repeated)
    for field in (
        "metrics",
        "parameter_hash",
        "screen_cues_sha256",
        "bank_sha256",
        "diagnostics",
        "exposure",
        "prefix600",
        "resources",
    ):
        if a[field] != b[field]:
            raise RuntimeError(f"Repeat mismatch in {field}")
    for field in (
        "validation_history",
        "selected_update",
        "selected_parameter_hash",
        "initial_parameter_hash",
        "presentations_sha256",
    ):
        if a["fit"][field] != b["fit"][field]:
            raise RuntimeError(f"Repeat mismatch in fit {field}")
    with (
        np.load(original / "predictions.npz") as left,
        np.load(repeated / "predictions.npz") as right,
    ):
        if set(left.files) != set(right.files) or any(
            not np.array_equal(left[k], right[k]) for k in left.files
        ):
            raise RuntimeError("Repeat prediction arrays disagree")


def one_trial(dest, row, config, check, learning_rate, provider_factory):
    start_cpu, start_wall = time.process_time(), time.monotonic()
    arm, root, name = row["arm"], row["root"], row["model"]
    bank = patterns(root, config)
    model = None if name == "BANK" else Memory(name, 32, root, config)
    fixture = row["phase"] == "fixture"
    extra = {}
    if model is None:
        m, d = bank.shape
        resources = {
            "trainable_parameters": 0,
            "persistent_bytes": bank.numel() * 8,
            "retained_state_scalars": 0,
            "state_bytes": 0,
            "deployment_bytes": 8 * (3 * m * d + 3 * m + 4 * d),
            "packed_bank_lower_bound_bytes": math.ceil(m * d / 8),
        }
        fitted = None
    else:
        resources = model.resources()
        provider = provider_factory(bank, root, config) if arm == "coverage" else None
        exposure = Exposure(provider, len(bank), config["cue_counts"]["train"] + 1)
        prefix = {}

        def checkpoint(state):
            if state["update"] == 600:
                prefix.update(
                    {k: content_hash(state[k]) for k in ("current", "optimizer", "history")}
                )
                prefix.update(exposure.hashes())
            save_tensor(dest / "checkpoint.pt", state)

        fitted = fit(
            model,
            bank,
            root,
            config,
            check,
            checkpoint,
            fixture=fixture,
            learning_rate_at=learning_rate if arm == "decay" else None,
            training_inputs=exposure,
            fixed_horizon=True,
        )
        hist = fitted["validation_history"][1:]
        stops = [h["update"] for i, h in enumerate(hist) if plateau(hist[: i + 1], config)]
        fitted.update(
            plateau_reached=bool(stops),
            historical_first_plateau=next(iter(stops), None),
            historical_terminal_plateau=plateau(hist, config),
            optimization_limited=not bool(stops) and not fixture,
        )
        if provider is not None:
            fitted["distinct_fixed_slots_seen"] = fitted.pop("distinct_training_records_seen")
            fitted["fixed_slot_corpus_size"] = fitted.pop("training_corpus_records")
            fitted["fixed_slot_cues_sha256"] = fitted.pop("training_cues_sha256")
        save_tensor(dest / "selected.pt", model.state_dict())
        extra.update(exposure=exposure.receipt(), prefix600=prefix)
    if resources["deployment_bytes"] > config["deployment_bytes"]["32"]:
        raise RuntimeError("Deployment byte ceiling exceeded")
    eval_cpu, eval_wall = time.process_time(), time.monotonic()
    result, arrays = evaluate(model, bank, root, config, check)
    if model is not None:
        extra["diagnostics"] = selected_diagnostics(model, bank, root, config, arrays, check)
    np.savez_compressed(dest / "predictions.npz", **{k: v.numpy() for k, v in arrays.items()})
    result.update(
        cell=row,
        resources=resources,
        fit=fitted,
        **extra,
        evaluation_cpu_seconds=time.process_time() - eval_cpu,
        evaluation_wall_seconds=time.monotonic() - eval_wall,
        cpu_seconds=time.process_time() - start_cpu,
        wall_seconds=time.monotonic() - start_wall,
        peak_rss_bytes=rss_bytes(),
    )
    return result


def fixture_projection(result, rows, size_bytes, config):
    """Conservative projection using GATE for every neural fit, twice measured cost."""
    f = result["fit"]
    updates = config["maximum_updates"]
    samples = len(f["validation_history"])
    validation_count = 1 + updates // config["validation_every"]
    estimated = (
        f["training_cpu_seconds"] / f["updates"] * updates
        + f["validation_cpu_seconds"] / samples * validation_count
        + result["evaluation_cpu_seconds"]
    )
    # Python, hashing, batch transforms, checkpoints and accounting are outside fit timers.
    excluded = max(
        0.0,
        result["cpu_seconds"]
        - f["training_cpu_seconds"]
        - f["validation_cpu_seconds"]
        - result["evaluation_cpu_seconds"],
    )
    estimated += excluded / f["updates"] * updates
    fits = sum(r["model"] != "BANK" and r["phase"] != "fixture" for r in rows)
    banks = sum(r["model"] == "BANK" for r in rows)
    cpu = 2 * (fits * estimated + banks * result["evaluation_cpu_seconds"])
    wall = cpu * max(1, result["wall_seconds"] / result["cpu_seconds"])
    # Later result files have longer curves and more mature predictions; selected tensor shapes
    # for RNN2 versus GATE differ. Factor four bounds the expected archive multiplier.
    projected_bytes = 4 * size_bytes * len(rows)
    return {
        "projected_cpu_seconds": cpu,
        "projected_wall_seconds": wall,
        "projected_bytes": projected_bytes,
        "time_multiplier": 2,
        "bytes_multiplier": 4,
        "passes_local_ceilings": cpu < 0.75 * CPU_LIMIT
        and wall < 0.75 * WALL_LIMIT
        and projected_bytes < 0.75 * BYTE_LIMIT
        and result["peak_rss_bytes"] < RSS_LIMIT,
    }


def run_track(track, phase, output, manifest_path, learning_rate=None, provider_factory=None):
    """Run only pre-enumerated cells after coordinator fixture or scientific release."""
    manifest = json.loads(Path(manifest_path).read_text())
    canonical = ROOT / f"reports/gcap-opt-{track.lower()}/manifest.json"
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
            result = one_trial(dest, row, config, check, learning_rate, provider_factory)
            result.update(source_fingerprint=source["fingerprint"], source_commit=source["commit"])
            dump(dest / "result.json", result)
            if row["phase"] == "repeat":
                original = output / f"R1-{track}-GATE-{row['arm']}-{row['root']}"
                same_repeat(original, dest)
                ledger["repeat_exact"] = True
            if track == "A" and row["phase"] == "screen" and row["arm"] == "decay":
                baseline = output / f"R1-A-{row['model']}-constant-{row['root']}" / "result.json"
                old = json.loads(baseline.read_text())
                if (
                    old["prefix600"] != result["prefix600"]
                    or old["exposure"] != result["exposure"]
                    or old["fit"]["initial_parameter_hash"]
                    != result["fit"]["initial_parameter_hash"]
                ):
                    raise RuntimeError(
                        "Schedule pair diverged during equal-rate prefix or exposure"
                    )
            active.update(
                status="complete",
                finished_utc=now(),
                artifacts={p.name: digest(p) for p in sorted(dest.iterdir())},
            )
            if phase == "fixture":
                ledger["preflight"] = fixture_projection(
                    result, rows, sum(p.stat().st_size for p in dest.iterdir()), config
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
