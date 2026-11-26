"""One allocated WR1 fit and comparison; no automatic retries or parameter search."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
from writer import constraints, finalize, fit

from soam.cue_assist_common import array_hash
from soam.passive_branch_common import load_fields
from soam.passive_branch_lanes import digest, symbols


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


STABILITY = module("wr1_frozen_stability", REPO / "reports/cue-basin-a/stability.py")
ACCESS = module("wr1_frozen_erasures", REPO / "reports/cue-basin-b/probe.py")


def write_json(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(
        json.dumps(value, default=ACCESS.encoded, sort_keys=True, allow_nan=False, indent=1) + "\n"
    )
    temp.replace(path)


def compressed(path, value):
    data = json.dumps(
        value, default=ACCESS.encoded, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    with path.open("xb") as handle:
        handle.write(gzip.compress(data, mtime=0))
    return hashlib.sha256(data).hexdigest()


def load(root):
    archive = REPO / "reports/passive-branch-campaign"
    release_name = "PB1-A-F.json" if root == "PB1-fixture" else "PB1-A-D.json"
    release = json.loads((archive / "releases" / release_name).read_text())
    for name in (
        "soam/passive_branch_lanes.py",
        "soam/passive_branch_common.py",
        "soam/cue_assist_common.py",
    ):
        assert digest(REPO / name) == release["source_hashes"][name], name
    receipt = release["shared_receipts"][root]
    values = load_fields(
        archive / "shared" / root,
        root,
        release["phase"],
        receipt,
        {"parameters.npz": ["W"], "evaluator.npz": ["clean", "twin_partner"]},
    )
    return values, {"parent_source": release["source_commit"], "parent_receipt": receipt}


def evaluate(weight, clean, twins, root):
    before = array_hash(weight)
    local = STABILITY.diagnose({"W": weight, "clean": clean, "twin_partner": twins})
    free_rows = []
    for member, key in enumerate(clean):
        target = symbols(key).tolist()
        for group in range(16):
            start = key.copy()
            start[group] = 0
            for order, itinerary in enumerate(STABILITY.ORDERS):
                trace = STABILITY.trajectory(weight, start, itinerary)
                disturbed = sorted(
                    {g for _, g, old, new, _ in trace["visits"] if g != group and old != new}
                )
                free_rows.append(
                    {
                        "member": member,
                        "erased": group,
                        "order": order,
                        "exact": trace["terminal"] == target,
                        "disturbed": disturbed,
                        "trace": trace,
                    }
                )
    inventory = ACCESS.masks(root, clean, twins)
    tally = {"trajectories": 0, "visits": 0}
    erasures = ACCESS.erasures(weight, clean, inventory, tally)
    assert tally == {"trajectories": 960, "visits": 4096}
    assert len(free_rows) == 512
    assert array_hash(weight) == before
    counts = {
        "local_fields": local["counts"]["total_group_fields"],
        "free_singleton_fields": 16384,
        "clamped_erasure_fields": tally["visits"],
    }
    assert sum(counts.values()) == 22272
    return {
        "local": local,
        "free_singletons": free_rows,
        "erasures": erasures,
        "masks": inventory,
        "group_field_counts": counts,
        "robust_pairs": sum(p["robust"] for p in local["pairs"]),
        "free_singletons_exact": sum(r["exact"] for r in free_rows),
    }


def baseline_check(root, local):
    family = "CB1-A-F" if root == "PB1-fixture" else "CB1-A-D"
    path = REPO / "reports/cue-basin-a/raw" / family / (root + ".json.gz")
    old = json.loads(gzip.decompress(path.read_bytes()))
    normalized = json.loads(json.dumps(local))
    for name in ("pairs", "members", "counts"):
        assert normalized[name] == old[name], "Archived CB1 mismatch: " + name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    release = json.loads(args.release.read_text())
    ledger = json.loads((HERE / "ledger.json").read_text())
    if not ledger["approved"] or not release["numerical_release"]:
        raise SystemExit("Fresh allocation and immutable job release required")
    assert release["job_id"] in {j["id"] for j in ledger["jobs"]}
    for name, expected in release["source_hashes"].items():
        assert digest(REPO / name) == expected, "Changed source: " + name
    root = release["root"]
    assert root in ["PB1-fixture", *(f"PB1-bank{i:02}" for i in range(1, 5))]
    output = Path(release["output"])
    output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    start = time.process_time()
    values, custody = load(root)
    original = {k: array_hash(v) for k, v in values.items()}
    clean, baseline, twins = (values[k] for k in ("clean", "W", "twin_partner"))
    STABILITY.validate(baseline, clean, twins)
    attempt = dict(
        status="fit_started",
        fit_attempts=1,
        root=root,
        release_sha256=digest(args.release),
        input_hashes=original,
        **custody,
    )
    write_json(output / "attempt.json", attempt)
    log = output / "epochs.jsonl"

    def checkpoint(record):
        with log.open("a") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    raw, training = fit(clean, checkpoint)
    candidate, normalization = finalize(raw, baseline)
    # Freeze learned weights before scoring any perturbation or pair classification.
    np.savez_compressed(output / "weights.npz", raw=raw, W=candidate)
    features, _, row, col, _ = constraints(clean)
    before_q = features @ torch.from_numpy(raw[row.numpy(), col.numpy()])
    after_q = features @ torch.from_numpy(candidate[row.numpy(), col.numpy()].copy())
    normalization.update(
        raw_min_margin=float(before_q.min()),
        scaled_min_margin=float(before_q.min()) * normalization["scale"],
        quantized_min_margin=float(after_q.min()),
    )
    scores = {}
    for arm, weight in (("cooccurrence", baseline), ("corrective", candidate)):
        result = evaluate(weight, clean, twins, root)
        if arm == "cooccurrence":
            baseline_check(root, result["local"])
        checksum = compressed(output / (arm + ".json.gz"), result)
        scores[arm] = {
            "robust_pairs": result["robust_pairs"],
            "free_singletons_exact": result["free_singletons_exact"],
            "raw_sha256": checksum,
            "counts": result["group_field_counts"],
        }
    assert original == {k: array_hash(v) for k, v in values.items()}, "Input writes"
    # Revalidate parent custody after evaluation as well as in-memory hashes.
    loaded_again, _ = load(root)
    assert original == {k: array_hash(v) for k, v in loaded_again.items()}
    summary = {
        "root": root,
        "training": training,
        "normalization": normalization,
        "scores": scores,
        "W_hash": array_hash(candidate),
        "raw_hash": array_hash(raw),
        "input_hashes": original,
    }
    write_json(output / "result.json", summary)
    attempt.update(
        status="complete",
        cpu_seconds=time.process_time() - start,
        source_commit=release["source_commit"],
        source_hashes=release["source_hashes"],
        python=platform.python_version(),
        numpy=np.__version__,
        torch=str(torch.__version__),
        device="cpu",
        dtype="float64",
        threads=1,
        scoring_group_fields=44544,
        weights_sha256=digest(output / "weights.npz"),
    )
    write_json(output / "attempt.json", attempt)
    print(json.dumps({"root": root, "scores": scores, "stop_reason": training["stop_reason"]}))


if __name__ == "__main__":
    main()
