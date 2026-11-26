"""One PB1-A-R arithmetic pass over sealed responses; no model imports or model calls."""

import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
CAMPAIGN = Path("/Users/spencerneilan/workspace/soam/reports/passive-branch-campaign")
COLD = Path("/private/tmp/soam-passive-branch-b/reports/passive-branch-b/raw/PB1-B-D")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def dump(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, allow_nan=False, indent=1, sort_keys=True)
        f.write("\n")


def ar(path):
    with np.load(path, allow_pickle=False) as f:
        return {k: f[k] for k in f}


def sealed(path, expected):
    if sha(path) != expected:
        raise ValueError(f"Wrong input: {path}")
    return ar(path)


def main():
    report = {}
    net = []
    for number in range(1, 5):
        root = f"PB1-bank{number:02}"
        sd = CAMPAIGN / "shared" / root
        sr = read(sd / "receipt.json")
        shared = {
            n: sealed(sd / (n + ".npz"), sr["artifacts"][n + ".npz"]["sha256"])
            for n in ("prefix", "controls", "observations", "evaluator")
        }
        arms, summaries, errors = {}, {}, {}
        for label, directory in (("warm", HERE / "raw" / "PB1-A-D"), ("cold", COLD)):
            job = read(directory / "job.json")
            if (
                job["shared_receipts"][root] != sha(sd / "receipt.json")
                or job["status"] != "complete"
            ):
                raise ValueError("Input scope")
            arms[label] = sealed(
                directory / root / "terminal.npz", job["banks"][root]["terminal_sha256"]
            )
            summaries[label] = read(directory / root / "result.json")
            errors[label] = read(directory / root / "errors.json")
        o, e, pre, ctrl = (shared[k] for k in ("observations", "evaluator", "prefix", "controls"))
        p, m, s = e["member"] * 8 + e["mask"], e["member"], e["stratum"]
        if not np.array_equal(p, o["prefix_idx"]):
            raise ValueError("Prefix map")
        truth = e["payloads"][m] > 0
        preds = {k: v["mixed_features"] for k, v in arms.items()}
        preds.update(
            first=pre["mixed_features"][p],
            raw_first=ctrl["raw_first_features"][p],
            lookup_first=ctrl["kv_first_features"][p],
            raw=ctrl["raw_final_features"],
            lookup=ctrl["kv_final_features"],
        )
        exact = {k: ((v >= 0) == truth).all(-1) for k, v in preds.items()}
        bank = {}
        for level, tag in ((0, "resolved"), (1, "ambiguous")):
            take = s == level
            metrics = {}
            for k, v in preds.items():
                ok = exact[k][take]
                ac = abs(v[take]).min(-1) >= 0.5
                metrics[k] = [
                    int(ok.sum()),
                    int(((v[take] >= 0) != truth[take]).sum()),
                    int(ac.sum()),
                    int((ac & ~ok).sum()),
                ]
            benefit = exact["warm"][take] & ~exact["cold"][take]
            harm = exact["cold"][take] & ~exact["warm"][take]
            w = arms["warm"]
            b = arms["cold"]
            same = (w["mixed_features"][take] == b["mixed_features"][take]).all(-1)
            clean = e["clean"][m]
            changes = {}
            for k, v in arms.items():
                rr = summaries[k]["metrics"][tag]
                if [rr["exact"], rr["wrong_bits"], rr["accepted"], rr["accepted_wrong"]] != metrics[
                    k
                ]:
                    raise ValueError("Score replay")
                changes[k] = {
                    key: rr[key]
                    for key in (
                        "G1_any_exact_cue",
                        "G2_any_exact_cue",
                        "G1_duplicate_lanes",
                        "G2_duplicate_lanes",
                        "fusion_ties",
                        "mixed_exact_cues",
                        "stage2_first_exact",
                        "stage2_repairs",
                        "stage2_losses",
                        "feature_state_changed_bits",
                        "per_member_context_exact",
                    )
                }
                index = [q for q in errors[k] if q["stratum"] == level]
                changes[k]["accepted_wrong_categories"] = {
                    name: sum(fn(q) for q in index)
                    for name, fn in {
                        "prior_cue_absent": lambda q: not any(q["prior_exact_lanes"]),
                        "cue_lost": lambda q: (
                            any(q["prior_exact_lanes"]) and not any(q["terminal_exact_cue_lanes"])
                        ),
                        "both_terminal_cues_wrong": lambda q: (
                            not any(q["terminal_exact_cue_lanes"])
                        ),
                        "both_terminal_features_wrong": lambda q: (
                            not any(q["feature_correct_lanes"])
                        ),
                        "correct_lane_discarded": lambda q: q["correct_lane_excluded"],
                        "tie_mixed_away_correct": lambda q: q["tie_merge_lost_correct_lane"],
                        "feature_damaged_any_lane_bit": lambda q: any(
                            q["stage2_flipped_correct_to_wrong"]
                        ),
                    }.items()
                }
            old = ((pre["terminal"][p] == clean[:, None]).all((2, 3))).any(1)
            now = {k: (v["terminal"] == clean[:, None]).all((2, 3)).any(1) for k, v in arms.items()}

            def strata_counts(mask):
                return [
                    int((mask & v[take, None]).sum())
                    for v in (old, now["warm"] & ~now["cold"], now["cold"] & ~now["warm"])
                ]

            by_item = (benefit.astype(int) - harm).reshape(16, 8, 2).sum(1)
            bank[tag] = {
                "scores": metrics,
                "repairs": int(benefit.sum()),
                "losses": int(harm.sum()),
                "member_context_net": by_item.tolist(),
                "member_net": by_item.sum(1).tolist(),
                "worst_member_net": int(by_item.sum(1).min()),
                "headroom": int((~exact["cold"][take]).sum()),
                "identical_final_feature_vectors": int(same.sum()),
                "trajectories": changes,
                "repairs_with_G1_true_cue_warm_only_G2_cold_only_G2": strata_counts(benefit),
                "losses_with_G1_true_cue_warm_only_G2_cold_only_G2": strata_counts(harm),
            }
        bank["clean_exact"] = int(
            ((ctrl["clean_features"] >= 0) == (e["payloads"] > 0)).all(-1).sum()
        )
        rs = bank["resolved"]
        d = rs["repairs"] - rs["losses"]
        net.append(d)
        bank["guards"] = {
            "positive": d > 0,
            "margin13": d >= 13,
            "bit": rs["scores"]["warm"][1] <= rs["scores"]["cold"][1],
            "member": rs["worst_member_net"] >= -1,
            "coverage": rs["scores"]["warm"][2] >= 231,
            "risk_resolved": rs["scores"]["warm"][3] <= 12,
            "risk_ambiguous": bank["ambiguous"]["scores"]["warm"][3] <= 12,
            "clean": bank["clean_exact"] == 32,
        }
        if number == 1 and errors["warm"]:
            item = next((q for q in errors["warm"] if q["stratum"] == 0), errors["warm"][0])
            q, c, pp = item["q"], item["context"], item["prefix"]
            bit = item["wrong_output_bits"][0]
            trace = {
                "indexed": item,
                "feature_bit": bit,
                "target": int(truth[q, c, bit]),
                "visible_groups": np.flatnonzero(o["x"][pp].any(-1)).tolist(),
                "late_observations": np.argwhere(o["h"][q]).tolist(),
                "feature_margin": float(abs(preds["warm"][q, c]).min()),
                "feature_output": float(preds["warm"][q, c, bit]),
                "G1_pivot": int(pre["pivot"][pp]),
                "G1_seeds": pre["categories"][pp].tolist(),
                "G1_terminal": pre["states"][pp, :, -1].tolist(),
                "G2_pivot": int(w["pivot"][q]),
                "G2_seeds": w["categories"][q].tolist(),
                "G2_support": w["support_fields"][q].tolist(),
                "G2_states": w["states"][q].tolist(),
                "G2_drive": w["drive"][q, :, c, bit].tolist(),
                "G2_fields": w["feature_fields"][q, :, c, :, bit].tolist(),
                "G2_feature_states": w["feature_states"][q, :, c, :, bit].tolist(),
                "cold_exact": bool(exact["cold"][q, c]),
                "lookup_exact": bool(exact["lookup"][q, c]),
            }
            bank["worked_error"] = trace
        report[root] = bank
    report["net"] = net
    report["leave_one_out_mean_net"] = [(sum(net) - x) / 3 for x in net]
    dump(HERE / "paired.json", report)
    assert (HERE / "paired.json").stat().st_size < 2**20


if __name__ == "__main__":
    main()
