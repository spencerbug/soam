"""SOAM-123 explicit Hamming-radius SDM and pair-table references. One finite released phase."""

import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

from soam.capacity.runner import digest, dump, now, rss_bytes

from .data import array_digest, make_bank, records, score_payload, seed

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports/associative-information-a/archive"
CENTRAL = ROOT / "reports/associative-information-campaign/initial-inventory.json"
THREADS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
SOURCE_DOMAIN = "SOAM-122"


def readjson(p):
    return json.loads(p.read_text())


def validate_custody(release, phase):
    if (
        release["campaign"] != SOURCE_DOMAIN
        or release["protocol_version"] != 1
        or release["numerical_release"] is not True
        or not release["approved_allocation"]
        or release["track"] != "A"
        or release["phase"] != phase
    ):
        raise ValueError("Wrong phase/allocation/track in release")
    if (
        Path.cwd().resolve() != ROOT
        or Path(release["expected_worktree"]).resolve() != ROOT
        or os.environ.get("PYTHONPATH") != str(ROOT)
    ):
        raise ValueError("Isolated worktree/cwd/PYTHONPATH required")
    if Path(sys.executable).absolute() != Path(release["expected_python"]).absolute():
        raise ValueError("Wrong registered interpreter")
    if any(os.environ.get(k) != "1" for k in THREADS):
        raise ValueError("One thread required before interpreter starts")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    hashes = release["source_hashes"]
    required = {
        str(CENTRAL.relative_to(ROOT)),
        str(Path(__file__).resolve().relative_to(ROOT)),
        "docs/ASSOCIATIVE_INFORMATION_CAMPAIGN.md",
        "tests/test_associative_information_a.py",
    }
    if not required <= hashes.keys():
        raise ValueError("Source roster omits a required method, corpus or central contract")
    for s, sha in hashes.items():
        p = (ROOT / s).resolve()
        if not p.is_relative_to(ROOT) or digest(p) != sha:
            raise ValueError(f"Source mismatch: {s}")
    fp = hashlib.sha256(
        json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if fp != release["source_fingerprint"]:
        raise ValueError("Incorrect source fingerprint")
    imported = {}
    import subprocess

    subprocess.run(
        ["git", "diff", "--exit-code", "HEAD", "--", *hashes],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", *hashes],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    for name, mod in tuple(sys.modules.items()):
        if name == "soam" or name.startswith("soam."):
            p = Path(mod.__file__).resolve()
            rel = p.relative_to(ROOT).as_posix()
            expected = name.replace(".", "/")
            if rel not in hashes or rel not in (expected + ".py", expected + "/__init__.py"):
                raise ValueError(f"Unregistered import: {name} {p}")
            imported[name] = str(p)
    return {
        "source_fingerprint": fp,
        "source_hashes": hashes,
        "module_files": imported,
        "cwd": str(ROOT),
        "python": sys.executable,
        "python_version": sys.version,
        "numpy": np.__version__,
        "torch": str(torch.__version__),
        "threads": torch.get_num_threads(),
        "interop": torch.get_num_interop_threads(),
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
    }


def packed(signs):
    return np.packbits(np.asarray(signs) > 0, axis=-1, bitorder="little")


def signs(p, bits):
    return 2 * np.unpackbits(p, axis=-1, count=bits, bitorder="little").astype(np.float64) - 1


def distance(addresses, q, visible):
    # All 1,024 rows are scanned, even if none eventually contributes to the read.
    return np.bitwise_count((addresses ^ q) & visible).sum(axis=-1)


def weights(addresses, q, r):
    visible = packed(q != 0)
    d = distance(addresses, packed(q), visible)
    if np.all(q != 0):
        return (d <= r).astype(np.uint8)
    if r != 3 or len(q) != 16 or np.count_nonzero(q == 0) != 4:
        raise ValueError("Only the frozen four-erasure adapter is defined")
    # For d=0,1,2,3 these count respectively 15,11,5,1 compatible completions.
    return np.array([15, 11, 5, 1] + [0] * 9, dtype=np.uint8)[d]


def read_votes(counters, w):
    pos = w > 0
    return w[pos].astype(np.float64) @ counters[pos]


def threshold(votes, coins):
    return np.where(votes > 0, 1.0, np.where(votes < 0, -1.0, coins))


def tie_average(votes, y):
    ties = votes == 0
    errors = (~ties) & ((votes > 0) != (y > 0))
    return np.where(errors.any(axis=1), 0.0, np.exp2(-ties.sum(1).astype(float))), errors.sum(
        1
    ) + 0.5 * ties.sum(1)


def coin(root, t, mask, d, native):
    parts = (root, "native-tie", int(t)) if native else (root, "sdm-tie", int(t), int(mask))
    return (2 * np.random.default_rng(seed(*parts)).integers(0, 2, size=d) - 1).astype(np.float64)


def explicit_read(table_keys, table_values, x):
    matches = np.flatnonzero(distance(table_keys, packed(x), packed(x != 0)) == 0)
    if len(matches) != 1:
        raise RuntimeError(f"Expected one matching stored record, found {len(matches)}")
    return signs(table_values[matches[0]], 16)


def qualified(clean, erased):
    return (
        clean["exact_hits"] == clean["queries"]
        and erased["exact_hits"] * 100 >= 95 * erased["queries"]
        and erased["bit_errors"] * 100 <= 16 * erased["queries"]
        and min(erased["per_key_exact_hits"]) >= 58
    )


def native_inputs(root, m):
    words = 2 * np.random.default_rng(seed(root, "native-words")).integers(0, 2, size=(m, 128)) - 1
    addrs = (
        2 * np.random.default_rng(seed(root, "native-addresses")).integers(0, 2, size=(1024, 128))
        - 1
    )
    return words.astype(np.float64), packed(addrs)


def scores_native(pred, y):
    err = pred != y
    return {
        "queries": len(y),
        "exact_hits": int((~err.any(1)).sum()),
        "bit_errors": int(err.sum()),
        "ber": float(err.mean()),
    }


def dump_npz(p, **arrays):
    # Casts/packing are explicit at call sites. Do not omit zeros/ties.
    np.savez_compressed(p, **arrays)
    return digest(p)


def hashes(d):
    return {k: array_digest(v) for k, v in d.items()}


def cell(row, dest, track, check, progress):
    root, m = row["root"], row["load"]
    native = row["method"] == "native_sdm"
    table = row["method"] == "table"
    if not native and not table and row["method"] != "sdm":
        raise ValueError(row)
    t0, w0 = time.process_time(), time.monotonic()
    if native:
        keys, addresses = native_inputs(root, m)
        y = keys.copy()
        provenance = {
            "keys": array_digest(keys),
            "payloads": array_digest(y),
            "addresses": array_digest(addresses),
        }
        query_sets = [("native", keys, y, np.arange(m), np.full(m, -1))]
    else:
        full, payload = make_bank(root)
        key_t, val_t = full[:m], payload[:m]
        keys, y = key_t.numpy(), val_t.numpy()
        provenance = {
            "full_keys": array_digest(full),
            "full_payloads": array_digest(payload),
            "keys": array_digest(keys),
            "payloads": array_digest(y),
            "splits": {},
        }
        query_sets = []
        for split in ("clean", "train", "validation", "screen"):
            rec = records(key_t, val_t, root, split)
            provenance["splits"][split] = hashes(rec)
            if split in ("clean", "screen"):
                query_sets.append(
                    (split, *(rec[k].numpy() for k in ("x", "y", "identity", "mask_ids")))
                )
        addresses = None
        if not table:
            binary = np.random.default_rng(seed(root, "bridge-addresses")).integers(
                0, 2, size=(1024, 16)
            )
            addresses = packed(binary)
            provenance["addresses"] = array_digest(addresses)
    d = keys.shape[1]
    radius = row.get("radius", 3)
    if table:
        k_store = np.empty((m, 2), np.uint8)
        v_store = np.empty((m, 2), np.uint8)
    else:
        counters = np.zeros((1024, d), np.float64)
        writes = np.zeros((m, 1024), np.uint8)

    def persistent():
        return hashes(
            {"keys": k_store, "payloads": v_store}
            if table
            else {"addresses": addresses, "counters": counters}
        )

    limits = track["caps"]
    for i, (k, v) in enumerate(zip(keys, y, strict=True)):
        check()
        progress("pair_writes", limits["pair_writes"])
        if table:
            k_store[i] = packed(k)
            v_store[i] = packed(v)
        else:
            writes[i] = weights(addresses, k, radius)
            counters[writes[i].astype(bool)] += v
    store = persistent()
    state = (
        {"keys": k_store, "payloads": v_store}
        if table
        else {
            "addresses": addresses,
            "counters": counters.astype(np.int8),
            "write_selectors_packed": np.packbits(writes, axis=1, bitorder="little"),
        }
    )
    state_file = dump_npz(dest / "state.npz", **state)
    result = {
        "row": row,
        "data": provenance,
        "fitted_state": store,
        "state_file": state_file,
        "base_bytes": int(
            k_store.nbytes + v_store.nbytes if table else addresses.nbytes + counters.nbytes
        ),
        "min_counter": None if table else float(counters.min()),
        "max_counter": None if table else float(counters.max()),
        "input_bytes": keys.nbytes + y.nbytes,
        "sets": {},
    }
    for label, x, truth, ids, masks in query_sets:
        begin = time.process_time()
        n = len(x)
        pred = np.empty_like(truth)
        if not table:
            qweights = np.empty((n, 1024), np.uint8)
            votes = np.empty_like(truth)
            coinarray = np.empty_like(truth, dtype=np.int8)
        for j, obs in enumerate(x):
            if j % 32 == 0:
                check()
            progress("ordinary_outputs", limits["ordinary_outputs"])
            if table:
                pred[j] = explicit_read(k_store, v_store, obs)
            else:
                qweights[j] = weights(addresses, obs, radius)
                votes[j] = read_votes(counters, qweights[j])
                coinarray[j] = coin(root, ids[j], masks[j], d, native)
                pred[j] = threshold(votes[j], coinarray[j])
        qarrays = {
            "prediction": pred.astype(np.int8),
            "x": x.astype(np.int8),
            "payload": truth.astype(np.int8),
            "id": ids,
            "mask_id": masks,
        }
        stats = scores_native(pred, truth) if native else score_payload(pred, truth, ids)
        info = {
            "scores": stats,
            "source_arrays": hashes({"x": x, "y": truth, "identity": ids, "mask_ids": masks}),
            "prediction_digest": array_digest(pred),
            "actual_reads": n,
        }
        if not table:
            expected_hits, expected_errors = tie_average(votes, truth)
            touched = (qweights > 0).sum(1)
            mass = qweights.sum(1)
            # Exact lossless archive; computation uses uint8 weights and float64 counters.
            # Code index in [0,1,5,11,15], stored as 1 or 3 little-endian binary planes.
            levels = np.array([0, 1, 5, 11, 15], dtype=np.uint8)
            codes = np.searchsorted(levels, qweights).astype(np.uint8)
            planes = 3 if label == "screen" else 1
            packed_weights = np.stack(
                [np.packbits((codes >> j) & 1, axis=1, bitorder="little") for j in range(planes)],
                axis=1,
            )
            qarrays.update(
                raw_votes=votes.astype(np.int32),
                tie_coins=coinarray,
                weight_code_planes=packed_weights,
                active_rows=touched,
                vote_mass=mass,
                tie_average_exact=expected_hits,
                tie_average_errors=expected_errors,
            )
            info.update(
                blank_reads=int((touched == 0).sum()),
                tie_bits=int((votes == 0).sum()),
                tie_average_exact=float(expected_hits.mean()),
                tie_average_ber=float(expected_errors.sum() / (n * d)),
                active_rows_min=int(touched.min()),
                active_rows_mean=float(touched.mean()),
                active_rows_max=int(touched.max()),
                positive_rows_total=int(touched.sum()),
                counter_coordinates_read=int(touched.sum()) * d,
                vote_mass_sum=int(mass.sum()),
                normalized_mean_mass=float(mass.mean()) / (16 if label == "screen" else 1),
                physical_address_tests=1024 * n,
                conceptual_complete_address_tests=1024 * n * (16 if label == "screen" else 1),
                weight_histogram=np.bincount(qweights.ravel(), minlength=16).tolist(),
            )
        else:
            info.update(
                physical_address_tests=n * m,
                visible_bit_comparisons=n * m * (12 if label == "screen" else 16),
            )
        # Seal the actual outcome before truth-indexed diagnostics, with no readback into the model.
        info["scores_file"] = dump_npz(dest / f"{label}.npz", **qarrays)
        if not native:
            if row["phase"] == "bridge":
                progress("cyclic_scored", limits["cyclic_scored"], n)
                info["cyclic_label_null"] = score_payload(pred, y[(ids + 1) % m], ids)
            if not table:
                coeff = np.einsum("qh,mh->qm", qweights, writes, dtype=np.int32)
                if not np.array_equal(coeff.astype(float) @ y, votes):
                    raise ValueError("Bridge attribution disagrees with sealed raw votes")
                signal = coeff[np.arange(n), ids]
                noise = coeff.sum(1) - signal
                signed = votes * truth
                info["attribution_file"] = dump_npz(
                    dest / f"{label}-attribution.npz",
                    overlap=coeff.astype(np.uint16),
                    signal=signal.astype(np.int32),
                    competing_mass=noise.astype(np.int32),
                    bit_margin=signed.astype(np.int32),
                )
                info.update(
                    strictly_dominant=int((signal > noise).sum()),
                    no_target_overlap=int((signal == 0).sum()),
                    dominant_wrong=int(((signal > noise) & (pred != truth).any(1)).sum()),
                )
                if info["dominant_wrong"]:
                    raise ValueError("Dominance certificate contradicted by an incorrect payload")
        else:
            # Independent component-wise Hamming indicators, not the packed selector used to write.
            progress("native_audits", limits["native_audits"])
            # The fixture's own integrity check is charged as fixture algebra.
            explicit = signs(addresses, 128)
            a = np.stack([(explicit != k).sum(1) <= radius for k in keys])
            dense = a.astype(float)
            exact = (dense @ dense.T) @ y
            if not np.array_equal(a, writes) or not np.array_equal(exact, votes):
                raise ValueError("Native literal Hamming/outer product vote audit failed")
            info.update(
                oracle_exact=True,
                oracle_vote_digest=array_digest(exact),
                expected_active=1024 * sum(math.comb(128, j) for j in range(radius + 1)) / 2**128,
            )
        info["cpu_seconds"] = time.process_time() - begin
        result["sets"][label] = info
    if store != persistent():
        raise RuntimeError("Reference read changed persistent state")
    result["no_write"] = True
    result["write_telemetry"] = {
        "pairs": m,
        "blank_writes": None if table else int((writes.sum(1) == 0).sum()),
        "address_tests": 0 if table else m * 1024,
        "selected_counts": None if table else writes.sum(1).tolist(),
        "counter_increments": 0 if table else int(writes.sum()) * d,
        "evaluator_write_selectors_bytes": 0 if table else writes.nbytes,
        "payload_registers_per_location": d if not table else None,
        "counter_dtype": None if table else counters.dtype.str,
        "address_dtype": (k_store if table else addresses).dtype.str,
    }
    if not native:
        c, s = [result["sets"][k]["scores"] for k in ("clean", "screen")]
        result["qualifies"] = qualified(c, s)
        for name in ("clean", "screen"):
            if table and result["sets"][name]["scores"]["bit_errors"]:
                raise RuntimeError("Unambiguous explicit pair-table reference failed")
        result["clean_minus_masked"] = c["exact_recall"] - s["exact_recall"]
        result["blank_writes"] = None if table else int((writes.sum(1) == 0).sum())
        with np.load(dest / "clean.npz", allow_pickle=False) as f:
            clean_hits = (f["prediction"] == f["payload"]).all(1)
        masked_hits = np.asarray(s["per_key_exact_hits"])
        result["storage_access_diagnostics"] = {
            "clean_correct_ids": np.flatnonzero(clean_hits).tolist(),
            "clean_fail_ids": np.flatnonzero(~clean_hits).tolist(),
            "clean_correct_masked_wrong": int((64 - masked_hits[clean_hits]).sum()),
            "clean_wrong_masked_correct": int(masked_hits[~clean_hits].sum()),
            "clean_wrong_masked_wrong": int((64 - masked_hits[~clean_hits]).sum()),
            "clean_correct_masked_correct": int(masked_hits[clean_hits].sum()),
        }

    result.update(
        cpu_seconds=time.process_time() - t0,
        wall_seconds=time.monotonic() - w0,
        peak_rss=rss_bytes(),
    )
    return result


def selected_rows(phase):
    rows = [
        r
        for r in readjson(CENTRAL)["trials"]
        if r["track"] == "A"
        and (r["phase"] == phase or (phase == "bridge" and r["phase"] == "repeat"))
    ]
    counts = {"fixture": 1, "native": 6, "bridge": 25}
    if (
        phase not in counts
        or len(rows) != counts[phase]
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError("Unexpected central A inventory")
    return rows


def caps(row):
    native = row["method"] == "native_sdm"
    n = row["load"]
    return {
        "pair_writes": n,
        "ordinary_outputs": n if native else 65 * n,
        "cyclic_scored": 65 * n if row["phase"] == "bridge" else 0,
        "native_audits": int(native),
    }


def artifact_hashes(p):
    return {
        f.name: digest(f) for f in sorted(p.iterdir()) if f.is_file() and f.name != "attempt.json"
    }


def require_completed(row, fp):
    folder = OUT / row["id"]
    attempt = readjson(folder / "attempt.json")
    if (
        attempt["status"] != "complete"
        or attempt["source"] != fp
        or attempt["row"] != row
        or attempt["artifacts"] != artifact_hashes(folder)
    ):
        raise ValueError(f"Unverified earlier acquisition: {row['id']}")
    return readjson(folder / "result.json")


def verify_repeat(p, original):
    for name in (
        "state.npz",
        "clean.npz",
        "screen.npz",
        "clean-attribution.npz",
        "screen-attribution.npz",
    ):
        with (
            np.load(p / name, allow_pickle=False) as a,
            np.load(original / name, allow_pickle=False) as b,
        ):
            if set(a.files) != set(b.files) or any(
                a[k].dtype != b[k].dtype or not np.array_equal(a[k], b[k]) for k in a.files
            ):
                raise ValueError(f"Exact repeat differed: {name}")
    return True


def native_verdict(results):
    verdict = {}
    for root in sorted({r["row"]["root"] for r in results}):
        rs = {r["row"]["radius"]: r for r in results if r["row"]["root"] == root}
        hits = {str(a): rs[a]["sets"]["native"]["scores"]["exact_hits"] for a in (43, 49, 55)}
        correct = [
            np.load(OUT / rs[r]["row"]["id"] / "native.npz", allow_pickle=False)
            for r in (43, 49, 55)
        ]
        try:
            exact = [(f["prediction"] == f["payload"]).all(1) for f in correct]
            delta = {
                str(r): {
                    "repairs": int((exact[1] & ~v).sum()),
                    "losses": int((~exact[1] & v).sum()),
                }
                for r, v in ((43, exact[0]), (55, exact[2]))
            }
        finally:
            for f in correct:
                f.close()
        center = hits["49"]
        verdict[str(root)] = {
            "hits": hits,
            "center_vs_flanks": delta,
            "qualitative": center > max(hits["43"], hits["55"]),
            "adequate": center >= 51 and center - max(hits["43"], hits["55"]) >= 11,
        }
    if len(verdict) != 2:
        raise ValueError("Missing native roots")
    return verdict


def preflight(result, fixture_bytes, release):
    # A conservative complete-job scaling from one full-width single-query fixture.
    # Usage starts at fixture phase only; external tests/monitor overhead is charged by coordinator.
    remaining_cpu = release.get("remaining_track_cpu_seconds", 810) - result["cpu_seconds"]
    remaining_wall = release.get("remaining_track_wall_seconds", 1620) - result["wall_seconds"]
    remaining_bytes = (
        release.get("remaining_track_artifact_bytes", int(230.4 * 1024**2)) - fixture_bytes
    )
    # Native full-width cells have 101 vs 16 writes/reads and independent dense audit.
    # Common-task CPU includes one select/table read, 16-bit scoring, coefficient summaries and I/O.
    n = 6 * 101
    bridge_and_repeat = 29120 + 2080
    pc = 2 * (
        2 * n * result["cpu_seconds"] / 16
        + 1.5 * bridge_and_repeat * max(0.001, result["cpu_seconds"] / 16)
    )
    pw = 2 * (
        2 * n * result["wall_seconds"] / 16
        + 1.5 * bridge_and_repeat * max(0.001, result["wall_seconds"] / 16)
    )
    # Explicit raw retention bounds in bytes, without claiming byte packing for computation.
    # 16,640 SDM reads: at most 384 bytes of packed weight codes plus raw scored
    # observations, tied bits and per-key overlap certificate. Table reads omit these.
    pb = 2 * (
        6 * max(384 * 1024, fixture_bytes * 7) + 16640 * 800 + 14560 * 80 + 25 * 96 * 1024 + 1024**2
    )
    return {
        "safety_factor": 2,
        "projected_cpu": pc,
        "projected_wall": pw,
        "projected_artifact_bytes": pb,
        "limits_75pct": {
            "cpu": 0.75 * remaining_cpu,
            "wall": 0.75 * remaining_wall,
            "bytes": 0.75 * remaining_bytes,
        },
        "passed_internal": pc <= 0.75 * remaining_cpu
        and pw <= 0.75 * remaining_wall
        and pb <= 0.75 * remaining_bytes,
        "note": "External coordinator additionally applies actual remaining track totals, concurrent memory, release caps and cumulative physical artifact accounting.",
    }


def study(phase, release_path):
    release = readjson(release_path)
    src = validate_custody(release, phase)
    fp = src["source_fingerprint"]
    rows = selected_rows(phase)
    if release["trial_ids"] != [r["id"] for r in rows]:
        raise ValueError("Release does not exactly match central trial order")
    prior_count = {"fixture": 0, "native": 1, "bridge": 7}[phase]
    registered = len(list(OUT.glob("AI1-A-*")))
    if (
        registered != prior_count
        or registered + len(rows) > 32
        or any((OUT / row["id"]).exists() for row in rows)
    ):
        raise ValueError("Existing attempt or mismatched total acquisition boundary")
    if phase != "fixture":
        fixed = require_completed(selected_rows("fixture")[0], fp)
        if not fixed["preflight"]["passed_internal"]:
            raise RuntimeError("Resource preflight failed; stop")
    if phase == "bridge":
        clinical = OUT / "native.json"
        if (
            release.get("native_gate_passed") is not True
            or digest(clinical) != release.get("native_evidence_sha256")
            or readjson(clinical)["passed"] is not True
            or readjson(clinical)["source_fingerprint"] != fp
        ):
            raise ValueError("Verified local native gate and central release required")
        for row in selected_rows("native"):
            r = require_completed(row, fp)
            if (
                readjson(clinical)["cell_results_sha256"][row["id"]]
                != digest(OUT / row["id"] / "result.json")
                or not r["sets"]["native"]["oracle_exact"]
            ):
                raise ValueError("Changed native evidence")
    OUT.mkdir(parents=True, exist_ok=True)
    initial_bytes = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    job = OUT / f"{phase}-session.json"
    with job.open("x") as f:
        json.dump(
            {"status": "reserved", "phase": phase, "source": fp, "trial_ids": release["trial_ids"]},
            f,
        )
    wall, cpu = time.monotonic(), time.process_time()
    session = {
        "phase": phase,
        "status": "running",
        "started": now(),
        "release_sha256": digest(release_path),
        "source": src,
        "rows": [],
        "trial_ids": release["trial_ids"],
        "authorization": release,
    }

    def check():
        if (
            time.monotonic() - wall > release["wall_seconds"]
            or time.process_time() - cpu > release["cpu_seconds"]
            or rss_bytes() > release["memory_bytes"]
        ):
            raise RuntimeError("Scientific resource cap exhausted")

    def save():
        total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
        session.update(
            cpu_seconds=time.process_time() - cpu,
            wall_seconds=time.monotonic() - wall,
            sampled_process_highwater=rss_bytes(),
            archive_bytes=total,
        )
        dump(job, session)
        if total - initial_bytes > release["artifact_bytes"] or total > 32 * 1024**2:
            raise RuntimeError("Reference archive cap exhausted")

    results = []
    try:
        for row in rows:
            check()
            if len(session["rows"]) >= len(release["trial_ids"]):
                raise ValueError("Attempt cap exhausted")
            dest = OUT / row["id"]
            dest.mkdir(exist_ok=False)
            cap = caps(row)
            attempt = {
                "row": row,
                "source": fp,
                "status": "started",
                "started": now(),
                "caps": cap,
                "consumed_fit_attempts": 1,
                "counts": {k: 0 for k in cap},
            }
            path = dest / "attempt.json"
            with path.open("x") as f:
                json.dump(attempt, f)
            op_index = {k: i for i, k in enumerate(cap)}
            op_counts = np.lib.format.open_memmap(
                dest / "operation-counts.npy", mode="w+", dtype=np.int64, shape=(len(cap),)
            )
            op_counts[:] = 0
            attempt["operation_count_order"] = list(cap)
            session["rows"].append(row["id"])
            save()

            def progress(
                key, lim, n=1, *, a=attempt, receipt=path, index=op_index, counts=op_counts
            ):
                if a["counts"][key] + n > lim or a["caps"][key] != lim:
                    raise RuntimeError(f"Finite operation cap exceeded: {key}")
                a["counts"][key] += n
                counts[index[key]] = a["counts"][key]
                if a["counts"][key] == 1 or a["counts"][key] % 128 == 0:
                    dump(receipt, a)

            try:
                r = cell(row, dest, attempt, check, progress)
                if attempt["counts"] != cap:
                    raise RuntimeError("Incomplete numerical operation inventory")
                if phase == "fixture":
                    size = sum(f.stat().st_size for f in dest.iterdir() if f.is_file())
                    r["preflight"] = preflight(r, size, release)
                if row["phase"] == "repeat":
                    resolved = next(x for x in rows if x["id"] == row["repeats"])
                    orig = require_completed(resolved, fp)
                    r["exact_repeat"] = verify_repeat(dest, OUT / row["repeats"])
                    if orig["fitted_state"] != r["fitted_state"] or orig["data"] != r["data"]:
                        raise RuntimeError("Repeat provenance/fitted state differed")
                op_counts.flush()
                dump(dest / "result.json", r)
                attempt.update(status="complete", artifacts=artifact_hashes(dest))
                results.append(r)
            except BaseException as error:
                attempt.update(status="stopped", error=repr(error), artifacts=artifact_hashes(dest))
                raise
            finally:
                op_counts.flush()
                attempt["ended"] = now()
                dump(path, attempt)
            save()
        if phase == "native":
            banks = native_verdict(results)
            dump(
                OUT / "native.json",
                {
                    "source_fingerprint": fp,
                    "passed": all(b["adequate"] for b in banks.values()),
                    "banks": banks,
                    "cell_results_sha256": {
                        r["row"]["id"]: digest(OUT / r["row"]["id"] / "result.json")
                        for r in results
                    },
                },
            )
        session["status"] = "complete"
    except BaseException as error:
        session.update(status="stopped", error=repr(error))
        raise
    finally:
        session["ended"] = now()
        save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "native", "bridge", "check"))
    parser.add_argument("--release", required=True, type=Path)
    args = parser.parse_args()
    if args.phase == "check":
        validate_custody(readjson(args.release), "check")
        if readjson(args.release)["trial_ids"] != []:
            raise ValueError("Engineering checks cannot acquire a trial")
        import pytest

        raise SystemExit(pytest.main(["-q", "tests/test_associative_information_a.py"]))
    study(args.phase, args.release)
