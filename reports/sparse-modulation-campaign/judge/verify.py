"""SM1-JUDGE-VERIFY-01. Four ordinary selected-checkpoint replays, zero fits."""
import hashlib
import json
import os
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import torch

base = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(base))
from soam.capacity.models import fingerprint
from soam.sparse_modulation.track_a import Addressed
from soam.sparse_modulation.track_b import SparseB

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
assert all(os.environ[key] == "1" for key in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
))
read = lambda p: json.loads(p.read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
digest = lambda p: sha(p.read_bytes())
d = {t:base / "reports" / ("sparse-modulation-" + t.lower()) for t in ("A","B")}
arch = {t:p / "archive" for t,p in d.items()}
src = {t:read(p / "source.json") for t,p in arch.items()}
led = {t:read(p / "ledger.json") for t,p in arch.items()}
cfg = led["A"]["config"]
assert set(cfg) == set(led["B"]["config"])
assert [k for k in cfg if cfg[k] != led["B"]["config"][k]] == ["fixture_root"]
assert src["A"]["hashes"] == src["B"]["hashes"]
finger = sha(json.dumps(src["A"]["hashes"],sort_keys=True).encode())
assert finger == src["A"]["fingerprint"] == src["B"]["fingerprint"]
assert finger == "dc659e6916287b00ad8101994b0305b36ea604625f35b2f4324f74311e57f317"
for t, lockname, lockhash in [
    ("A","submission-lock.json","793b540c05547c8d17efd7b1b2e5d17cdbfd5ebeabb530bb035af49c18f1f11e"),
    ("B","lock.json","dff2f35a1bd39a86f6922b818e56f5d26c9764d0c541ba788cbd54c8e049228c")
]:
    lockpath = d[t] / lockname
    assert digest(lockpath) == lockhash
    for f,info in read(lockpath)["files"].items():
        p = (d[t] if t == "A" else base) / f
        assert p.stat().st_size == info["bytes"] and digest(p) == info["sha256"], p
    for f,s in src[t]["hashes"].items():
        assert digest(arch[t] / "source" / f) == s and digest(base / f) == s
    assert all(r["status"] == "complete" for r in led[t]["trials"].values())


def equal(a,b):
    if torch.is_tensor(a):
        return isinstance(b,torch.Tensor) and a.dtype == b.dtype and torch.equal(a,b)
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys() == b.keys() and all(equal(v,b[k]) for k,v in a.items())
    if isinstance(a,(list,tuple)):
        return type(a) is type(b) and len(a)==len(b) and all(equal(u,v) for u,v in zip(a,b))
    return a == b


repeat_files = {}
for t in arch:
    for p in arch[t].glob("*-repeat-*"):
        orig = arch[t] / p.name.replace("-repeat-","-")
        files = lambda path: sorted(f.name for f in path.iterdir() if f.suffix in (".npz",".pt",".npy"))
        assert files(p) == files(orig) and files(p)
        for name in files(p):
            a,b = p/name,orig/name
            if name.endswith(".pt"):
                assert equal(torch.load(a,weights_only=True,map_location="cpu"),
                             torch.load(b,weights_only=True,map_location="cpu")), name
            elif name.endswith(".npy"):
                assert np.array_equal(np.load(a),np.load(b)), name
            else:
                with np.load(a) as u,np.load(b) as v:
                    assert set(u.files)==set(v.files) and all(np.array_equal(u[k],v[k]) for k in u.files), name
        if "compile" not in p.name:
            assert read(p/"result.json")["fit"]["history"] == read(orig/"result.json")["fit"]["history"]
        repeat_files[p.name] = len(files(p))


def rng(*parts):
    h = hashlib.sha256("/".join(map(str,("gcap-dev-v1",*parts))).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8],"little") % 2**63)


def inputs(root):
    gen = rng(root,"patterns")
    bank = []
    while len(bank) < 24:
        x = 2 * gen.integers(0,2,size=16) - 1
        if all((x != b).sum() >= 6 for b in bank):
            bank.append(x)
    bank = np.array(bank,dtype=np.float64)
    coords = np.array(list(combinations(range(16),4)))
    ms, xs = [],[]
    for i, target in enumerate(bank):
        order = rng(root,i,"mask_partition").permutation(len(coords))
        train = rng(root,i,"train","masks").choice(order[:600],32,replace=False)
        dev = rng(root,i,"validation","masks").choice(order[600:1200],32,replace=False)
        screen = rng(root,i,"screen","masks").choice(order[1200:],64,replace=False)
        assert len(set(train)|set(dev)|set(screen)) == 128
        ms.extend(screen)
        x = np.tile(target,(64,1))
        x[np.arange(64)[:,None],coords[screen]] = 0
        xs.extend(x)
    return bank,np.array(xs),np.array(ms)


def exacts(pred,b,y):
    wrong = (pred >= 0) != (b[y] > 0)
    dis = np.square(pred[:,None,:] - b).sum(2)
    closest = dis == dis.min(1,keepdims=True)
    identity = closest[np.arange(len(y)),y] & (closest.sum(1)==1)
    ok = ~wrong.any(1)
    return wrong,ok,int(identity.sum())


def jaccard(rs,ys):
    bit = np.left_shift(np.uint64(1),rs.astype(np.uint64))
    sets = np.bitwise_or.reduce(bit,axis=1)
    sums = np.zeros(2)
    counts = np.zeros(2)
    for j in range(len(rs)-1):
        common = np.bitwise_count(sets[j] & sets[j+1:]).astype(float)
        sim = common/(2 * rs.shape[1] - common)
        same = ys[j]==ys[j+1:]
        sums += [sim[same].sum(),sim[~same].sum()]
        counts += [same.sum(), (~same).sum()]
    return (sums/counts).tolist()


@torch.inference_mode()
def ordinary_replay(model,selected,queries,arrays):
    model.load_state_dict(torch.load(selected,weights_only=True,map_location="cpu"))
    before = fingerprint(model)
    for i,x in enumerate(torch.from_numpy(queries)):
        logits,extra = model(x[None,:],diagnostics=True)
        assert logits.dtype == torch.float64 and logits.device.type == "cpu"
        assert np.array_equal(logits[0].numpy(),arrays["logits"][i]), (selected,i,"logits")
        for field in ("routes","content_active","controller_active","content_nonzero","controller_nonzero"):
            assert np.array_equal(extra[field][0].numpy(),arrays[field][i]), (selected,i,field)
    assert before == fingerprint(model)
    return before


output = {"source":finger,"commits":{t:s["commit"] for t,s in src.items()},"fits":0,
          "repeat_file_counts":repeat_files,"replayed":[],"roots":{}}
for root in cfg["roots"]:
    bank,queries,masks = inputs(root)
    trials = {}
    for t in arch:
        for key,cell in led[t]["trials"].items():
            if cell["phase"] != "screen" or cell["root"] != root or cell["kind"] == "compiler":
                continue
            n,method = cell["load"],cell["method"]
            path = arch[t]/key
            rec = read(path/"result.json")
            ys = np.arange(n).repeat(64)
            xs = queries[:len(ys)]
            assert rec["source_fingerprint"] == finger and rec["source_commit"] == src[t]["commit"]
            if rec["fit"]:
                h = rec["fit"]["history"]
                assert [r["update"] for r in h] == list(range(0,1201,50))
                assert min(h,key=lambda v:v["loss"])["update"] == rec["fit"]["selected_update"]
            case = {}
            for mode,receipt in rec["evaluations"].items():
                assert receipt["no_write"] and receipt["screen_cues_hash"] == sha(xs.tobytes())
                with np.load(path/(mode+".npz")) as f:
                    ar = {k:f[k] for k in f.files}
                assert np.array_equal(ar["mask_id"],masks[:len(ys)]) and np.array_equal(ar["target_id"],ys)
                pred = ar["prediction"]
                assert np.isfinite(pred).all()
                wrong,ok,idhits = exacts(pred,bank[:n],ys)
                hard = ok.reshape(n,64).sum(1)
                er,vi = (wrong & (xs==0)).sum(1),(wrong & (xs!=0)).sum(1)
                assert np.array_equal(er,ar["erased_wrong"]) and np.array_equal(vi,ar["visible_wrong"])
                met = receipt["scores"]
                qualifies = bool(ok.mean()>=.95 and idhits/len(ys)>=.95 and wrong.mean()<=.01 and hard.min()>=58)
                assert (int(ok.sum()),idhits,int(er.sum()),int(vi.sum()),hard.tolist(),qualifies) == (
                    met["exact_hits"],met["identity_hits"],met["erased_errors"],met["visible_errors"],
                    met["exact_hits_per_target"],met["qualifies"]), (key,mode)
                ef = {"exact":int(ok.sum()),"identity":idhits,"worst":int(hard.min()),"erased":int(er.sum()),
                      "visible":int(vi.sum()),"qualifies":qualifies}
                case[mode] = dict(summary=ef,ok=ok)
                if mode == "ordinary" and method in ("modulated","B-competitive"):
                    rs = ar["routes"]
                    width = (10,10) if t=="A" else (16,4)
                    for label,w in zip(("content","controller"),width):
                        assert ar[label+"_active"].shape == (len(xs),12)
                        assert np.all(ar[label+"_active"] == w) and np.all(ar[label+"_nonzero"] == w)
                    assert all(len(set(r))==width[0] and min(r)>=0 and max(r)<64 for r in rs)
                    ef.update(content_width=width[0],controller_width=width[1],screen_content_union=len(np.unique(rs)))
                    if n == 24:
                        if t == "A":
                            model = Addressed(method,root,n,cfg)
                            same,other = jaccard(rs,ys)
                            assert abs(same-other-rec["jaccard"]["excess"])<1e-12
                            ef["route_jaccard_same_other"] = [same,other]
                        else:
                            compile_dir = arch[t]/cell["allocation_id"]
                            table = np.load(compile_dir/"table.npy")
                            assert table.shape==(16,16) and np.all(np.bincount(table.ravel(),minlength=64)==4)
                            assert np.array_equal(rs,table[ar["codes"]])
                            code_counts = np.zeros((16,n),dtype=int)
                            np.add.at(code_counts,(ar["codes"],ys),1)
                            ef["oracle_code_ceiling_hits"] = int(code_counts.max(1).sum())
                            model = SparseB(method,root,n,cfg,torch.from_numpy(table))
                        selected_fp = ordinary_replay(model,path/"selected.pt",xs,ar)
                        assert selected_fp == receipt["parameter_hash"] == rec["fit"]["selected_hash"]
                        output["replayed"].append(key)
            trials[n,method] = case
    record = {"scores":{},"paired":{}}
    for (n,method),case in trials.items():
        record["scores"][str(n)+"-"+method]={m:v["summary"] for m,v in case.items()}
    for method,refs in (("modulated",["ordinary_sparse","frozen_address","controller_only","RNN20","FF20"]),
                        ("B-competitive",["B-local","B-permuted","B-route-ff","RNN20","FF20"])):
        case = trials[24,method]
        ok = case["ordinary"]["ok"]
        contrasts = {ref:trials[24,ref]["ordinary"]["ok"] for ref in refs}
        contrasts.update({m:v["ok"] for m,v in case.items() if m != "ordinary"})
        contrasts["prefix_M8"] = trials[8,method]["ordinary"]["ok"]
        record["paired"][method]={}
        for name,ref in contrasts.items():
            obs = ok[:len(ref)]
            record["paired"][method][name] = {
                "candidate_repairs":int((obs & ~ref).sum()),"candidate_losses":int((~obs & ref).sum()),
                "net":int(obs.sum()-ref.sum())}
    output["roots"][root] = record
assert len(output["replayed"]) == 4
result = Path(__file__).with_name("verification-results.json")
result.write_text(json.dumps(output,indent=2)+"\n")
print("Verified locked sources, repeats, per-cue outcomes and four ordinary high-load candidate replays.")
