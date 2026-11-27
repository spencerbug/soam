"""Post-lock descriptive extraction only: no model calls, updates, fits or new selection rules."""

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    raw = read(HERE / "raw-manifest.json")
    assert all(sha(REPO / name) == digest for name, digest in raw["files"].items())
    summary = read(HERE / "summary.json")
    tables, flags = [], {}
    chosen = None
    for i, bank in enumerate(summary["banks"], 1):
        errors = read(HERE / f"raw/WR2-D{i}/errors.json")
        for arm, result in bank["arms"].items():
            tables.append(
                {
                    "bank": i,
                    "arm": arm,
                    **{
                        s: {
                            k: v
                            for k, v in result[s].items()
                            if k
                            not in (
                                "per_member_exact",
                                "per_member_context_exact",
                                "per_bit_errors",
                            )
                        }
                        for s in ("resolved", "ambiguous", "G1")
                    },
                }
            )
            for st in (0, 1):
                key = arm + ("-resolved" if st == 0 else "-ambiguous")
                selected = [e for e in errors[arm] if e["stratum"] == st]
                out = flags.setdefault(
                    key,
                    {
                        "count": 0,
                        "cue_absent": 0,
                        "correct_lane_excluded": 0,
                        "tie_mix_with_correct_lane": 0,
                        "first_feature_correct": 0,
                    },
                )
                out["count"] += len(selected)
                for name in list(out)[1:]:
                    out[name] += sum(e[name] for e in selected)
        candidates = [e for e in errors["corrective-restart"] if e["stratum"] == 0]
        if chosen is None and candidates:
            chosen = {"bank": i, **candidates[0]}
    # The frozen first-choice condition is met; no fallback/alternative witness is chosen.
    assert chosen is not None
    bank, q, context = chosen["bank"], chosen["q"], chosen["context"]
    parent = REPO / f"reports/passive-branch-campaign/shared/PB1-bank{bank:02}"
    with np.load(parent / "observations.npz", allow_pickle=False) as f:
        p = int(f["prefix_idx"][q])
        observations = {"x": f["x"][p].tolist(), "h": f["h"][q].tolist()}
    with np.load(parent / "evaluator.npz", allow_pickle=False) as f:
        member = int(f["member"][q])
        truth = {
            "member": member,
            "twin": int(f["twin_partner"][member]),
            "clean": f["clean"][member].tolist(),
            "payload": f["payloads"][member, context].tolist(),
        }
    traces = {}
    for writer in ("cooccurrence", "corrective"):
        for phase in ("prefix", "retain", "restart"):
            with np.load(HERE / f"raw/WR2-D{bank}/{writer}-{phase}.npz", allow_pickle=False) as f:
                traces[writer + "-" + phase] = {
                    k: f[k][p if phase == "prefix" else q].tolist() for k in f.files
                }
    result = {
        "tables": tables,
        "confident_error_flags": flags,
        "representative": {
            "selection": "first corrective-restart resolving accepted-wrong in bank/row/context order",
            "error": chosen,
            "observations": observations,
            "truth": truth,
            "traces": traces,
        },
        "source_sha256": sha(Path(__file__)),
        "raw_manifest_sha256": sha(HERE / "raw-manifest.json"),
        "new_model_updates": 0,
    }
    with (HERE / "description.json").open("x") as f:
        json.dump(result, f, indent=1, sort_keys=True, allow_nan=False)
        f.write("\n")
    print(
        json.dumps(
            {"tables": tables, "confident_error_flags": flags, "representative": chosen},
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
