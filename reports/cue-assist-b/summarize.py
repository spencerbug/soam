"""One registered read-only reduction of the four sealed cue-assist banks; no model API."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np


def read(p):
    return json.loads(p.read_text())


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(p):
    with np.load(p, allow_pickle=False) as f:
        return {k: f[k] for k in f.files}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def run():
    main = Path("/Users/spencerneilan/workspace/soam")
    c = main / "reports/cue-assist-campaign"
    release = read(c / "analysis-releases/SC1-B-R.json")
    root = Path.cwd().resolve()
    require(
        release["id"] == "SC1-B-R"
        and release["release"]
        and release["fits"] == release["new_model_calls"] == 0
        and str(root) == release["worktree"]
        and release["root_count"] == 4,
        "Release mismatch",
    )
    require(
        all(
            os.environ.get(k) == "1"
            for k in (
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
            )
        ),
        "Threads",
    )
    track = root / "reports/cue-assist-b"
    out = track / "analysis"
    out.mkdir(exist_ok=False)
    a = Path("/private/tmp/soam-cue-assist-a/reports/cue-assist-a/raw/SC1-A-D")
    b = track / "raw/SC1-B-D"
    job = read(b / "job.json")
    ajob = read(a / "attempt.json")
    require(job["status"] == ajob["status"] == "complete", "Scored jobs incomplete")
    compact = {}
    stratum_names = ("current", "history", "neither")
    for key in ("bank01", "bank02", "bank03", "bank04"):
        sd = c / "shared" / key
        shared = read(sd / "receipt.json")
        for filename, info in shared["artifacts"].items():
            require(sha(sd / filename) == info["sha256"], "Changed shared input")
        ev = load(sd / "evaluator.npz")
        obs = load(sd / "observations.npz")
        clean = load(sd / "acquisition.npz")["clean_codes"]
        mem, stratum = ev["member"], ev["stratum"]
        y = ev["payloads"][mem]
        twins = ev["twin_partner"][mem] * 24 + np.arange(len(mem)) % 24
        res = read(b / key / "scores.json")
        ares = read(a / key / "result.json")
        pre = read(b / key / "pre-score.json")
        require(
            ares["shared_receipt_sha256"]
            == res["shared_receipt_sha256"]
            == sha(sd / "receipt.json"),
            "Unpaired upstream receipt",
        )
        require(
            pre["sha256"]
            == sha(b / key / "arms.npz")
            == job["banks"][key]["artifacts"]["arms.npz"]["sha256"],
            "B predictions changed",
        )
        require(
            ares["arm_file_sha256"] == sha(a / key / "arms.npz")
            and res["shared_decoder_hash"] == shared["array_hashes"]["decoder"],
            "A prediction or decoder custody",
        )
        require(res["no_write_hashes_after"] == pre["stage_hashes"], "B no-write")
        scores = load(b / key / "arms.npz")
        scores.update(load(a / key / "arms.npz"))
        per = {}
        for source, arm_result in ((res["metrics"], "B"), (ares["scores"], "A")):
            for arm, by in source.items():
                logits = scores[arm + "_logits"]
                completion = scores[arm + "_completion"]
                chosen = logits >= 0
                correct = (chosen == (y > 0)).all(-1)
                accept = abs(logits).min(-1) >= 0.5
                cue = obs["x"] + obs["h"] if arm.endswith("union") else obs["x"]
                identical = (cue == cue[twins]).all((1, 2))
                for v in (completion, logits):
                    require(
                        v[identical].tobytes() == v[twins[identical]].tobytes(),
                        "Identical input/receiver",
                    )
                fields = {}
                for i, label in enumerate(stratum_names):
                    z = by[label]
                    take = stratum == i
                    success = correct[take]
                    accepted = accept[take]
                    bykey = success.reshape(16, 8, 2).sum((1, 2))
                    require(
                        z["queries"] == 256
                        and z["exact"] == int(success.sum())
                        and z["accepted"] == int(accepted.sum())
                        and z["accepted_wrong"] == int((~success & accepted).sum())
                        and z["bit_errors"] == int((chosen[take] != (y[take] > 0)).sum())
                        and z["exact_cue_rows"]
                        == int((completion[take] == clean[mem[take]]).all((1, 2)).sum())
                        and bykey.tolist() == [r["exact"] for r in z["by_member"]],
                        "Scoring mismatch",
                    )
                    perkey = bykey.tolist()
                    fields[label] = {
                        k: z[k]
                        for k in (
                            "queries",
                            "exact",
                            "bit_errors",
                            "accepted",
                            "accepted_correct",
                            "accepted_wrong",
                            "abstained",
                            "wrong_among_accepted",
                            "exact_cue_rows",
                            "cue_rows",
                            "wrong_missing_groups",
                            "missing_groups",
                            "committed_wrong_missing",
                            "uncommitted_missing",
                            "risk_pass",
                            "coverage_pass",
                        )
                    }
                    fields[label].update(
                        worst_exact_16=min(perkey),
                        worst_members=np.flatnonzero(bykey == min(perkey)).tolist(),
                        member_exact=perkey,
                    )
                per[arm] = fields
        pairs = {}
        for ca, ref in (
            ("kv_union", "raw_union"),
            ("kv_union", "kv_x"),
            ("kv_x", "raw_x"),
            ("raw_union", "raw_x"),
            ("kv_union", "ph_full_union"),
        ):
            hit = (scores[ca + "_logits"] >= 0) == (y > 0)
            old = (scores[ref + "_logits"] >= 0) == (y > 0)
            pairs[f"{ca}_vs_{ref}"] = {}
            for i, s in enumerate(stratum_names):
                take = stratum == i
                wins = (hit[take].all(-1) & ~old[take].all(-1)).reshape(16, 8, 2)
                losses = (old[take].all(-1) & ~hit[take].all(-1)).reshape(16, 8, 2)
                d = wins.sum((1, 2)) - losses.sum((1, 2))
                vals = {
                    "opportunity": int((~old[take].all(-1)).sum()),
                    "repairs": int(wins.sum()),
                    "losses": int(losses.sum()),
                    "net": int(d.sum()),
                    "worst_member_delta": int(d.min()),
                    "per_member_net": d.tolist(),
                    "per_member_context_net": (wins.sum(1) - losses.sum(1)).tolist(),
                    "bit_error_delta": int((~hit[take]).sum() - (~old[take]).sum()),
                }
                pairs[f"{ca}_vs_{ref}"][s] = vals
                if f"{ca}_vs_{ref}" in res["paired"]:
                    original = res["paired"][f"{ca}_vs_{ref}"][s]
                    require(
                        all(
                            original[k] == vals[k]
                            for k in ("repairs", "losses", "net", "bit_error_delta")
                        ),
                        "Paired mismatch",
                    )
        compact[key] = {
            "metrics": per,
            "pairs": pairs,
            "shared_sha": sha(sd / "receipt.json"),
            "b_shared_decoder_digest": res["shared_decoder_hash"],
            "b_pre_score": pre["sha256"],
            "a_pre_score": ares["arm_file_sha256"],
            "b_ops": res["costs"],
            "A_W_bytes": ares["W_bytes"],
            "table_bytes": res["stage1_persistent_bytes"],
            "decoder_bytes": shared["decoder_bytes"],
            "clean_anchor": res["cached_clean_exact_per_context"],
            "generator_proposals": {
                "pairs": shared["pair_proposals"],
                "payloads": shared["payload_proposals"],
            },
        }
    uncertainty = {}
    for s in stratum_names:
        for arm in ("kv_union", "raw_union", "kv_x", "raw_x", "ph_full_union"):
            by = [compact[k]["metrics"][arm][s]["exact"] for k in compact]
            uncertainty[f"{s}/{arm}"] = {
                "root_counts": by,
                "min_max": [min(by), max(by)],
                "leave_one_root_out_mean_hits": [(sum(by) - x) / 3 for x in by],
            }
    output = {
        "banks": compact,
        "uncertainty": uncertainty,
        "new_builds": 0,
        "new_model_calls": 0,
        "script_sha256": sha(Path(__file__)),
        "analysis_release_sha256": sha(c / "analysis-releases/SC1-B-R.json"),
    }
    path = out / "evidence.json"
    path.write_text(
        json.dumps(output, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n"
    )
    require(path.stat().st_size <= release["artifact_bytes"], "Artifact cap")


if __name__ == "__main__":
    run()
