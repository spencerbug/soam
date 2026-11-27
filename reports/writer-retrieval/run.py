"""WR2 frozen ordinary inference, sealed before labels are loaded; zero fitting."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
from soam.cue_assist_common import array_hash
from soam.passive_branch_common import feature_read, load_fields
from soam.passive_branch_lanes import dag, first, identical_pairs, second, stack_rows


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, sort_keys=True, indent=1, allow_nan=False)
        handle.write("\n")


def load_parent(root, request):
    base = REPO / "reports/passive-branch-campaign"
    phase = "F" if root == "PB1-fixture" else "D"
    release = json.loads((base / "releases" / f"PB1-A-{phase}.json").read_text())
    return load_fields(
        base / "shared" / root, root, release["phase"], release["shared_receipts"][root], request
    )


def complete_features(trace, d, r):
    outputs = [feature_read(d, r, z) for z in trace["terminal"]]
    for key in ("drive", "feature_states", "feature_fields"):
        trace[key] = np.stack([o[key] for o in outputs])
    trace["mixed_cue"] = np.einsum("l,lgs->gs", trace["weights"], trace["terminal"])
    trace["mixed_features"] = np.einsum(
        "l,lcb->cb", trace["weights"], trace["feature_states"][:, :, -1]
    )
    return trace


def infer(w, d, r, x, h, idx):
    """Only ordinary observations and persistent weights; no identities or truth."""
    counts = {"cue_fields": 0, "D_projections": 0, "feature_updates": 0}

    def charge(trace, free, support):
        assert int((trace["visit"] >= 0).sum()) == 4 * free
        counts["cue_fields"] += free + 4 * free + support
        counts["D_projections"] += 2
        counts["feature_updates"] += 16
        return complete_features(trace, d, r)

    prefix = stack_rows([charge(first(w, obs), 6, 0) for obs in x])
    outputs = {"prefix": prefix}
    for policy in ("retain", "restart"):
        outputs[policy] = stack_rows(
            [
                charge(
                    second(
                        w,
                        x[idx[q]],
                        h[q],
                        prefix["terminal"][idx[q]] if policy == "retain" else None,
                    ),
                    4,
                    4,
                )
                for q in range(256)
            ]
        )
    assert counts == {"cue_fields": 16128, "D_projections": 1280, "feature_updates": 10240}
    return outputs, counts


def feature_scores(values, target):
    correct = ((values >= 0) == target).all(-1)
    accepted = abs(values).min(-1) >= 0.5
    return correct, accepted, (values >= 0) != target


def metrics(final, prefix, evidence, obs):
    member, strata, twins = (evidence[k] for k in ("member", "stratum", "twin_partner"))
    idx = obs["prefix_idx"]
    target = evidence["payloads"][member] > 0
    clean = evidence["clean"][member]
    correct, accept, bit_wrong = feature_scores(final["mixed_features"], target)
    cue_hit = (final["terminal"] == clean[:, None]).all((2, 3))
    old_hit = (prefix["terminal"][idx] == clean[:, None]).all((2, 3))
    lane_right = ((final["feature_states"][:, :, :, -1] >= 0) == target[:, None]).all(-1)
    early = np.einsum("ql,qlcb->qcb", final["weights"], final["feature_states"][:, :, :, 1])
    early_right = ((early >= 0) == target).all(-1)
    mate = twins[member] * 16 + strata * 8 + evidence["mask"]
    pmate = twins[np.arange(128) // 8] * 8 + np.arange(128) % 8
    identical_pairs({"x": obs["x"], **prefix}, pmate, np.ones(128, bool), "WR2 G1")
    identical_pairs({"x": obs["x"][idx], "h": obs["h"], **final}, mate, strata == 1, "WR2 G2")
    assert correct[strata == 1].sum() <= 128
    assert 2 * (accept[strata == 1] & ~correct[strata == 1]).sum() >= accept[strata == 1].sum()
    result = {}
    for st, label in ((0, "resolved"), (1, "ambiguous")):
        take = strata == st
        n_accept = int(accept[take].sum())
        wrong = int((accept[take] & ~correct[take]).sum())
        result[label] = {
            "decisions": int(correct[take].size),
            "exact": int(correct[take].sum()),
            "accepted": n_accept,
            "accepted_wrong": wrong,
            "conditional_error": wrong / n_accept if n_accept else None,
            "wrong_bits": int(bit_wrong[take].sum()),
            "per_member_exact": correct[take].reshape(16, 8, 2).sum((1, 2)).tolist(),
            "per_member_context_exact": correct[take].reshape(16, 8, 2).sum(1).tolist(),
            "per_bit_errors": bit_wrong[take].sum((0, 1)).tolist(),
            "G1_any_exact_cue": int(old_hit[take].any(1).sum()),
            "G2_any_exact_cue": int(cue_hit[take].any(1).sum()),
            "G1_duplicate_lanes": int(
                (prefix["terminal"][idx[take], 0] == prefix["terminal"][idx[take], 1])
                .all((1, 2))
                .sum()
            ),
            "G2_duplicate_lanes": int(
                (final["terminal"][take, 0] == final["terminal"][take, 1]).all((1, 2)).sum()
            ),
            "mixed_exact_cues": int((final["mixed_cue"][take] == clean[take]).all((1, 2)).sum()),
            "stage2_first_exact": int(early_right[take].sum()),
            "stage2_repairs": int((correct[take] & ~early_right[take]).sum()),
            "stage2_losses": int((~correct[take] & early_right[take]).sum()),
        }
    errors = []
    for q, c in np.argwhere(accept & ~correct):
        weights = final["weights"][q]
        available = lane_right[q, :, c]
        errors.append(
            {
                "q": int(q),
                "context": int(c),
                "member": int(member[q]),
                "stratum": int(strata[q]),
                "prefix": int(idx[q]),
                "cue_absent": not bool(cue_hit[q].any()),
                "exact_cue_lanes": cue_hit[q].tolist(),
                "feature_correct_lanes": available.tolist(),
                "correct_lane_excluded": bool(np.any(available & (weights == 0))),
                "tie_mix_with_correct_lane": bool(available.any() and weights[0] == 0.5),
                "scores": final["scores"][q].tolist(),
                "weights": weights.tolist(),
                "first_feature_correct": bool(early_right[q, c]),
                "wrong_bits": np.flatnonzero(bit_wrong[q, c]).tolist(),
            }
        )
    g1_target = evidence["payloads"][np.arange(128) // 8] > 0
    g1_right, g1_accept, _ = feature_scores(prefix["mixed_features"], g1_target)
    assert g1_right.sum() <= 128
    assert 2 * (g1_accept & ~g1_right).sum() >= g1_accept.sum()
    result["G1"] = {
        "decisions": 256,
        "forced_exact": int(g1_right.sum()),
        "accepted": int(g1_accept.sum()),
        "accepted_wrong": int((g1_accept & ~g1_right).sum()),
    }
    return result, errors, correct


def baseline_replay(root, outputs):
    prefix = load_parent(root, {"prefix.npz": list(outputs["prefix"])})
    for key in prefix:
        assert np.array_equal(prefix[key], outputs["prefix"][key]), "G1 replay " + key
    for policy, letter in (("retain", "a"), ("restart", "b")):
        phase = "F" if root == "PB1-fixture" else "D"
        path = (
            REPO
            / f"reports/passive-branch-{letter}/raw/PB1-{letter.upper()}-{phase}"
            / root
            / "terminal.npz"
        )
        with np.load(path, allow_pickle=False) as old:
            assert set(old.files) == set(outputs[policy])
            for key in old.files:
                assert np.array_equal(old[key], outputs[policy][key]), policy + " replay " + key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    release = json.loads(args.release.read_text())
    ledger = json.loads((HERE / "ledger.json").read_text())
    assert ledger["approved"] and release["numerical_release"]
    assert release["job_id"] in {j["id"] for j in ledger["jobs"]}
    for name, digest in {**release["source_hashes"], **release["input_hashes"]}.items():
        assert sha(REPO / name) == digest, name
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    root = release["root"]
    output = Path(release["output"])
    output.mkdir(parents=True, exist_ok=False)
    par = load_parent(root, {"parameters.npz": ["W", "D", "R"]})
    obs = load_parent(root, {"observations.npz": ["x", "h", "prefix_idx"]})
    wr1 = "WR1-F" if root == "PB1-fixture" else "WR1-D" + root[-1]
    source = REPO / "reports/writer-repair/raw" / wr1
    with np.load(source / "weights.npz", allow_pickle=False) as arrays:
        corrected = arrays["W"]
    assert array_hash(corrected) == json.loads((source / "result.json").read_text())["W_hash"]
    corrected.flags.writeable = False
    custody = {k: array_hash(v) for k, v in {**par, **obs, "corrected": corrected}.items()}
    traces, counters, seals = {}, {}, {}
    for writer, w in (("cooccurrence", par["W"]), ("corrective", corrected)):
        traces[writer], counters[writer] = infer(
            w, par["D"], par["R"], obs["x"], obs["h"], obs["prefix_idx"]
        )
        for phase, arrays in traces[writer].items():
            path = output / f"{writer}-{phase}.npz"
            np.savez_compressed(path, **arrays)
            seals[path.name] = sha(path)
    save(
        output / "seal.json",
        {
            "root": root,
            "files": seals,
            "counts": counters,
            "evaluator_used_for_inference": False,
            "array_hashes": custody,
        },
    )
    # All numerical predictions have been sealed before opening labels below.
    evidence = load_parent(
        root, {"evaluator.npz": ["clean", "payloads", "member", "stratum", "mask", "twin_partner"]}
    )
    controls = load_parent(
        root, {"controls.npz": ["raw_final_features", "kv_final_features", "clean_features"]}
    )
    assert ((controls["clean_features"] >= 0) == (evidence["payloads"] > 0)).all()
    baseline_replay(root, traces["cooccurrence"])
    for q in range(256):
        observed = obs["x"][obs["prefix_idx"][q]] + obs["h"][q]
        visible = observed.any(1)
        compatible = (evidence["clean"][:, visible] == observed[visible]).all((1, 2))
        assert compatible.sum() == 1 + evidence["stratum"][q]
    scored, all_errors, rights = {}, {}, {}
    for writer, outputs in traces.items():
        for policy in ("retain", "restart"):
            label = writer + "-" + policy
            scored[label], all_errors[label], rights[label] = metrics(
                outputs[policy], outputs["prefix"], evidence, obs
            )
    comparisons = {}
    for label, a, b in (
        ("writer_restart", "corrective-restart", "cooccurrence-restart"),
        ("writer_retain", "corrective-retain", "cooccurrence-retain"),
        ("retention_corrective", "corrective-retain", "corrective-restart"),
    ):
        take = evidence["stratum"] == 0
        comparisons[label] = {
            "repairs": int((rights[a][take] & ~rights[b][take]).sum()),
            "losses": int((~rights[a][take] & rights[b][take]).sum()),
        }
    control_scores = {}
    target = evidence["payloads"][evidence["member"]] > 0
    for name in ("raw", "kv"):
        right, accept, wrong_bits = feature_scores(controls[name + "_final_features"], target)
        control_scores[name] = {}
        for st, label in ((0, "resolved"), (1, "ambiguous")):
            take = evidence["stratum"] == st
            control_scores[name][label] = {
                "exact": int(right[take].sum()),
                "accepted": int(accept[take].sum()),
                "accepted_wrong": int((accept[take] & ~right[take]).sum()),
                "wrong_bits": int(wrong_bits[take].sum()),
            }
    save(
        output / "result.json",
        {
            "root": root,
            "arms": scored,
            "comparisons": comparisons,
            "controls": control_scores,
            "twins": evidence["twin_partner"].tolist(),
        },
    )
    save(output / "errors.json", all_errors)
    save(
        output / "dag.json",
        {
            policy: {
                "template": dag(policy),
                "sources": {
                    w: {
                        "W": "parameters.npz/W"
                        if w == "cooccurrence"
                        else str(source / "weights.npz") + "/W",
                        "prefix": f"{w}-prefix.npz",
                        "terminal": f"{w}-{policy}.npz",
                    }
                    for w in traces
                },
            }
            for policy in ("retain", "restart")
        },
    )
    assert custody == {k: array_hash(v) for k, v in {**par, **obs, "corrected": corrected}.items()}
    assert all(sha(output / name) == value for name, value in seals.items())
    save(
        output / "provenance.json",
        {
            "release": sha(args.release),
            "source_commit": release["source_commit"],
            "source_hashes": release["source_hashes"],
            "input_hashes": release["input_hashes"],
            "python": platform.python_version(),
            "numpy": np.__version__,
            "torch": str(torch.__version__),
            "device": "cpu",
            "dtype": "float64",
            "threads": 1,
            "fits": 0,
            "builds": 0,
        },
    )
    print(json.dumps({"root": root, "comparisons": comparisons, "baseline_replay": "exact"}))


if __name__ == "__main__":
    main()
