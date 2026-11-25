"""Final-round, fixed-support SDM decoder experiment. Only run through a central release."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from .data import array_digest
from .sdm import THREADS, digest, now, rss_bytes, threshold, tie_average

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports/associative-information-r2-a"
MANIFEST = ROOT / "reports/associative-information-a/archive-manifest.json"
MANIFEST_SHA = "2ccf969fb66a8c5066277d2a231fef074bdf383d42c598f40843f80ff74fc9ae"
R1_FP = "bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e"
JOBS = {
    "check": ("AI2-A-CHECK", 5, 10, 512 << 20, 1 << 20),
    "weight": ("AI2-A-WEIGHT", 30, 60, 1024 << 20, 4 << 20),
}
ROOTS = tuple(range(251125101, 251125105))
LEVELS = (1, 5, 11, 15)
LAWS = ("flat", "linear", "square")
N = 2048
TEST = "tests/test_associative_information_read_weight_a.py::test_registered_fixed_support_checks"


def need(value, message):
    if not value:
        raise ValueError(message)


def read_json(p):
    return json.loads(p.read_text())


def save_json(p, value):
    temp = p.with_suffix(".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temp.replace(p)


def checked_release(r, phase):
    job, cpu, wall, memory, artifact = JOBS[phase]
    exact = {
        "campaign": "SOAM-122",
        "track": "A",
        "phase": phase,
        "job_id": job,
        "protocol_version": 2,
        "approved_allocation": "AI-72-2026-11-25",
        "numerical_release": True,
        "fits": 0,
        "cpu_seconds": cpu,
        "wall_seconds": wall,
        "memory_bytes": memory,
        "artifact_bytes": artifact,
    }
    need(
        all(r.get(k) == v for k, v in exact.items()) and r["numerical_release"] is True,
        "Wrong or absent central numerical release",
    )
    need(
        ROOT == Path(r["expected_worktree"]).resolve() == Path.cwd().resolve()
        and os.environ.get("PYTHONPATH") == str(ROOT)
        and all(os.environ.get(k) == "1" for k in THREADS)
        and Path(sys.executable).absolute() == Path(r["expected_python"]).absolute(),
        "Environment outside released contract",
    )
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    hashes = r["source_hashes"]
    inventory = read_json(REPORT / "execution-v2.json")
    need(set(inventory["source_paths"]) <= set(hashes), "Incomplete frozen source roster")
    for k, v in hashes.items():
        path = (ROOT / k).resolve()
        need(path.is_relative_to(ROOT) and digest(path) == v, f"Unverified source {k}")
    fp = hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    need(r["source_fingerprint"] == fp, "Source fingerprint mismatch")
    subprocess.run(
        ["git", "diff", "--exit-code", "HEAD", "--", *hashes], check=True, stdout=subprocess.DEVNULL
    )
    subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", *hashes], check=True, stdout=subprocess.DEVNULL
    )
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    need(commit == r["generating_commit"], "Unreleased generating checkout")
    modules = {}
    for name, m in tuple(sys.modules.items()):
        if name == "soam" or name.startswith("soam."):
            path = Path(m.__file__).resolve()
            key = path.relative_to(ROOT).as_posix()
            base = name.replace(".", "/")
            need(
                key in hashes and key in (base + ".py", base + "/__init__.py"),
                f"Foreign import {name}",
            )
            modules[name] = str(path)
    return {
        "source_fingerprint": fp,
        "source_hashes": hashes,
        "module_files": modules,
        "entry_file": str(Path(__file__).resolve()),
        "python": sys.executable,
        "python_version": sys.version,
        "numpy": np.__version__,
        "torch": str(torch.__version__),
        "threads": torch.get_num_threads(),
        "interop": torch.get_num_interop_threads(),
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "commit": commit,
    }


def decode(planes, locations):
    need(
        planes.dtype == np.uint8 and planes.shape == (3, (locations + 7) // 8),
        "Unexpected code planes",
    )
    bits = np.unpackbits(planes, axis=-1, count=locations, bitorder="little")
    code = bits[0] + 2 * bits[1] + 4 * bits[2]
    need(np.all(code <= 4), "Malformed location code")
    return np.array((0, *LEVELS), dtype=np.int64)[code]


def shell_votes(weights, counters):
    """Read-only integer sums. Caller validates the counter matrix once per bank."""
    need(counters.dtype == np.int64, "Require wide counter accumulator")
    shell = np.stack([counters[weights == t].sum(axis=0, dtype=np.int64) for t in LEVELS])
    levels = np.asarray(LEVELS, dtype=np.int64)
    votes = np.stack((shell.sum(axis=0), levels @ shell, (levels**2) @ shell))
    need(np.max(np.abs(votes)) <= 7_372_800, "Out-of-bound raw vote")
    return shell, votes


def qualification(clean, exact, errors, worst):
    return clean == 32 and exact >= 1946 and errors <= 327 and worst >= 58


def read_checked(path, manifest, raw):
    rel = path.relative_to(raw).as_posix()
    entry = manifest[rel]
    need(
        path.is_relative_to(raw)
        and path.resolve() == path
        and path.stat().st_size == entry["bytes"]
        and digest(path) == entry["sha256"],
        f"Unverified raw input {rel}",
    )
    return path


def arrays(path, names):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in names}


def load_cell(raw, manifest, bank_index, method):
    root = ROOTS[bank_index]
    d = raw / f"AI1-A-C{bank_index + 1:02}-M32-{method}"
    paths = {
        n: read_checked(d / n, manifest, raw)
        for n in (
            ["attempt.json", "result.json", "screen.npz", "clean.npz"]
            + (["state.npz"] if method == "SDM" else [])
        )
    }
    attempt, result = (read_json(paths[n]) for n in ("attempt.json", "result.json"))
    need(
        attempt["source"] == R1_FP
        and attempt["status"] == "complete"
        and result["no_write"]
        and attempt["row"] == result["row"]
        and result["row"]["root"] == root
        and result["row"]["method"] == method.lower()
        and result["row"]["load"] == 32
        and result["row"]["id"] == d.name,
        "Incorrect first-round cell",
    )
    base = ["prediction", "payload", "x", "id", "mask_id"]
    parts = {}
    for split in ("screen", "clean"):
        names = base + (
            ["active_rows", "vote_mass", "raw_votes", "tie_coins", "weight_code_planes"]
            if method == "SDM" and split == "screen"
            else []
        )
        v = arrays(paths[split + ".npz"], names)
        n = N if split == "screen" else 32
        for k in ("prediction", "payload", "x"):
            need(v[k].dtype == np.int8 and v[k].shape == (n, 16), f"Unexpected {split} {k}")
        need(
            v["id"].dtype == v["mask_id"].dtype == np.int64
            and v["id"].shape == v["mask_id"].shape == (n,)
            and np.array_equal(v["id"], np.repeat(np.arange(32), n // 32)),
            "Target ordering",
        )
        info = result["sets"][split]
        for field, key in (
            ("x", "x"),
            ("payload", "y"),
            ("id", "identity"),
            ("mask_id", "mask_ids"),
        ):
            val = v[field].astype(np.float64) if field in ("x", "payload") else v[field]
            need(array_digest(val) == info["source_arrays"][key], f"Source digest {split}/{key}")
        need(
            info["scores_file"] == attempt["artifacts"][split + ".npz"]
            and array_digest(v["prediction"].astype(float)) == info["prediction_digest"],
            "Sealed score identity",
        )
        parts[split] = v
    if method == "SDM":
        st = arrays(paths["state.npz"], ["addresses", "counters"])
        need(
            st["counters"].dtype == np.int8
            and st["counters"].shape == (1024, 16)
            and int(st["counters"].min()) >= -32
            and int(st["counters"].max()) <= 32
            and array_digest(st["counters"].astype(float)) == result["fitted_state"]["counters"]
            and array_digest(st["addresses"]) == result["fitted_state"]["addresses"],
            "State identity",
        )
        parts["counters"] = st["counters"].astype(np.int64)
        parts["state_path"] = paths["state.npz"]
    return result, parts


def produce(screen, counters, count, limits):
    need(
        screen["weight_code_planes"].shape == (N, 3, 128)
        and screen["raw_votes"].shape == (N, 16)
        and screen["raw_votes"].dtype == np.int32
        and screen["tie_coins"].shape == (N, 16)
        and screen["tie_coins"].dtype == np.int8
        and np.all(np.abs(screen["tie_coins"]) == 1)
        and screen["active_rows"].shape == screen["vote_mass"].shape == (N,),
        "Malformed SDM query arrays",
    )
    shell = np.empty((N, 4, 16), dtype=np.int32)
    alt_votes = np.empty((2, N, 16), dtype=np.int32)
    alt_signs = np.empty((2, N, 16), dtype=np.int8)
    for j in range(N):
        if j % 64 == 0:
            limits()
        need(count[0] < 8192, "Query budget exhausted")
        count[:] += (1, 4, 1, 2)
        w = decode(screen["weight_code_planes"][j], 1024)
        need(
            np.count_nonzero(w) == screen["active_rows"][j] and w.sum() == screen["vote_mass"][j],
            "Membership or mass mismatch",
        )
        s, votes = shell_votes(w, counters)
        pred = threshold(votes, screen["tie_coins"][j]).astype(np.int8)
        need(
            np.array_equal(votes[1], screen["raw_votes"][j])
            and np.array_equal(pred[1], screen["prediction"][j]),
            "Linear replay mismatch",
        )
        shell[j], alt_votes[:, j], alt_signs[:, j] = s, votes[[0, 2]], pred[[0, 2]]
    return shell, alt_votes, alt_signs


def numbers(a):
    return np.asarray(a, dtype=np.int64).tolist()


def compare(p, old, v, baseline_v, truth):
    right, before = p == truth, old == truth
    hit, was = right.all(1), before.all(1)
    fixed, lost = hit & ~was, was & ~hit
    pkey = lambda x: numbers(x.reshape(32, 64).sum(1))
    bt = (baseline_v == 0).astype(np.uint8) * 2 + (v == 0)
    ties = {}
    for n, name in enumerate(("neither_tied", "created", "resolved", "both_tied")):
        z = bt == n
        ties[name] = {
            "bits": int(z.sum()),
            "repaired": int((z & right & ~before).sum()),
            "lost": int((z & ~right & before).sum()),
        }
    return {
        "opportunities": int((~was).sum()),
        "repaired": int(fixed.sum()),
        "lost": int(lost.sum()),
        "both_wrong": int((~hit & ~was).sum()),
        "both_correct": int((hit & was).sum()),
        "net": int(fixed.sum() - lost.sum()),
        "per_key_repairs": pkey(fixed),
        "per_key_losses": pkey(lost),
        "per_key_opportunities": pkey(~was),
        "per_key_both_wrong": pkey(~hit & ~was),
        "per_key_both_correct": pkey(hit & was),
        "tie_status_bits": ties,
    }


def shell_effects(shell, screen, squarev, squarep, worst):
    truth = screen["payload"]
    base_v, base_p = screen["raw_votes"], screen["prediction"]
    groups = {"all": np.ones(N, dtype=bool), "prior_worst": np.isin(screen["id"], worst)}
    levels = np.array(LEVELS, dtype=np.int64)
    effects = {}
    tie_group = 2 * (base_v == 0).astype(np.int8) + (squarev == 0)
    signed_shell = shell.astype(np.int64) * truth[:, None, :]
    for name, subset in groups.items():
        cells = {}
        for t, label in enumerate(("neither_tied", "created", "resolved", "both_tied")):
            for action, mask in (
                ("repair", (squarep == truth) & (base_p != truth)),
                ("loss", (squarep != truth) & (base_p == truth)),
            ):
                sel = mask & subset[:, None] & (tie_group == t)
                totals = (signed_shell * sel[:, None, :]).sum(axis=(0, 2), dtype=np.int64)
                cells[f"{label}_{action}"] = {
                    "coordinates": int(sel.sum()),
                    "linear_by_level": numbers(levels * totals),
                    "square_by_level": numbers(levels**2 * totals),
                }
        effects[name] = cells
    return effects


def masked_scores(pred, votes, truth, clean):
    bad = pred != truth
    per_key = (~bad.any(1)).reshape(32, 64).sum(1)
    exact, errors, worst = int(per_key.sum()), int(bad.sum()), int(per_key.min())
    te, tb = tie_average(votes, truth)
    return {
        "clean_exact": clean,
        "exact": exact,
        "bit_errors": errors,
        "ber": errors / (16 * N),
        "worst": worst,
        "per_key": numbers(per_key),
        "per_key_bit_errors": numbers(bad.reshape(32, 64, 16).sum(axis=(1, 2))),
        "per_bit_errors": numbers(bad.sum(axis=0)),
        "below_58": numbers(np.flatnonzero(per_key < 58)),
        "expected_exact": float(te.mean()),
        "expected_ber": float(tb.sum() / (16 * N)),
        "ties": int((votes == 0).sum()),
        "qualified": qualification(clean, exact, errors, worst),
    }


def summarize(p, shell, sdm, table, original):
    sc = sdm["screen"]
    c = int((sdm["clean"]["prediction"] == sdm["clean"]["payload"]).all(1).sum())
    table_clean = int((table["clean"]["prediction"] == table["clean"]["payload"]).all(1).sum())
    table_masked = int((table["screen"]["prediction"] == table["screen"]["payload"]).all(1).sum())
    need(c == table_clean == 32 and table_masked == N, "Unverified original clean/table control")
    with np.load(p, allow_pickle=False) as z:
        flat, sq = z["votes"]
        fp, sp = z["signs"]
    vs = {"linear": sc["raw_votes"], "square": sq, "flat": flat}
    ps = {"linear": sc["prediction"], "square": sp, "flat": fp}
    truth = sc["payload"]
    scores = {k: masked_scores(ps[k], vs[k], truth, c) for k in LAWS}
    orig = original["sets"]["screen"]["scores"]
    need(
        scores["linear"]["per_key"] == orig["per_key_exact_hits"]
        and scores["linear"]["bit_errors"] == orig["bit_errors"],
        "Sealed linear scoring mismatch",
    )
    all_pairs = {}
    for a, b in (("square", "linear"), ("square", "flat"), ("linear", "flat")):
        all_pairs[a + "-" + b] = compare(ps[a], ps[b], vs[a], vs[b], truth)
    base, cand = scores["linear"], scores["square"]
    worst = [i for i, v in enumerate(base["per_key"]) if v == base["worst"]]
    deltas = np.asarray(cand["per_key"]) - base["per_key"]
    d1, d2 = all_pairs["square-linear"]["net"], all_pairs["square-flat"]["net"]
    guards = {
        "positive_net": d1 > 0,
        "ber_no_higher": cand["bit_errors"] <= base["bit_errors"],
        "worst_delta": int(deltas.min()),
        "no_key_loses_more_than_two": bool(deltas.min() >= -2),
        "expected_exact_higher": cand["expected_exact"] > base["expected_exact"],
        "same_root_41_both": d1 >= 41 and d2 >= 41,
    }
    return {
        "scores": scores,
        "pairs": all_pairs,
        "guards": guards,
        "prior_worst": worst,
        "prior_below_58": base["below_58"],
        "signed_shell_effects": shell_effects(shell, sc, sq, sp, worst),
        "table": {"clean": table_clean, "masked": table_masked, "worst": 64, "bit_errors": 0},
        "original_source_arrays": original["sets"]["screen"]["source_arrays"],
        "state": original["fitted_state"],
        "counter_coordinates_accessed_once": int(sc["active_rows"].sum()) * 16,
        "serviced_rows_min_mean_max": [
            int(sc["active_rows"].min()),
            float(sc["active_rows"].mean()),
            int(sc["active_rows"].max()),
        ],
    }


def experiment(raw, dest, limits, count):
    need(digest(MANIFEST) == MANIFEST_SHA, "Unverified original archive manifest")
    manifest = read_json(MANIFEST)["files"]
    cache = []
    for i, root in enumerate(ROOTS):
        limits()
        original, sdm = load_cell(raw, manifest, i, "SDM")
        _, table = load_cell(raw, manifest, i, "TABLE")
        for split in ("clean", "screen"):
            for k in ("id", "mask_id", "x", "payload"):
                need(
                    np.array_equal(sdm[split][k], table[split][k]),
                    "Different paired query identities",
                )
        shell, votes, signs = produce(sdm["screen"], sdm["counters"], count, limits)
        p = dest / f"{root}.npz"
        np.savez_compressed(p, votes=votes, signs=signs)
        limits()
        cache.append((root, p, shell, sdm, table, original))
    need(count.tolist() == [8192, 32768, 8192, 16384], "Incomplete equation inventory")
    results = {}
    for root, p, shell, sdm, table, original in cache:
        limits()
        results[str(root)] = summarize(p, shell, sdm, table, original)
        read_checked(sdm["state_path"], manifest, raw)
        need(
            array_digest(sdm["counters"].astype(float)) == original["fitted_state"]["counters"],
            "In-memory counter mutation",
        )
    guards = [b["guards"] for b in results.values()]
    passes = sum(g["same_root_41_both"] for g in guards)
    all_root = all(
        all(
            g[t]
            for t in (
                "positive_net",
                "ber_no_higher",
                "no_key_loses_more_than_two",
                "expected_exact_higher",
            )
        )
        for g in guards
    )
    return {
        "banks": results,
        "mechanism": all_root and passes >= 3,
        "same_root_margin_passes": passes,
        "usability": sum(b["scores"]["square"]["qualified"] for b in results.values()) >= 3,
        "raw_order": ["flat", "square"],
        "levels": list(LEVELS),
        "r1_manifest_sha256": MANIFEST_SHA,
        "r1_source": R1_FP,
    }


def run(phase, release_path):
    start_cpu, start_wall = time.process_time(), time.monotonic()
    r = read_json(release_path)
    source = checked_release(r, phase)
    custpath = ROOT / "reports/associative-information-campaign/archive-custody.json"
    raw = Path(read_json(custpath)["tracks"]["A"]["canonical_path"])
    need(
        raw.is_absolute() and raw.resolve() == raw and raw.name == "A",
        "Noncanonical input location",
    )
    base = raw.parent / "R2-A"
    dest = base / r["job_id"]
    need(base.resolve() == base, "Noncanonical output location")
    if phase == "weight":
        previous = read_json(base / JOBS["check"][0] / "attempt.json")
        need(
            previous["status"] == "complete"
            and previous["fits"] == 0
            and previous["job_id"] == JOBS["check"][0]
            and previous.get("pytest_count") == 1
            and previous["source"]["source_fingerprint"] == source["source_fingerprint"]
            and previous["source"]["source_hashes"] == source["source_hashes"],
            "Constructed check was not verified",
        )
    dest.mkdir(parents=True, exist_ok=False)
    receipt = {
        "job_id": r["job_id"],
        "status": "started",
        "fits": 0,
        "release_sha256": digest(release_path),
        "source": source,
        "command": sys.argv,
        "started": now(),
        "raw_path": str(raw),
        "output_path": str(dest),
    }
    save_json(dest / "attempt.json", receipt)
    count = None

    def limits():
        rss = rss_bytes()
        size = sum(p.stat().st_size for p in dest.iterdir() if p.is_file())
        need(
            time.process_time() - start_cpu <= r["cpu_seconds"]
            and time.monotonic() - start_wall <= r["wall_seconds"]
            and rss <= r["memory_bytes"]
            and size + 65536 <= r["artifact_bytes"],
            "Per-job budget exceeded",
        )

    try:
        limits()
        if phase == "check":
            import pytest

            class Collected:
                def pytest_collection_finish(self, session):
                    need([x.nodeid for x in session.items] == [TEST], "Unexpected test inventory")

                def pytest_runtest_logreport(self, report):
                    if report.when == "call" and report.passed:
                        receipt["pytest_count"] = receipt.get("pytest_count", 0) + 1

            need(
                pytest.main(["-q", "-p", "no:cacheprovider", TEST], plugins=[Collected()]) == 0
                and receipt.get("pytest_count") == 1,
                "Registered test failed",
            )
        else:
            count = np.lib.format.open_memmap(
                dest / "counts.npy", mode="w+", dtype=np.int64, shape=(4,)
            )
            count[:] = 0
            receipt["operation_order"] = [
                "queries",
                "shell_vectors",
                "linear_replays",
                "alternative_read_vectors",
            ]
            save_json(dest / "attempt.json", receipt)
            result = experiment(raw, dest, limits, count)
            save_json(dest / "outcomes.json", result)
        limits()
        receipt["status"] = "complete"
    except BaseException as exc:
        receipt.update(status="stopped", error=repr(exc))
        raise
    finally:
        if count is not None:
            count.flush()
            receipt["counts"] = count.tolist()
        receipt["artifacts"] = {
            p.name: {"bytes": p.stat().st_size, "sha256": digest(p)}
            for p in sorted(dest.iterdir())
            if p.is_file() and p.name != "attempt.json"
        }
        receipt.update(
            ended=now(),
            cpu_seconds=time.process_time() - start_cpu,
            wall_seconds=time.monotonic() - start_wall,
            process_highwater=rss_bytes(),
        )
        # Atomic replacement briefly keeps the old receipt and the complete new file.
        prior_bytes = sum(p.stat().st_size for p in dest.iterdir() if p.is_file())
        final_bytes = len(
            (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        )
        need(
            prior_bytes + final_bytes <= r["artifact_bytes"],
            "Final receipt exceeds artifact reservation",
        )
        save_json(dest / "attempt.json", receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=JOBS)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    run(args.phase, args.release)
