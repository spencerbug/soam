"""Summarize A's 32 sealed acquisitions. Reads arrays solely for descriptive arithmetic."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RAW = HERE / "archive"
OUTPUT = HERE / "compact-evidence.json"
MANIFEST = HERE / "archive-manifest.json"
INVENTORY = HERE.parent / "associative-information-campaign" / "initial-inventory.json"
FP = "bfc09c08e7a428c48a73767da348f0d39e5bd4ba8659d1541ff9adeb6798651e"


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, sort_keys=True, indent=2)
        handle.write("\n")


def margins(cell, partition):
    path = RAW / cell["row"]["id"] / f"{partition}-attribution.npz"
    with np.load(path, allow_pickle=False) as attr:
        signal = attr["signal"]
        competitors = attr["competing_mass"]
        signed = attr["bit_margin"]
    with np.load(path.with_name(f"{partition}.npz"), allow_pickle=False) as sealed:
        errors = (sealed["prediction"] != sealed["payload"]).sum(1)
    return {
        "target_mass_min_mean_max": [int(signal.min()), float(signal.mean()), int(signal.max())],
        "competitor_mass_min_mean_max": [int(competitors.min()), float(competitors.mean()), int(competitors.max())],
        "signed_bit_margin_min_max": [int(signed.min()), int(signed.max())],
        "correct_when_not_strictly_dominant": int(((signal <= competitors) & (errors == 0)).sum()),
        "nondominant_errors": int(((signal <= competitors) & (errors > 0)).sum()),
        "negative_zero_positive_bit_margins": [int((signed < 0).sum()), int((signed == 0).sum()), int((signed > 0).sum())],
    }


def main():
    if OUTPUT.exists() or MANIFEST.exists():
        raise FileExistsError("New outputs required")
    rows = [r for r in load(INVENTORY)["trials"] if r["track"] == "A"]
    assert len(rows) == 32
    sessions = {}
    for phase in ("fixture", "native", "bridge"):
        s = load(RAW / f"{phase}-session.json")
        assert s["source"]["source_fingerprint"] == FP and s["status"] == "complete"
        sessions[phase] = {k: s[k] for k in ("trial_ids", "cpu_seconds", "wall_seconds", "sampled_process_highwater", "release_sha256")}
        sessions[phase]["commit"] = s["source"]["commit"]
    assert [j for s in sessions.values() for j in s["trial_ids"]] == [r["id"] for r in rows]
    files = sorted(p for p in RAW.rglob("*") if p.is_file())
    manifest = {str(p.relative_to(RAW)): {"sha256": digest(p), "bytes": p.stat().st_size} for p in files}
    assert set(p.name for p in RAW.iterdir() if p.is_dir()) == {r["id"] for r in rows}
    native = load(RAW / "native.json")
    assert native["passed"] and native["source_fingerprint"] == FP
    output = {"scientific_source": FP, "native_gate": native, "sessions": sessions, "cells": {}}
    operations = Counter()
    for row in rows:
        tid = row["id"]
        dest = RAW / tid
        cell = load(dest / "result.json")
        attempt = load(dest / "attempt.json")
        assert cell["row"] == row and attempt["row"] == row and cell["no_write"]
        assert attempt["status"] == "complete" and attempt["source"] == FP
        assert attempt["counts"] == attempt["caps"] and attempt["consumed_fit_attempts"] == 1
        for key, expected in attempt["artifacts"].items():
            assert manifest[f"{tid}/{key}"]["sha256"] == expected
        assert set(attempt["artifacts"]) | {"attempt.json"} == {p.name for p in dest.iterdir()}
        operations.update(attempt["counts"])
        if row["phase"] == "native":
            assert manifest[f"{tid}/result.json"]["sha256"] == native["cell_results_sha256"][tid]
        if row["phase"] == "repeat":
            assert cell["exact_repeat"]
        if row["method"] == "sdm" and row["phase"] == "bridge":
            for split in ("clean", "screen"):
                cell["sets"][split]["fixed_vote_attribution"] = margins(cell, split)
        if row["phase"] in ("bridge", "repeat"):
            m = row["load"]
            mask = cell["sets"]["screen"]["scores"]
            clean = cell["sets"]["clean"]["scores"]
            failed = [i for i, c in enumerate(mask["per_key_exact_hits"]) if c < 58]
            guards = {
                "clean_all": clean["exact_hits"] == m,
                "masked_exact": mask["exact_hits"] >= {8: 487, 16: 973, 32: 1946}[m],
                "masked_bit_error": mask["bit_errors"] <= {8: 81, 16: 163, 32: 327}[m],
                "worst_key": not failed,
            }
            assert cell["qualifies"] == all(guards.values())
            cell.update(guards=guards, keys_below_58=failed)
        output["cells"][tid] = cell
    assert operations == {"pair_writes": 1102, "ordinary_outputs": 31822, "cyclic_scored": 29120, "native_audits": 7}
    output["total_operations"] = dict(operations)
    output["files"] = len(manifest)
    output["raw_bytes"] = sum(f["bytes"] for f in manifest.values())
    output["shared_m16"] = {}
    for i in range(1, 5):
        prefix = f"AI1-A-C{i:02}-M16"
        a, b = (output["cells"][prefix + "-" + method] for method in ("SDM", "TABLE"))
        assert {k: v for k, v in a["data"].items() if k != "addresses"} == b["data"]
        output["shared_m16"][str(a["row"]["root"])] = {
            "data": b["data"], "sdm_score_file": a["sets"]["screen"]["scores_file"], "table_score_file": b["sets"]["screen"]["scores_file"]
        }
    write(OUTPUT, output)
    write(MANIFEST, {"source": FP, "raw_bytes": output["raw_bytes"], "files": manifest})


if __name__ == "__main__":
    main()
