"""Shared clean-only acquisition, paired observation assay and frozen downstream scorer."""

import argparse
import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

DIMS = (16, 4)
STRATA = ("current", "history", "neither")
THREADS = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
DOMAIN = "SOAM-127/cue-assist-v1"
FILES = ("acquisition.npz", "decoder.npy", "clean_logits.npy", "observations.npz", "evaluator.npz")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, indent=1, allow_nan=False) + "\n")
    tmp.replace(path)


def read_json(path):
    return json.loads(path.read_text())


def file_info(path):
    with path.open("rb") as handle:
        sha = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"sha256": sha, "bytes": path.stat().st_size}


def array_hash(value):
    a = np.asarray(value)
    a = np.asarray(a, dtype=a.dtype.newbyteorder("<"), order="C")
    h = hashlib.sha256(b"soam-cue-array-v1\0" + a.dtype.str.encode() + b"\0")
    h.update(",".join(map(str, a.shape)).encode() + b"\0" + a.tobytes())
    return h.hexdigest()


def stream_seed(root, *parts):
    s = "/".join(map(str, (DOMAIN, root, *parts)))
    return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8], "little")


def rng(root, *parts):
    return np.random.Generator(np.random.PCG64(stream_seed(root, *parts)))


def bank_arrays(root, log):
    keys, values, twins = [], [], []
    log["pair_proposals"] = 0
    for pair in range(8):
        gen = rng(root, "keys", pair)
        while log["pair_proposals"] < 100_000:
            log["pair_proposals"] += 1
            a = gen.integers(4, size=16)
            b = a.copy()
            d = gen.choice(16, 4, replace=False)
            b[d] = (b[d] + gen.integers(1, 4, size=4)) % 4
            if all(np.count_nonzero(k - other) >= 8 for k in (a, b) for other in keys):
                break
        else:
            raise ValueError("Key proposal limit")
        keys.extend((a, b))
        twins.extend((2 * pair + 1, 2 * pair))
        gen = rng(root, "payloads", pair)
        for attempt in range(1, 1025):
            block = (2 * gen.integers(2, size=(2, 2, 16)) - 1).astype(np.int8)
            if all(np.any(block[0, c] != block[1, c]) for c in range(2)) and all(
                np.any(block[k, 0] != block[k, 1]) for k in range(2)
            ):
                break
        else:
            raise ValueError("Payload proposal limit")
        log.setdefault("payload_proposals", []).append(attempt)
        values.extend(block)
    perm = rng(root, "acquisition-order").permutation(16)
    inv = np.argsort(perm)
    symbols = np.asarray(keys)[perm]
    return (
        np.eye(4, dtype=np.float64)[symbols],
        np.asarray(values)[perm],
        inv[np.asarray(twins)[perm]],
        perm,
    )


def mask_schedule(root, pair, difference):
    shared = tuple(i for i in range(16) if i not in difference)
    gen = rng(root, "unseen-masks", pair)
    current_masks = list(
        itertools.product(itertools.combinations(difference, 3), itertools.combinations(shared, 3))
    )
    shared_pairs = list(itertools.combinations(shared, 2))
    cur = gen.choice(len(current_masks), 8, replace=False)
    alias = gen.choice(len(shared_pairs), 8, replace=False)
    schedule = [[], [], []]
    for ci, ai in zip(cur, alias, strict=True):
        dg, sg = current_masks[ci]
        schedule[0].append((dg + sg, tuple(gen.choice(sg, 2, replace=False))))
        g = shared_pairs[ai]
        missing = tuple(difference) + g
        schedule[1].append((missing, (gen.choice(difference), gen.choice(g))))
        schedule[2].append((missing, g))
    return schedule


def make_views(root, clean, twins, perm):
    schedules = {}
    symbols = clean.argmax(-1)
    for i, p in enumerate(perm):
        pair = int(p) // 2
        if pair not in schedules:
            diff = np.flatnonzero(symbols[i] != symbols[twins[i]])
            need(len(diff) == 4, "Twin distance")
            schedules[pair] = mask_schedule(root, pair, tuple(diff))
    x = np.zeros((384, *DIMS))
    h = np.zeros_like(x)
    member = np.repeat(np.arange(16, dtype=np.int64), 24)
    stratum = np.tile(np.repeat(np.arange(3, dtype=np.int64), 8), 16)
    mask = np.tile(np.arange(8, dtype=np.int64), 48)
    for row, (i, s, m) in enumerate(zip(member, stratum, mask, strict=True)):
        erased, prior = schedules[int(perm[i]) // 2][s][m]
        x[row] = clean[i]
        x[row, list(erased)] = 0
        h[row, list(prior)] = clean[i, list(prior)]
    need(
        np.all(x.sum((1, 2)) == 10) and np.all(h.sum((1, 2)) == 2) and not np.any(h * x),
        "Evidence counts",
    )
    mate = 24 * twins[member] + 8 * stratum + mask
    for cue, ambig in ((x, stratum != 0), (x + h, stratum == 2)):
        same = (cue == cue[mate]).all((1, 2))
        need(np.array_equal(same, ambig), "Ordinary input collision")
        visible = cue.sum(-1) > 0
        match = ((cue[:, None] == clean[None]).all(-1) | ~visible[:, None]).all(-1)
        need(
            np.array_equal(match.sum(1), 1 + ambig.astype(int))
            and np.all(match[np.arange(384), member]),
            "Compatibility count or true member differs",
        )
    need(np.array_equal(x[stratum == 1], x[stratum == 2]), "H/N current differs")
    return x, h, member, stratum, mask


def fit_receiver(clean_codes, payloads):
    x = clean_codes.reshape(16, 64)
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    need(np.isfinite(s).all() and (s > 1e-12 * s[0]).all(), "Clean design not full row rank")
    decoder = ((vt.T / s) @ u.T) @ payloads.reshape(16, 32).astype(np.float64)
    return decoder, s


def read_receiver(decoder, z):
    """Physically evaluate both observable context blocks in one matrix multiplication."""
    need(
        z.shape == DIMS and decoder.shape == (64, 32) and z.dtype == decoder.dtype == np.float64,
        "Receiver interface",
    )
    return (z.reshape(64) @ decoder).reshape(2, 16)


def read_npz(path):
    with np.load(path, allow_pickle=False) as f:
        out = {k: f[k] for k in f.files}
    for value in out.values():
        value.flags.writeable = False
    return out


def load_shared(bank_dir, root, phase, names, expected_receipt=None):
    """Grant the caller only the explicitly requested files; primary predictions precede truth."""
    receipt = read_json(bank_dir / "receipt.json")
    if expected_receipt:
        need(
            file_info(bank_dir / "receipt.json")["sha256"] == expected_receipt,
            "Shared receipt hash",
        )
    need(
        receipt["status"] == "complete" and receipt["root"] == root and receipt["phase"] == phase,
        "Bank custody",
    )
    values = {}
    for name in names:
        need(name in FILES, "Unregistered shared file")
        path = bank_dir / name
        need(
            path.resolve() == path and file_info(path) == receipt["artifacts"][name],
            "Shared file fingerprint",
        )
        if path.suffix == ".npz":
            part = read_npz(path)
        else:
            arr = np.load(path, allow_pickle=False)
            arr.flags.writeable = False
            part = {path.stem: arr}
        for key, val in part.items():
            need(array_hash(val) == receipt["array_hashes"][key], "Shared array fingerprint")
        values.update(part)
    return values


def json_score(logits, target):
    right = (logits >= 0) == (target > 0)
    correct = right.all(-1)
    accept = abs(logits).min(-1) >= 0.5
    return {
        "queries": correct.size,
        "exact": int(correct.sum()),
        "bit_errors": int((~right).sum()),
        "accepted": int(accept.sum()),
        "accepted_wrong": int((accept & ~correct).sum()),
        "accepted_correct": int((accept & correct).sum()),
        "abstained": int((~accept).sum()),
        "wrong_among_accepted": float((accept & ~correct).sum() / accept.sum())
        if accept.any()
        else None,
    }


def score_arm(clean_codes, payloads, member, stratum, completion, logits, input_cues, twins):
    """Score sealed outputs; expected order is member, stratum, eight paired masks."""
    need(
        np.array_equal(member, np.repeat(np.arange(16), 24))
        and np.array_equal(stratum, np.tile(np.repeat(np.arange(3), 8), 16)),
        "Score ordering",
    )
    need(
        completion.shape == input_cues.shape == (384, 16, 4)
        and logits.shape == (384, 2, 16)
        and np.isfinite(completion).all()
        and np.isfinite(logits).all(),
        "Arm shape/finite",
    )
    visible = input_cues.sum(-1) > 0
    need(np.array_equal(completion[visible], input_cues[visible]), "Sensory clamp")
    mate = 24 * twins[member] + np.arange(384) % 24
    same = (input_cues == input_cues[mate]).all((1, 2))
    need(np.all(same[stratum == 2]), "Intrinsic alias")
    for q in (completion, logits):
        a = np.ascontiguousarray(q[same])
        b = np.ascontiguousarray(q[mate[same]])
        need(a.dtype == b.dtype and a.tobytes() == b.tobytes(), "Identical twins diverged")
    target = payloads[member]
    true_cue = clean_codes[member]
    out = {}
    for i, label in enumerate(STRATA):
        take = stratum == i
        scores = json_score(logits[take], target[take])
        wrong = (completion[take] != true_cue[take]).any(-1)
        missing = ~visible[take]
        cue = completion[take]
        ranked = np.sort(cue, axis=-1)
        committed = (ranked[:, :, -1] - ranked[:, :, -2]) >= 0.5
        chosen_wrong = cue.argmax(-1) != true_cue[take].argmax(-1)
        scores.update(
            exact_cue_rows=int((~wrong.any(1)).sum()),
            cue_rows=int(take.sum()),
            missing_groups=int(missing.sum()),
            wrong_missing_groups=int((wrong & missing).sum()),
            uncommitted_missing=int((~committed & missing).sum()),
            committed_wrong_missing=int((committed & chosen_wrong & missing).sum()),
            by_member=[
                json_score(logits[take & (member == k)], target[take & (member == k)])
                for k in range(16)
            ],
            by_member_context=[
                [
                    json_score(logits[take & (member == k), c], target[take & (member == k), c])
                    for c in (0, 1)
                ]
                for k in range(16)
            ],
        )
        if np.all(same[take]):
            need(
                scores["exact"] <= 128 and 2 * scores["accepted_wrong"] >= scores["accepted"],
                "Ambiguity bound",
            )
        scores["risk_pass"] = scores["accepted_wrong"] <= 12
        scores["coverage_pass"] = scores["accepted"] >= 231 if i != 2 else None
        out[label] = scores
    return out


def paired_scores(candidate_logits, reference_logits, payloads, member, stratum):
    target = payloads[member] > 0
    cr = (candidate_logits >= 0) == target
    rr = (reference_logits >= 0) == target
    c = cr.all(-1)
    r = rr.all(-1)
    out = {}
    for i, label in enumerate(STRATA):
        take = stratum == i
        rep, loss = (c & ~r)[take], (~c & r)[take]
        delta = rep.sum(0) - loss.sum(0)
        by_member = (rep.astype(int) - loss).reshape(16, 8, 2).sum(1)
        out[label] = {
            "opportunities": int((~r[take]).sum()),
            "repairs": int(rep.sum()),
            "losses": int(loss.sum()),
            "net": int(delta.sum()),
            "bit_error_delta": int((~cr[take]).sum() - (~rr[take]).sum()),
            "by_member_net": by_member.sum(1).tolist(),
            "by_member_context_net": by_member.tolist(),
            "by_member_repairs": rep.reshape(16, 8, 2).sum((1, 2)).tolist(),
            "by_member_losses": loss.reshape(16, 8, 2).sum((1, 2)).tolist(),
            "both_wrong": int((~c[take] & ~r[take]).sum()),
        }
    return out


class Job:
    """Validate the central release and durably charge builds/calls before execution."""

    def __init__(self, release_path, kind):
        self.start = time.monotonic()
        self.cpu = time.process_time()
        r = read_json(release_path)
        root = Path.cwd().resolve()
        need(
            r["campaign"] == "SOAM-127"
            and r["numerical_release"] is True
            and r["kind"] == kind
            and r["phase"] in ("fixture", "science"),
            "Numerical release",
        )
        expected = (
            ["fixture00"] if r["phase"] == "fixture" else [f"bank{i:02}" for i in range(1, 5)]
        )
        need(r["roots"] == expected and len(set(expected)) == len(expected), "Finite roots/order")
        need(
            r["expected_worktree"] == str(root)
            and Path(__file__).resolve() == root / "soam/cue_assist_common.py"
            and r["expected_python"] == sys.executable
            and os.environ.get("PYTHONPATH") == str(root),
            "Import custody",
        )
        need(all(os.environ.get(k) == "1" for k in THREADS), "BLAS thread limits")
        hashes = r["source_hashes"]
        must = {"soam/__init__.py", "soam/cue_assist_common.py", "docs/SYMMETRIC_CUE_ASSIST.md"}
        if kind == "lookup":
            must.add("soam/cue_assist_lookup.py")
        need(must <= hashes.keys(), "Missing source")
        fp = hashlib.sha256(
            json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        need(fp == r["source_fingerprint"], "Source fingerprint")
        for key, v in hashes.items():
            p = (root / key).resolve(strict=True)
            need(p.is_relative_to(root) and file_info(p)["sha256"] == v, "Changed source " + key)
        for name, mod in sys.modules.copy().items():
            if name == "soam" or name.startswith("soam."):
                p = Path(mod.__file__).resolve()
                need(
                    p.is_relative_to(root) and p.relative_to(root).as_posix() in hashes,
                    "Imported source " + name,
                )
        subprocess.run(
            ["git", "diff", "--exit-code", "HEAD", "--", *hashes],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        scaled = {
            "builds": len(expected),
            "receiver_calls": len(expected) * (16 if kind == "shared" else 1536),
            "lookup_scans": len(expected) * (0 if kind == "shared" else 768),
        }
        caps = r["caps"]
        need(all(caps[k] == v for k, v in scaled.items()), "Registered operation bounds")
        self.output = Path(r["output_dir"])
        self.shared = Path(r["shared_dir"])
        need(
            all(p.is_absolute() and p.resolve() == p for p in (self.output, self.shared)),
            "Canonical directories",
        )
        need(
            not self.output.is_relative_to(self.shared)
            and not self.shared.is_relative_to(self.output),
            "Shared and job outputs overlap",
        )
        if kind == "shared":
            need(
                all(not (self.shared / t).exists() for t in expected), "Shared bank already exists"
            )
        else:
            need(set(r["shared_receipts"]) == set(expected), "Released shared raw hashes")
        self.output.mkdir(parents=True, exist_ok=False)
        self.kind = kind
        self.release = r
        self.caps = caps
        self.limits = scaled
        self.counts = dict.fromkeys(scaled, 0)
        self.destinations = [self.output]
        self.current = ""
        self.built = set()
        self.receipt = {
            "job_id": r["job_id"],
            "kind": kind,
            "phase": r["phase"],
            "roots": expected,
            "source_hashes": hashes,
            "source_fingerprint": fp,
            "release_sha256": file_info(release_path)["sha256"],
            "source_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip(),
            "python": sys.version,
            "executable": sys.executable,
            "numpy": np.__version__,
            "torch": str(torch.__version__),
            "command": sys.argv,
            "threads": {k: os.environ[k] for k in THREADS},
            "worktree": str(root),
            "status": "started",
            "caps": caps,
            "counts": self.counts,
            "banks": {},
        }
        self.persist()
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        torch.use_deterministic_algorithms(True)
        need(torch.get_num_threads() == torch.get_num_interop_threads() == 1, "Torch thread limits")

    def persist(self):
        self.receipt["process_cpu_seconds"] = time.process_time() - self.cpu
        self.receipt["execution_wall_seconds"] = time.monotonic() - self.start
        write_json(self.output / "job.json", self.receipt)

    def bank(self, root):
        need(
            root == self.release["roots"][len(self.built)] and root not in self.built,
            "Bank replay/order",
        )
        self.current = root
        self.built.add(root)
        dest = (self.shared if self.kind == "shared" else self.output) / root
        dest.mkdir(parents=True, exist_ok=False)
        if self.kind == "shared":
            self.destinations.append(dest)
        self.receipt["banks"][root] = {"status": "started"}
        self.persist()
        return dest

    def take(self, operation):
        need(self.counts[operation] < self.limits[operation], "Exhausted " + operation)
        self.counts[operation] += 1
        if operation == "builds" or self.counts[operation] % 32 == 1:
            self.check()
            self.persist()

    def check(self):
        import resource

        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
        logical = sum(
            p.stat().st_size for d in self.destinations for p in d.rglob("*") if p.is_file()
        )
        need(
            time.monotonic() - self.start <= self.caps["wall_seconds"]
            and time.process_time() - self.cpu <= self.caps["cpu_seconds"]
            and rss <= self.caps["rss_bytes"]
            and logical + 8192 <= self.caps["artifact_bytes"],
            "Job limit",
        )

    def done(self):
        need(self.counts == self.limits, "Incomplete counts")
        self.check()
        self.receipt["status"] = "complete"
        self.persist()

    def stop(self, error):
        self.receipt.update(status="stopped", error=repr(error))
        self.persist()


def materialize(job, root):
    from time import monotonic, process_time

    start, wall = process_time(), monotonic()
    dest = job.bank(root)
    rec = job.receipt["banks"][root]
    rec.update(
        root=root,
        phase=job.release["phase"],
        domain=DOMAIN,
        source_fingerprint=job.receipt["source_fingerprint"],
        source_commit=job.receipt["source_commit"],
        common_module_sha256=file_info(Path(__file__))["sha256"],
    )
    clean, y, twins, perm = bank_arrays(root, rec)
    job.take("builds")
    decoder, singular = fit_receiver(clean, y)
    clean_logits = []
    for cue in clean:
        job.take("receiver_calls")
        clean_logits.append(read_receiver(decoder, cue))
    clean_logits = np.asarray(clean_logits)
    need(
        np.array_equal(clean_logits >= 0, y > 0)
        and np.isfinite(decoder).all()
        and np.allclose(clean_logits, y, rtol=0, atol=1e-10),
        "Clean receiver failed",
    )
    x, h, member, stratum, mask = make_views(root, clean, twins, perm)
    np.savez_compressed(dest / "acquisition.npz", clean_codes=clean)
    np.save(dest / "decoder.npy", decoder, allow_pickle=False)
    np.save(dest / "clean_logits.npy", clean_logits, allow_pickle=False)
    np.savez_compressed(dest / "observations.npz", x=x, h=h)
    np.savez_compressed(
        dest / "evaluator.npz",
        member=member,
        stratum=stratum,
        mask=mask,
        twin_partner=twins,
        payloads=y,
    )
    values = {
        "clean_codes": clean,
        "decoder": decoder,
        "clean_logits": clean_logits,
        "x": x,
        "h": h,
        "member": member,
        "stratum": stratum,
        "mask": mask,
        "twin_partner": twins,
        "payloads": y,
    }
    rec.update(
        status="complete",
        clean_bindings=32,
        distinct_keys=16,
        built_receivers=1,
        clean_physical_reads=16,
        masked_training_views=0,
        unique_scored_rows=384,
        contexts_per_row=2,
        singular_values=singular.tolist(),
        decoder_bytes=decoder.nbytes,
        acquisition_order=perm.tolist(),
        seed_namespaces={
            "keys_per_pair": [stream_seed(root, "keys", i) for i in range(8)],
            "payloads_per_pair": [stream_seed(root, "payloads", i) for i in range(8)],
            "unseen_masks_per_pair": [stream_seed(root, "unseen-masks", i) for i in range(8)],
            "acquisition_order": stream_seed(root, "acquisition-order"),
        },
        array_hashes={k: array_hash(v) for k, v in values.items()},
        artifacts={name: file_info(dest / name) for name in FILES},
        cpu_seconds=process_time() - start,
        wall_seconds=monotonic() - wall,
    )
    write_json(dest / "receipt.json", rec)
    for name in (*FILES, "receipt.json"):
        (dest / name).chmod(0o444)
    job.check()
    job.persist()


def launch(kind, handler):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    job = Job(args.release, kind)
    try:
        for root in job.release["roots"]:
            handler(job, root)
        job.done()
    except BaseException as exc:
        job.stop(exc)
        raise


if __name__ == "__main__":
    launch("shared", materialize)
