"""Run exactly the released SOAM-124 phase with process- and attempt-level receipts."""

import argparse
import fcntl
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch

from soam.capacity.runner import digest, dump, rss_bytes
from soam.sparse_modulation.common import THREAD_ENV

from .neural_b import call_limits, execute

INVENTORY = "reports/associative-information-campaign/initial-inventory.json"
ARCHIVE = "reports/associative-information-b/archive"


def text_json(path):
    return json.loads(path.read_text())


def verify_modules(root, hashes):
    for name, module in list(sys.modules.items()):
        if name != "soam" and not name.startswith("soam."):
            continue
        origin = getattr(module, "__file__", None)
        if origin is None:
            raise RuntimeError(f"SOAM module has no source file: {name}")
        path = Path(origin).resolve()
        if not path.is_relative_to(root) or path.relative_to(root).as_posix() not in hashes:
            raise RuntimeError(
                f"Imported SOAM source is outside the frozen worktree/roster: {path}"
            )


def verify_release(release, phase, root):
    required = {
        "campaign": "SOAM-122",
        "protocol_version": 1,
        "numerical_release": True,
        "track": "B",
        "phase": phase,
        "expected_worktree": str(root),
    }
    if any(release.get(k) != v for k, v in required.items()) or not release.get(
        "approved_allocation"
    ):
        raise ValueError("Missing or conflicting phase/allocation release")
    if Path(release["expected_python"]).absolute() != Path(sys.executable).absolute():
        raise ValueError("Unregistered Python executable")
    if os.environ.get("PYTHONPATH") != str(root) or Path.cwd().resolve() != root:
        raise ValueError("Worktree or PYTHONPATH mismatch")
    hashes = release["source_hashes"]
    verify_modules(root, hashes)
    fingerprint = hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if fingerprint != release["source_fingerprint"] or INVENTORY not in hashes:
        raise ValueError("Source roster/fingerprint mismatch")
    for name, checksum in hashes.items():
        p = (root / name).resolve()
        if not p.is_relative_to(root) or digest(p) != checksum:
            raise ValueError(f"Scientific source changed: {name}")
    subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", *hashes],
        cwd=root,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    subprocess.run(
        ["git", "diff", "--exit-code", "HEAD", "--"],
        cwd=root,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    if phase == "bridge" and (
        release.get("native_gate_passed") is not True or not release.get("native_evidence_sha256")
    ):
        raise ValueError("Native gate lacks coordinator release/evidence")
    if phase == "bridge":
        evidence = Path(release["native_evidence_path"])
        if not evidence.is_absolute() or digest(evidence) != release["native_evidence_sha256"]:
            raise ValueError("Verified native gate evidence file required")
        native = text_json(evidence)
        if native.get("passed") is not True or native["source_fingerprint"] != fingerprint:
            raise ValueError("Native stage did not pass with the released source")
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


class Counter:
    """Counters live in an on-disk mmap and are incremented before model calls."""

    def __init__(self, dest, limits, check):
        self.limits = limits
        self.index = {k: i for i, k in enumerate(limits)}
        self.check = check
        self.count = np.lib.format.open_memmap(
            dest / "calls.npy", mode="w+", dtype=np.int64, shape=(len(limits), 2)
        )
        self.count[:] = 0
        self.count.flush()
        dump(
            dest / "call-limits.json",
            {
                "phases": list(limits),
                "max_examples": limits,
                "columns": ["attempted_examples", "attempted_forwards"],
            },
        )

    def consume(self, mode, examples):
        i = self.index[mode]
        batch_size = {"train": 32, "validation": 128}.get(mode, 1)
        if (
            not isinstance(examples, int)
            or examples != batch_size
            or self.count[i, 0] + examples > self.limits[mode]
        ):
            raise RuntimeError(f"Call budget exceeded: {mode}")
        if self.count[i, 1] % 32 == 0:
            self.check()
        self.count[i] += (examples, 1)

    def finish(self):
        self.count.flush()
        if not np.array_equal(self.count[:, 0], list(self.limits.values())):
            raise ValueError("Incomplete numerical inventory")
        return {k: self.count[i].tolist() for k, i in self.index.items()}


def create_attempt(out, row):
    dest = out / row["id"]
    dest.mkdir(exist_ok=False)
    dump(
        dest / "attempt.json",
        {"status": "started", "fit_cost": 1, "id": row["id"], "root": row["root"]},
    )
    return dest


def same_repeat(a, b):
    ma = {k: r["array_hashes"] for k, r in a["evaluations"].items()}
    mb = {k: r["array_hashes"] for k, r in b["evaluations"].items()}
    fields = ("data_hashes", "bank_hashes", "preassigned_hash", "initial_hash", "seeds")
    fit_fields = ("array_hashes", "selected_hash", "history", "selected_update")
    return (
        all(a[k] == b[k] for k in fields)
        and all(a["fit"][k] == b["fit"][k] for k in fit_fields)
        and ma == mb
    )


def fixture_projection(result, dest, release):
    """Two-times upper forecast from the measured stable fixture and constructed rank-cost check."""
    # Remaining attempts include 9 stable policies (5 modulated with repeat), 8 cue policies,
    # and 4 compact. Attribute stable modulated costs to unmodulated and compact paths too.
    fit = result["fit"]
    rank_factor = max(1.5, float(release["cue_stable_check_forward_cpu_ratio"]))
    if not np.isfinite(rank_factor):
        raise ValueError("Missing finite constructed cue-vs-stable timing")
    weighted_fits = 13 + 8 * rank_factor
    base_fit = fit["training_cpu_including_validation"] - fit["validation_cpu"]
    fitting = weighted_fits * (24 * base_fit + (25 / 2) * fit["validation_cpu"])
    counted = result["evaluations"]
    score_rate = max(
        counted[s]["cpu_seconds"] / counted[s]["queries"] for s in ("screen", "wrong_stable")
    )
    # A clean/zero condition has only 16 rows, so price its file setup separately.
    small_rate = max(counted[s]["cpu_seconds"] for s in ("clean", "zero"))
    ordinary_large = 21 * 1024
    causal_large = 4 * 2 * 1024 + 5 * 1024
    score_cpu = (ordinary_large + causal_large + 8 * 1024 * (rank_factor - 1)) * score_rate
    score_cpu += (21 + 5 + 8 * (rank_factor - 1)) * small_rate
    outside = max(
        0.0,
        result["cpu_seconds"]
        - fit["training_cpu_including_validation"]
        - sum(e["cpu_seconds"] for e in counted.values()),
    )
    predicted_cpu = 2 * (fitting + score_cpu + 21 * outside)
    predicted_wall = predicted_cpu * max(
        1.0, result["wall_seconds"] / max(result["cpu_seconds"], 1e-9)
    )
    # Use real compressed fixture member sizes for training, allowing 24x for 1200/50.
    # Archive the 8 cue arms' streams separately at uncompressed float64 size.
    with ZipFile(dest / "training.npz") as archived:
        arithmetic_bytes = sum(
            info.compress_size
            * (9 if "gain" in info.filename or info.filename.startswith("train_u") else 21)
            for info in archived.infolist()
        )
    training_bytes = 24 * arithmetic_bytes + 8 * 1200 * 32 * 3 * 8
    large_bytes = max((dest / (s + ".npz")).stat().st_size for s in ("screen", "wrong_stable"))
    small_bytes = max((dest / (s + ".npz")).stat().st_size for s in ("clean", "zero"))
    # 34 large files = 21 ordinary + 8 cue latch probes + 5 stable wrong routes.
    # Include 21 small clean, 5 zero controls, each selected checkpoint, plus 256 KiB
    # per fit for paths, ZIP metadata, config, per-target scores and final session output.
    predicted_bytes = 2 * (
        training_bytes
        + 34 * large_bytes
        + 26 * small_bytes
        + 21 * ((dest / "selected.pt").stat().st_size + 256 * 1024)
    )
    caps = {
        "cpu": 0.75 * (release["remaining_track_cpu_seconds"] - result["cpu_seconds"]),
        "wall": 0.75 * (release["remaining_track_wall_seconds"] - result["wall_seconds"]),
        "bytes": 0.75
        * (
            release["remaining_track_artifact_bytes"]
            - sum(p.stat().st_size for p in dest.iterdir() if p.is_file())
        ),
    }
    return {
        "safety_factor": 2,
        "rank_factor": rank_factor,
        "cpu": predicted_cpu,
        "wall": predicted_wall,
        "bytes": int(predicted_bytes),
        "remaining_limits75": caps,
        "passed_internal": predicted_cpu <= caps["cpu"]
        and predicted_wall <= caps["wall"]
        and predicted_bytes <= caps["bytes"],
        "scope": "Model phase forecast; coordinator additionally reconciles supervisor, checks, and full remaining trial allocation.",
    }


def run(phase, output, release_path):
    root = Path.cwd().resolve()
    if output.resolve() != root / ARCHIVE:
        raise ValueError("Unexpected output location")
    if any(os.environ.get(k) != "1" for k in THREAD_ENV):
        raise RuntimeError("Expected one thread in all numerical libraries")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    release = text_json(release_path)
    commit = verify_release(release, phase, root)
    inventory = text_json(root / INVENTORY)["trials"]
    phases = {"fixture"} if phase == "fixture" else {"bridge", "repeat"}
    rows = [r for r in inventory if r["track"] == "B" and r["phase"] in phases]
    names = [r["id"] for r in rows]
    if (
        names != release["trial_ids"]
        or len(names) != len(set(names))
        or len(rows) != (1 if phase == "fixture" else 21)
    ):
        raise ValueError("Wrong/incomplete/duplicate release inventory")
    output.mkdir(exist_ok=True, parents=True)
    with (output / "run.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run_locked(phase, output, rows, release, release_path, commit)


def run_locked(phase, out, rows, release, release_path, commit):
    path = out / (phase + "-session.json")
    if path.exists() or any((out / r["id"]).exists() for r in rows):
        raise FileExistsError("Existing phase or attempt; no automatic retries")
    if phase == "bridge":
        fixture = text_json(out / "fixture-session.json")
        forecast = text_json(out / "AI1-B-FIX" / "result.json")["preflight"]
        if (
            fixture["status"] != "complete"
            or fixture["source_fingerprint"] != release["source_fingerprint"]
            or not forecast["passed_internal"]
        ):
            raise ValueError("Compatible completed fixture required")
    registered = len(list(out.glob("AI1-B-*/attempt.json")))
    if registered + len(rows) > 22 or registered != (0 if phase == "fixture" else 1):
        raise ValueError("Physical fitting inventory exceeded")
    start, wall = time.process_time(), time.monotonic()
    origin_bytes = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    ledger = {
        "status": "running",
        "phase": phase,
        "trial_ids": [r["id"] for r in rows],
        "attempts": [],
        "generating_commit": commit,
        "source_fingerprint": release["source_fingerprint"],
        "release_sha256": digest(release_path),
        "release": release,
        "python": sys.executable,
        "version": platform.python_version(),
        "torch": str(torch.__version__),
        "numpy": np.__version__,
        "thread_environment": {k: os.environ[k] for k in THREAD_ENV},
        "worktree": str(Path.cwd()),
        "dtype": "float64",
        "torch_intra": torch.get_num_threads(),
        "torch_inter": torch.get_num_interop_threads(),
        "resolved_modules": {
            k: str(Path(m.__file__).resolve())
            for k, m in sys.modules.items()
            if k == "soam" or k.startswith("soam.")
        },
    }

    def check():
        if (
            time.process_time() - start > release["cpu_seconds"]
            or time.monotonic() - wall > release["wall_seconds"]
            or rss_bytes() > release["memory_bytes"]
        ):
            raise RuntimeError("Numerical time or memory ceiling exceeded")

    def disk():
        used = sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) - origin_bytes
        if used > release["artifact_bytes"]:
            raise RuntimeError("New artifact ceiling exceeded")
        return used

    dump(path, ledger)
    try:
        for row in rows:
            check()
            disk()
            dest = create_attempt(out, row)
            ledger["attempts"].append(row["id"])
            dump(path, ledger)
            budget = Counter(dest, call_limits(row), check)
            local_cpu, local_wall = time.process_time(), time.monotonic()
            try:
                result = execute(row, dest, budget)
                result["calls"] = budget.finish()
                result["scope"] = {
                    "source": release["source_fingerprint"],
                    "commit": commit,
                    "protocol_sha256": release["source_hashes"][
                        "docs/ASSOCIATIVE_INFORMATION_CAMPAIGN.md"
                    ],
                    "inventory_sha256": release["source_hashes"][INVENTORY],
                }
                result["cpu_seconds"] = time.process_time() - local_cpu
                result["wall_seconds"] = time.monotonic() - local_wall
                if row["phase"] == "fixture":
                    result["preflight"] = fixture_projection(result, dest, release)
                if "repeats" in row:
                    result["exact_repeat"] = same_repeat(
                        text_json(out / row["repeats"] / "result.json"), result
                    )
                    if not result["exact_repeat"]:
                        raise RuntimeError("Exact repeat failed")
                dump(dest / "result.json", result)
                check()
                disk()
                artifacts = {p.name: digest(p) for p in dest.iterdir() if p.name != "attempt.json"}
                dump(
                    dest / "attempt.json",
                    {"status": "complete", "trial": row, "artifacts": artifacts},
                )
            except BaseException as failure:
                budget.count.flush()
                dump(
                    dest / "attempt.json",
                    {
                        "status": "stopped",
                        "trial": row,
                        "error": repr(failure),
                        "counts": budget.count.tolist(),
                    },
                )
                raise
        ledger["status"] = "complete"
    except BaseException as failure:
        ledger.update(status="stopped", error=repr(failure))
        raise
    finally:
        ledger.update(
            cpu_seconds=time.process_time() - start,
            execution_wall_seconds=time.monotonic() - wall,
            max_process_rss_bytes=rss_bytes(),
            numerical_artifact_bytes_before_final_receipt=sum(
                p.stat().st_size for p in out.rglob("*") if p.is_file()
            )
            - origin_bytes,
        )
        dump(path, ledger)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "bridge"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    run(args.phase, args.output, args.release)
