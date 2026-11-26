"""SOAM-128 symmetric cue-only assistant. The receiver and corpus belong to the common stage."""

import numpy as np

GROUPS = 16
SYMBOLS = 4
SWEEPS = 6


def require(value, message):
    if not value:
        raise ValueError(message)


def fit(clean_codes):
    """One populated store from the 16 unique sensory acquisitions, no outcomes."""
    x = np.asarray(clean_codes)
    require(x.dtype == np.float64 and x.shape == (16, GROUPS, SYMBOLS), "Clean code layout")
    require(np.all((x == 0) | (x == 1)) and np.all(x.sum(2) == 1), "Malformed clean values")
    vectors = x.reshape(16, -1)
    require(len(np.unique(vectors, axis=0)) == 16, "Duplicate clean acquisitions")
    centered = vectors - 0.25
    w = (centered.T @ centered) / 16
    for g in range(GROUPS):
        block = slice(SYMBOLS * g, SYMBOLS * (g + 1))
        w[block, block] = 0
    require(np.array_equal(w, w.T), "Asymmetric store")
    w.setflags(write=False)
    return w


def encode_state(state):
    return (state.argmax(1) + 1).astype(np.uint8) * state.any(1)


def recall(w, cue):
    """Return current evidence, its same-trajectory first sweep, final state and audit trail.

    Each visit code is -1 for an unvisited group, 0 for an unchanged free group,
    or 1–4 for a newly selected symbol. No source of identity reaches this function.
    The strict comparisons are exact because all stored weights are dyadic.
    """
    require(
        w.shape == (64, 64) and w.dtype == np.float64 and not w.flags.writeable, "Store custody"
    )
    require(cue.shape == (GROUPS, SYMBOLS) and cue.dtype == np.float64, "Input shape or dtype")
    require(np.all((cue == 0) | (cue == 1)) and np.all(cue.sum(1) <= 1), "Malformed sensory input")
    state = cue.copy()
    free = np.flatnonzero(~cue.any(1))
    clamped = cue.any(1)
    visit = np.full((SWEEPS, GROUPS), -1, dtype=np.int8)
    states = np.zeros((SWEEPS + 1, GROUPS), dtype=np.uint8)
    energies = np.full(SWEEPS + 1, np.nan)
    v = state.reshape(-1)
    energies[0] = -0.5 * (v @ w @ v)
    states[0] = encode_state(cue)
    first_group = cue.copy()
    if not len(free):
        return {
            "first_group": first_group,
            "one": cue.copy(),
            "full": state,
            "states": states,
            "energies": energies,
            "visit": visit,
            "sweeps": 0,
            "converged": True,
            "field_evaluations": 0,
        }
    for t in range(SWEEPS):
        old_energy = energies[t]
        for i in free:
            fields = w[SYMBOLS * i : SYMBOLS * (i + 1)] @ v
            high = fields.max()
            winners = np.flatnonzero(fields == high)
            old_field = fields @ state[i]
            visit[t, i] = 0
            if len(winners) == 1 and high > 0 and high > old_field:
                j = winners[0]
                state[i] = 0
                state[i, j] = 1
                visit[t, i] = j + 1
                old_energy -= high - old_field
            if t == 0 and i == free[0]:
                first_group = state.copy()
        require(np.array_equal(state[clamped], cue[clamped]), "Observed group changed")
        energies[t + 1] = -0.5 * (v @ w @ v)
        require(energies[t + 1] == old_energy and energies[t + 1] <= energies[t], "Energy identity")
        states[t + 1] = encode_state(state)
        if t == 0:
            one = state.copy()
        converged = not (visit[t] > 0).any()
        if converged:
            break
    return {
        "first_group": first_group,
        "one": one,
        "full": state,
        "states": states,
        "energies": energies,
        "visit": visit,
        "sweeps": t + 1,
        "converged": bool(converged),
        "field_evaluations": int(len(free) * (t + 1)),
    }


def run_bank(shared, dest, expected_receipt, root, phase, count, guard):
    """One already-released W build. Sealed predictions precede loading evaluator truth."""
    from soam.cue_assist_common import load_shared, paired_scores, read_receiver, score_arm

    receipt = load_json(shared / "receipt.json")
    supplied = load_shared(
        shared,
        root,
        phase,
        ("acquisition.npz", "decoder.npy", "observations.npz"),
        expected_receipt,
    )
    require(set(supplied) == {"clean_codes", "decoder", "x", "h"}, "Unexpected front-end exposure")
    clean, D, x, h = (supplied[k] for k in ("clean_codes", "decoder", "x", "h"))
    require(
        x.shape == h.shape == (384, 16, 4)
        and x.dtype == h.dtype == np.float64
        and D.shape == (64, 32)
        and D.dtype == np.float64,
        "Shared array layout",
    )
    require(
        np.all((x == 0) | (x == 1))
        and np.all((h == 0) | (h == 1))
        and np.all(x.sum(2) <= 1)
        and np.all(h.sum(2) <= 1)
        and np.all(x.sum(axis=(1, 2)) == 10)
        and np.all(h.sum(axis=(1, 2)) == 2)
        and not (x.any(2) & h.any(2)).any(),
        "Views must contain disjoint 10+2 observed groups",
    )
    D.setflags(write=False)
    guard()
    require(count[0] == 0, "Duplicate W acquisition")
    count[0] += 1
    W = fit(clean)
    np.save(dest / "W.npy", W, allow_pickle=False)
    whash = content_hash(W)
    dhash = content_hash(D)
    codes, logits = {}, {}
    trace = {}
    for view, observed, nfree in (("x", x, 6), ("union", x + h, 4)):
        ns = np.zeros(384, dtype=np.uint8)
        stable = np.zeros(384, dtype=bool)
        states = np.zeros((384, 7, 16), dtype=np.uint8)
        firstgroup = np.zeros((384, 16), dtype=np.uint8)
        energy = np.full((384, 7), np.nan)
        visits = np.full((384, 6, 16), -1, dtype=np.int8)
        for step in ("one", "full"):
            arm = f"ph_{step}_{view}"
            codes[arm] = np.empty((384, 16, 4), dtype=np.float64)
            logits[arm] = np.empty((384, 2, 16), dtype=np.float64)
        for j, cue in enumerate(observed):
            if j % 16 == 0:
                guard()
            require(count[1] < 768, "Trajectory cap")
            count[1] += 1
            row = recall(W, cue)
            ns[j], stable[j] = row["sweeps"], row["converged"]
            states[j], energy[j], visits[j] = row["states"], row["energies"], row["visit"]
            firstgroup[j] = encode_state(row["first_group"])
            require(
                row["field_evaluations"] == nfree * ns[j] and ns[j] <= 6, "Group visit inventory"
            )
            count[3] += row["field_evaluations"]
            for step in ("one", "full"):
                arm = f"ph_{step}_{view}"
                z = codes[arm][j] = row[step]
                require(count[2] < 1536, "Receiver call cap")
                count[2] += 1
                logits[arm][j] = read_receiver(D, z)
        trace.update(
            {
                view + "_sweeps": ns,
                view + "_converged": stable,
                view + "_states": states,
                view + "_energies": energy,
                view + "_visit": visits,
                view + "_first_group": firstgroup,
            }
        )
    require(count[:3].tolist() == [1, 768, 1536] and count[3] <= 23040, "Incomplete bank counts")
    require(
        content_hash(W) == whash and content_hash(D) == dhash and np.isfinite(D).all(),
        "Persistent array mutation",
    )
    np.savez_compressed(dest / "trajectories.npz", **trace)
    np.savez_compressed(
        dest / "arms.npz",
        **{k + "_completion": v for k, v in codes.items()},
        **{k + "_logits": v for k, v in logits.items()},
    )
    # Raw file seal is recorded before reading member identities or target payloads.
    prediction_sha = sha(dest / "arms.npz")
    guard()
    evaluator = load_shared(shared, root, phase, ("evaluator.npz",), expected_receipt)
    member, strata, mask, twins, payloads = (
        evaluator[k] for k in ("member", "stratum", "mask", "twin_partner", "payloads")
    )
    inputs = {"x": x, "union": x + h}
    scores = {}
    settling = {}
    for arm, completion in codes.items():
        view = arm.rsplit("_", 1)[1]
        scores[arm] = score_arm(
            clean, payloads, member, strata, completion, logits[arm], inputs[view], twins
        )
    for view in inputs:
        one, full = (f"ph_{s}_{view}" for s in ("one", "full"))
        settling[view] = paired_scores(logits[full], logits[one], payloads, member, strata)
    loop_metrics = {}
    target = encode_many(clean[member])
    for view, nfree in (("x", 6), ("union", 4)):
        ns = trace[view + "_sweeps"]
        states = trace[view + "_states"]
        stop = trace[view + "_converged"]
        loop_metrics[view] = {}
        for s in range(3):
            take = strata == s
            # Once a trajectory stops, carry its terminal state for the fixed-horizon curve.
            per_cycle = []
            for t in range(7):
                z = states[np.arange(384), np.minimum(ns, t)]
                per_cycle.append(
                    {
                        "exact_cues": int((z[take] == target[take]).all(1).sum()),
                        "wrong_or_unresolved_groups": int((z[take] != target[take]).sum()),
                        "unresolved_groups": int((z[take] == 0).sum()),
                    }
                )
            loop_metrics[view][str(s)] = {
                "episodes": int(take.sum()),
                "per_cycle": per_cycle,
                "converged": int(stop[take].sum()),
                "capped_with_last_sweep_change": int((~stop[take]).sum()),
                "sweep_histogram": np.bincount(ns[take], minlength=7).tolist(),
                "same_first_terminal_cue": int(
                    (codes[f"ph_one_{view}"][take] == codes[f"ph_full_{view}"][take])
                    .all(axis=(1, 2))
                    .sum()
                ),
                "group_evaluations": int(ns[take].astype(np.int64).sum() * nfree),
            }
    require(
        mask.shape == (384,)
        and sha(dest / "arms.npz") == prediction_sha
        and sha(shared / "receipt.json") == expected_receipt,
        "Output or upstream receipt changed",
    )
    for name in ("decoder.npy", "acquisition.npz", "observations.npz", "evaluator.npz"):
        require(
            sha(shared / name) == receipt["artifacts"][name]["sha256"],
            "Shared artifact changed during read",
        )
    return {
        "root": root,
        "phase": phase,
        "scores": scores,
        "full_vs_one": settling,
        "loop_metrics": loop_metrics,
        "arm_order": list(codes),
        "shared_receipt_sha256": expected_receipt,
        "upstream_array_hashes": receipt["array_hashes"],
        "weight_content_sha256": whash,
        "decoder_content_sha256": dhash,
        "decoded_shapes": [384, 2, 16],
        "arm_file_sha256": prediction_sha,
        "W_bytes": W.nbytes,
        "decoder_bytes": D.nbytes,
        "counts": count.tolist(),
        "count_order": COUNTS,
    }


def encode_many(codes):
    return (codes.argmax(axis=-1) + 1).astype(np.uint8) * codes.any(axis=-1)


def load_json(path):
    import json

    return json.loads(path.read_text())


def sha(path):
    import hashlib

    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def content_hash(a):
    import hashlib

    return hashlib.sha256(a.tobytes(order="C")).hexdigest()


def write_json(path, value):
    import json

    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


COUNTS = [
    "W_build_attempts",
    "trajectories",
    "two_context_receiver_matmuls",
    "free_group_evaluations",
]
THREAD_ENV = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)


def main():
    import argparse
    import hashlib
    import json
    import os
    import subprocess
    import sys
    import time
    from pathlib import Path

    import torch

    from soam import cue_assist_common

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--release", type=Path, required=True)
    rel = p.parse_args().release
    r = load_json(rel)
    root_path = Path(__file__).resolve().parents[1]
    phase = r["phase"]
    n = 1 if phase == "fixture" else 4
    require(
        r["campaign"] == "SOAM-127"
        and r["track"] == "A"
        and phase in ("fixture", "science")
        and r["approved"] is True
        and len(r["roots"]) == len(set(r["roots"])) == n == r["build_cap"],
        "Wrong reservation",
    )
    require(
        Path.cwd().resolve() == root_path == Path(r["worktree"]).resolve()
        and os.environ.get("PYTHONPATH") == str(root_path)
        and Path(sys.executable).absolute() == Path(r["python"]).absolute()
        and all(os.environ.get(k) == "1" for k in THREAD_ENV),
        "Wrong worktree, interpreter, or thread settings",
    )
    hashes = r["source_hashes"]
    module = Path(__file__).resolve()
    common_module = Path(cue_assist_common.__file__).resolve()
    required = {
        str(module.relative_to(root_path)),
        str(common_module.relative_to(root_path)),
        "docs/SYMMETRIC_CUE_ASSIST.md",
        "reports/cue-assist-a/execution.md",
    }
    require(required <= hashes.keys(), "Missing scientific source")
    for name, expected in hashes.items():
        path = (root_path / name).resolve()
        require(
            path.is_relative_to(root_path) and sha(path) == expected, f"Source mismatch: {name}"
        )
    fp = hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    require(fp == r["source_fingerprint"], "Source roster mismatch")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    require(commit == r["generating_commit"], "Generating commit mismatch")
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *hashes], check=True)
    for name, m in tuple(sys.modules.items()):
        if name == "soam" or name.startswith("soam."):
            path = Path(m.__file__).resolve()
            require(
                path.is_relative_to(root_path) and path.relative_to(root_path).as_posix() in hashes,
                f"Unregistered imported source {name}",
            )
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    base = Path(r["shared_dir"])
    dest = Path(r["output_dir"])
    require(
        base.is_absolute()
        and base.resolve() == base
        and dest.is_absolute()
        and dest.resolve() == dest
        and dest != base
        and not dest.is_relative_to(base)
        and not base.is_relative_to(dest),
        "Incorrect input or output paths",
    )
    dest.mkdir(parents=True, exist_ok=False)
    receipt = {
        "job_id": r["job_id"],
        "status": "started",
        "phase": phase,
        "source_fingerprint": fp,
        "generating_commit": commit,
        "release_sha256": sha(rel),
        "roots": r["roots"],
        "count_order": COUNTS,
        "threads": 1,
        "interop": 1,
        "numpy": np.__version__,
        "torch": str(torch.__version__),
        "python": sys.version,
        "source_hashes": hashes,
        "shared_dir": str(base),
        "output_dir": str(dest),
        "banks": {},
    }
    write_json(dest / "attempt.json", receipt)
    cpu0, w0 = time.process_time(), time.monotonic()

    def guard():
        import resource

        b = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            b *= 1024
        size = sum(f.stat().st_size for f in dest.rglob("*") if f.is_file())
        require(
            time.process_time() - cpu0 <= r["cpu_seconds"]
            and time.monotonic() - w0 <= r["wall_seconds"]
            and b <= r["memory_bytes"]
            and size + 65536 <= r["artifact_bytes"],
            "Internal resource stop",
        )

    try:
        for root in r["roots"]:
            guard()
            folder = dest / str(root)
            folder.mkdir()
            count = np.lib.format.open_memmap(
                folder / "counts.npy", mode="w+", dtype=np.int64, shape=(4,)
            )
            count[:] = 0
            try:
                outcome = run_bank(
                    base / str(root),
                    folder,
                    r["shared_receipts"][str(root)],
                    root,
                    phase,
                    count,
                    guard,
                )
                write_json(folder / "result.json", outcome)
            finally:
                count.flush()
                receipt["banks"][str(root)] = count.tolist()
            write_json(dest / "attempt.json", receipt)
        guard()
        receipt["status"] = "complete"
    except BaseException as exc:
        receipt.update(status="stopped", error=repr(exc))
        raise
    finally:
        receipt.update(cpu_seconds=time.process_time() - cpu0, wall_seconds=time.monotonic() - w0)
        receipt["files"] = {
            str(f.relative_to(dest)): {"bytes": f.stat().st_size, "sha256": sha(f)}
            for f in sorted(dest.rglob("*"))
            if f.is_file() and f != dest / "attempt.json"
        }
        write_json(dest / "attempt.json", receipt)


if __name__ == "__main__":
    main()
