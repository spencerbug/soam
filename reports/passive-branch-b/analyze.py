"""PB1-B-R sealed-output reduction. No SOAM model imports, builds or forward calls."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(p):
    return json.loads(p.read_text())


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def arrays(p, fields=None):
    with np.load(p, allow_pickle=False) as f:
        return {k: f[k] for k in (f.files if fields is None else fields)}


def evaluate(v, y):
    good = (v >= 0) == (y >= 0)
    hit = good.all(-1)
    accepted = abs(v).min(-1) >= 0.5
    return {
        "exact": int(hit.sum()),
        "n": hit.size,
        "wrong_bits": int((~good).sum()),
        "accepted": int(accepted.sum()),
        "accepted_wrong": int((~hit & accepted).sum()),
        "abstained": int((~accepted).sum()),
        "by_member": hit.reshape(16, -1).sum(1).tolist(),
    }


def paired(v, ref, y):
    a = (v >= 0) == (y >= 0)
    b = (ref >= 0) == (y >= 0)
    wins = a.all(-1) & ~b.all(-1)
    harm = ~a.all(-1) & b.all(-1)
    diff = (wins.astype(int) - harm).reshape(16, -1, 2)
    return {
        "opportunities": int((~b.all(-1)).sum()),
        "repairs": int(wins.sum()),
        "losses": int(harm.sum()),
        "net": int(diff.sum()),
        "bit_error_delta": int((~a).sum() - (~b).sum()),
        "member_delta": diff.sum((1, 2)).tolist(),
        "member_context_delta": diff.sum(1).tolist(),
        "worst_member_delta": int(diff.sum((1, 2)).min()),
    }


def error_summary(errors, stage):
    e = [x for x in errors if x["stratum"] == stage]
    return {
        "denominator": len(e),
        "no_correct_prior_cue": sum(not any(x["prior_exact_lanes"]) for x in e),
        "lost_previously_exact_cue": sum(
            any(x["prior_exact_lanes"]) and not any(x["terminal_exact_cue_lanes"]) for x in e
        ),
        "no_correct_terminal_cue": sum(not any(x["terminal_exact_cue_lanes"]) for x in e),
        "no_correct_lane_features": sum(not any(x["feature_correct_lanes"]) for x in e),
        "correct_lane_excluded": sum(x["correct_lane_excluded"] for x in e),
        "tie_lost_correct_lane": sum(x["tie_merge_lost_correct_lane"] for x in e),
        "any_correct_bit_harmed_at_feature_stage": sum(
            any(x["stage2_flipped_correct_to_wrong"]) for x in e
        ),
    }


def example(e, t, prefix, ob, ev):
    i, c, p, m = e["q"], e["context"], e["prefix"], e["member"]
    twin = int(ev["twin_partner"][m])
    selected = np.asarray(e["weights"]) > 0
    return {
        "error": e,
        "twin": twin,
        "matched_twin_q": twin * 16 + 8 * e["stratum"] + e["mask"],
        "first_groups": np.flatnonzero(ob["x"][p].any(1)).tolist(),
        "late_groups": np.flatnonzero(ob["h"][i].any(1)).tolist(),
        "first_pivot": int(prefix["pivot"][p]),
        "first_seeds": prefix["categories"][p].tolist(),
        "late_pivot": int(t["pivot"][i]),
        "late_seeds": t["categories"][i].tolist(),
        "preseed": t["preseed"][i].tolist(),
        "sweep_states": t["states"][i].tolist(),
        "true_cue": (1 + ev["clean"][m].argmax(1)).tolist(),
        "truth": ev["payloads"][m, c].tolist(),
        "per_step_wrong_bits": [
            ((t["feature_states"][i, l, c, 1:] >= 0) != (ev["payloads"][m, c] > 0)).sum(-1).tolist()
            for l in range(2)
        ],
        "selected_lanes": np.flatnonzero(selected).tolist(),
        "min_margin": float(abs(t["mixed_features"][i, c]).min()),
        "output_signs": np.where(t["mixed_features"][i, c] >= 0, 1, -1).tolist(),
    }


def main():
    base = Path.cwd().resolve()
    main_tree = Path("/Users/spencerneilan/workspace/soam")
    campaign = main_tree / "reports/passive-branch-campaign"
    release_path = campaign / "analysis-releases/PB1-B-R.json"
    release = read(release_path)
    need(
        release["job_id"] == "PB1-B-R"
        and release["builds"] == 0
        and base == Path("/private/tmp/soam-passive-branch-b")
        and all(
            os.environ.get(k) == "1"
            for k in (
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        ),
        "Invalid analysis environment",
    )
    own = base / "reports/passive-branch-b"
    output = own / "analysis"
    output.mkdir(exist_ok=False)
    raw = {
        "cold": own / "raw/PB1-B-D",
        "warm": Path("/private/tmp/soam-passive-branch-a/reports/passive-branch-a/raw/PB1-A-D"),
    }
    jobs = {arm: read(p / "job.json") for arm, p in raw.items()}
    dag = read(raw["cold"] / "dag.json")
    # A cold sensory terminal may depend on x and h, never on the earlier inferred state.
    for ident, node in dag.items():
        need(all(dag[k]["id"] < node["id"] for k in node["parents"]), "Cyclic graph")
        if ident.startswith("G2"):
            need(
                not any(k.startswith("G1") for k in node["parents"]),
                "Earlier inference leaked into restart",
            )
    banks = {}
    for bank in ("PB1-bank01", "PB1-bank02", "PB1-bank03", "PB1-bank04"):
        sd = campaign / "shared" / bank
        receipt = read(sd / "receipt.json")
        need(receipt["status"] == "complete" and receipt["clean_exact"] == 32, "Shared status")
        for name, info in receipt["artifacts"].items():
            need(sha(sd / name) == info["sha256"], "Shared custody " + name)
        ev = arrays(sd / "evaluator.npz")
        ob = arrays(sd / "observations.npz")
        prefix = arrays(
            sd / "prefix.npz",
            [
                "pivot",
                "categories",
                "terminal",
                "mixed_features",
                "feature_states",
                "weights",
                "visit",
            ],
        )
        controls = arrays(sd / "controls.npz")
        param = arrays(sd / "parameters.npz", ["R"])
        ob["prefix_idx"]
        member = ev["member"]
        s = ev["stratum"]
        y = ev["payloads"][member]
        allterms = {}
        results = {}
        err = {}
        row = {
            "reference": receipt["control_scores"],
            "counts": receipt["counts"],
            "first": receipt["first_shared_scores"],
            "policy": {},
            "controls_first_to_last": {},
            "pairs": {},
            "traces": {},
            "coupling_nonzero": np.count_nonzero(param["R"], axis=(1, 2)).tolist(),
            "prefix_nochange_visits": int((prefix["visit"] == 0).sum()),
            "prefix_changes": int((prefix["visit"] > 0).sum()),
            "shared_receipt_sha256": sha(sd / "receipt.json"),
        }
        for a, p in raw.items():
            j = jobs[a]
            d = p / bank
            need(
                j["status"] == "complete"
                and j["shared_receipts"][bank] == row["shared_receipt_sha256"],
                "Unpaired bank",
            )
            for fn in (
                "terminal.npz",
                "result.json",
                "errors.json",
                "seal.json",
                "counts.npy",
                "first-errors.json",
            ):
                need(
                    sha(d / fn) == j["artifacts"][bank + "/" + fn]["sha256"],
                    "Unsealed policy output",
                )
            results[a] = read(d / "result.json")
            seal = read(d / "seal.json")
            need(
                seal["inference_used_G1_terminals"] == (a == "warm")
                and not seal["inference_used_evaluator"]
                and results[a]["counts"] == [256, 1024, 4096, 1024, 512, 4096],
                "Unequal access/compute",
            )
            t = allterms[a] = arrays(d / "terminal.npz")
            err[a] = read(d / "errors.json")
            terr = read(d / "first-errors.json")
            need(len(terr) == row["first"]["accepted_wrong"], "First error index count")
            row["policy"][a] = {}
            for si, label in enumerate(("resolved", "ambiguous")):
                take = s == si
                metrics = results[a]["metrics"][label]
                v = t["mixed_features"][take]
                truth = y[take]
                sc = evaluate(v, truth)
                need(
                    all(
                        sc[k] == metrics[k]
                        for k in ("exact", "wrong_bits", "accepted", "accepted_wrong")
                    )
                    and sc["by_member"] == metrics["per_member_exact"],
                    "Invalid scores",
                )
                firstmix = np.einsum(
                    "ql,qlcb->qcb", t["weights"][take], t["feature_states"][take, :, :, 1]
                )
                effect = paired(v, firstmix, truth)
                need(
                    effect["repairs"] == metrics["stage2_repairs"]
                    and effect["losses"] == metrics["stage2_losses"],
                    "Feature disagreement",
                )
                current = t["visit"][take]
                support = t["preseed"][take]
                distinct = int(np.any(support[:, 0] != support[:, 1], axis=1).sum())
                row["policy"][a][label] = {
                    "scores": sc,
                    "stage2": effect,
                    "frozen": metrics,
                    "error_causes": error_summary(err[a], si),
                    "preseed_distinct": distinct,
                    "cue_updates_changed": int((current > 0).sum()),
                    "cue_updates_unchanged": int((current == 0).sum()),
                }
                need(
                    row["policy"][a][label]["error_causes"]["denominator"] == sc["accepted_wrong"],
                    "Error inventory incomplete",
                )
                if a == "cold" and bank == "PB1-bank01":
                    ex = next((e for e in err[a] if e["stratum"] == si), None)
                    if ex is not None:
                        row["traces"][label] = example(ex, t, prefix, ob, ev)
        for label, si in (("resolved", 0), ("ambiguous", 1)):
            take = s == si
            cold = allterms["cold"]["mixed_features"][take]
            warm = allterms["warm"]["mixed_features"][take]
            row["pairs"][label] = {
                "warm_vs_cold": paired(warm, cold, y[take]),
                "lookup_vs_cold": paired(controls["kv_final_features"][take], cold, y[take]),
                "cold_vs_raw": paired(cold, controls["raw_final_features"][take], y[take]),
                "incoming_equal_on_unseeded_three": int(
                    (
                        allterms["warm"]["states"][take, :, 0]
                        == allterms["cold"]["states"][take, :, 0]
                    )
                    .all((1, 2))
                    .sum()
                ),
            }
        for k in ("raw_first", "kv_first", "raw_final", "kv_final", "clean"):
            v = controls[k + "_features"]
            initial = controls[k + "_feature_states"][:, :, 1]
            yt = (
                ev["payloads"]
                if k == "clean"
                else y
                if k.endswith("final")
                else ev["payloads"][np.repeat(np.arange(16), 8)]
            )
            splits = (
                {"clean": np.ones(16, bool)}
                if k == "clean"
                else (
                    {"resolved": s == 0, "ambiguous": s == 1}
                    if k.endswith("final")
                    else {"first": np.ones(128, bool)}
                )
            )
            row["controls_first_to_last"][k] = {}
            for group, take in splits.items():
                early = evaluate(initial[take], yt[take])
                late = evaluate(v[take], yt[take])
                row["controls_first_to_last"][k][group] = {
                    "first": early,
                    "terminal": late,
                    "changed_bit_signs": int(((v[take] >= 0) != (initial[take] >= 0)).sum()),
                }
        banks[bank] = row
    net = [b["pairs"]["resolved"]["warm_vs_cold"]["net"] for b in banks.values()]
    content = {
        "banks": banks,
        "leave_one_bank_out_mean_net_resolving": [(sum(net) - n) / 3 for n in net],
        "script_sha256": sha(Path(__file__)),
        "release_sha256": sha(release_path),
        "builds": 0,
        "model_calls": 0,
    }
    p = output / "evidence.json"
    p.write_text(json.dumps(content, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
    need(p.stat().st_size <= release["artifact_bytes"], "Analysis artifact ceiling")


if __name__ == "__main__":
    main()
