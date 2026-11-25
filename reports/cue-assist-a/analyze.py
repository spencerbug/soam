"""One released postprocessing job. Read sealed outputs only; no receiver or cue-memory evaluations."""
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from soam.cue_assist_common import file_info, paired_scores

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAIN = Path("/Users/spencerneilan/workspace/soam")
BRAW = Path("/private/tmp/soam-cue-assist-b/reports/cue-assist-b/raw/SC1-B-D")
ARAW = HERE / "raw/SC1-A-D"
SHARED = MAIN / "reports/cue-assist-campaign/shared"
CA = ("current","history")
STRATA = (*CA,"neither")


def read(path):
    return json.loads(path.read_text())


def main():
    release=read(MAIN / "reports/cue-assist-campaign/analysis-releases/SC1-A-R.json")
    assert release["id"]=="SC1-A-R" and release["release"] and release["fits"]==release["new_model_calls"]==0
    assert Path.cwd().resolve()==ROOT==Path(release["worktree"])
    out=HERE/"paired-evidence.json"
    assert not out.exists()
    aa=read(ARAW/"attempt.json")
    ba=read(BRAW/"job.json")
    assert aa["status"]==ba["status"]=="complete"
    result={}
    for root in aa["roots"]:
        af,bf=ARAW/root,BRAW/root
        a=read(af/"result.json"); b=read(bf/"scores.json")
        assert file_info(af/"arms.npz")["sha256"]==a["arm_file_sha256"]
        assert file_info(bf/"arms.npz")["sha256"]==read(bf/"pre-score.json")["sha256"]
        rr=read(SHARED/root/"receipt.json")
        assert file_info(SHARED/root/"receipt.json")["sha256"]==a["shared_receipt_sha256"]==b["shared_receipt_sha256"]
        assert a["upstream_array_hashes"]==b["shared_array_hashes"]==rr["array_hashes"]
        assert file_info(SHARED/root/"evaluator.npz")==rr["artifacts"]["evaluator.npz"]
        with np.load(SHARED/root/"evaluator.npz",allow_pickle=False) as f:
            y,ids,st=(f[k] for k in ("payloads","member","stratum"))
        with np.load(af/"arms.npz",allow_pickle=False) as av, np.load(bf/"arms.npz",allow_pickle=False) as bv:
            candidate=av["ph_full_union_logits"]
            refs={"one_union":av["ph_one_union_logits"],"full_x":av["ph_full_x_logits"],
                  "raw_union":bv["raw_union_logits"],"kv_union":bv["kv_union_logits"]}
            pairs={key:paired_scores(candidate,v,y,ids,st) for key,v in refs.items()}
        assert pairs["one_union"]==a["full_vs_one"]["union"]
        panel={k:{st:{name:rec[st][name] for name in ("exact","bit_errors","accepted","accepted_wrong","abstained",
                 "exact_cue_rows","wrong_missing_groups","committed_wrong_missing","wrong_among_accepted")}
                 for st in STRATA} for k,rec in (a["scores"]|b["metrics"]).items()}
        gs={}
        for k in ("one_union","raw_union"):
            p=pairs[k]
            gs[k]={"history_net":p["history"]["net"],"at_least_13":p["history"]["net"]>=13,
                   "positive":p["history"]["net"]>0,
                   "nonincreasing_bits":{s:p[s]["bit_error_delta"]<=0 for s in CA},
                   "adverse_keys":{s:[i for i,d in enumerate(p[s]["by_member_net"]) if d < -1] for s in CA},
                   "worst_key_delta":{s:min(p[s]["by_member_net"]) for s in CA}}
        rec=panel["ph_full_union"]
        both=all(g["at_least_13"] for g in gs.values())
        positive=all(g["positive"] for g in gs.values())
        bit_key=all(all(g["nonincreasing_bits"].values()) and not any(g["adverse_keys"].values()) for g in gs.values())
        practical={s: {"coverage":rec[s]["accepted"]>=231 if s!="neither" else None,
                        "accepted_wrong":rec[s]["accepted_wrong"]<=12} for s in STRATA}
        result[root]={"guards":gs,"same_margin":both,"both_positive":positive,"bit_key_guards":bit_key,
                      "practical":practical,"panel":panel,"pairs":pairs,"curves":a["loop_metrics"],"counts":a["counts"],
                      "source_receipt":a["shared_receipt_sha256"]}
    joint=sum(b["same_margin"] for b in result.values())>=3 and all(b["both_positive"] and b["bit_key_guards"] for b in result.values())
    sens={}
    for roots in combinations(result,3):
        selected=[result[r] for r in roots]
        sens[",".join(roots)]={k:float(np.mean([b["guards"][k]["history_net"] for b in selected])) for k in ("one_union","raw_union")}
    with out.open("x") as f:
        json.dump(dict(joint=joint,leave_one_out_mean_net=sens,banks=result),f,sort_keys=True,indent=1,allow_nan=False)
        f.write("\n")
    assert out.stat().st_size<release["artifact_bytes"]


if __name__=="__main__":
    main()
