"""SM2-JUDGE-VERIFY-01. Six existing A condition replays. B old arrays only."""
import hashlib
import json
import os
import sys
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import torch

base = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(base))
from soam.capacity.models import fingerprint
from soam.sparse_modulation.track_a import Addressed

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
assert all(os.environ[k]=="1" for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
                                         "VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS"))
read = lambda p: json.loads(p.read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
old_a=base/"reports/sparse-modulation-a/archive"
old_b=base/"reports/sparse-modulation-b/archive"
new_a=base/"reports/sparse-modulation-r2-a"
new_b=base/"reports/sparse-modulation-r2-b"
cfg=read(old_a/"ledger.json")["config"]
for folder,relative,expected in [
    (new_a,new_a,"68c94b337dd5c028f0f64f92596be9e6875cb7e0ecfbb12838d5a23911005cde"),
    (new_b,base,"6870f69d282ef08cf58fa3edf96098716b10883df663b8332a48708361416308")]:
    lock=folder/"submission-lock.json"
    assert digest(lock)==expected
    for f,info in read(lock)["files"].items():
        p=relative/f
        assert p.stat().st_size==info["bytes"] and digest(p)==info["sha256"], p
source=read(new_a/"archive/source.json")
assert source["source_fingerprint"]=="01858632fa84865366ef5ec955094342f892314b6bf1450e21d02ebccb6debda"
for f,v in source["paths"].items():
    assert digest(base/f)==v
assert hashlib.sha256(json.dumps(source["paths"],sort_keys=True).encode()).hexdigest()==source["source_fingerprint"]


def arrays(p):
    with np.load(p) as obj:
        return {k:obj[k] for k in obj.files}


def rng(*parts):
    h=hashlib.sha256("/".join(map(str,parts)).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8],"little") % 2**63)


def diagnostic_rng(*parts):
    return rng("sm-route-diag-v1",25112577,*parts)


def mask_check(root,q):
    coords=np.array(list(combinations(range(16),4)))
    ids=q["identity"]
    assert np.array_equal(ids,np.arange(24).repeat(64))
    assert np.array_equal(q["y"],q["bank"][ids])
    for t in range(24):
        order=rng("gcap-dev-v1",root,t,"mask_partition").permutation(1820)
        pool=order[1200:]
        prior=rng("gcap-dev-v1",root,t,"screen","masks").choice(pool,64,replace=False)
        remaining=[i for i in pool if i not in set(prior)]
        assert len(remaining)==556
        selected=diagnostic_rng(root,t,"fresh-screen").choice(remaining,64,replace=False)
        assert np.array_equal(selected,q["mask_ids"][ids==t])
        targets=np.tile(q["bank"][t],(64,1))
        targets[np.arange(64)[:,None],coords[selected]]=0
        assert np.array_equal(targets,q["x"][ids==t])


def old_hard(path):
    old=arrays(path/"ordinary.npz")
    scores=((old["erased_wrong"]+old["visible_wrong"])==0).reshape(24,64).sum(1)
    return np.lexsort((np.arange(24),scores))[:8]


def route_check(root,method,q):
    old=old_a/f"SM1-A-{method}-{root}-M24"
    target=new_a/"archive"/str(root)/method
    t=arrays(old/"training.npz")
    u=read(old/"result.json")["fit"]["selected_update"]
    cells=t["rows"].ravel()[:u*32]
    routes=t["logical_routes"].reshape(-1,10)[:u*32]
    prior=set(map(tuple,routes.tolist()))
    pos=np.arange(u*32-3200,u*32)
    pools=[pos[(cells[pos]//33==i)&(cells[pos]%33<32)] for i in range(24)]
    donors=np.array([[p[diagnostic_rng(root,i,j,"A-training-donor").integers(len(p))]
                      for j in range(64)] for i,p in enumerate(pools)])
    idx=np.column_stack([donors.ravel(),np.roll(donors,-1,axis=0).ravel()])
    plan=arrays(target/"assignment.npz")
    assert np.array_equal(plan["donors"],idx)
    ordinary=arrays(target/"ordinary.npz")["routes"]
    assert np.array_equal(plan["ordinary"],ordinary)
    slot=[]; hybrids=[]
    for i,s in enumerate(ordinary):
        target_id,j=divmod(i,64)
        a,b=routes[idx[i]]
        k=next((k for k in diagnostic_rng(root,target_id,j,"A-slot").permutation(10)
                if a[k] not in s and b[k] not in s and a[k]!=b[k]),-1)
        slot.append(k)
        pair=np.tile(s,(2,1))
        if k>=0:
            pair[:,k]=[a[k],b[k]]
            assert len(set(pair[0]) & set(pair[1]) & set(s))==9
        hybrids.append(pair)
    hybrids=np.array(hybrids)
    assert np.array_equal(hybrids,plan["hybrids"]) and np.array_equal(slot,plan["slot"])
    assert np.array_equal(plan["eligible"],np.array(slot)>=0)
    poscounts=np.zeros((24,10,64),int)
    for k in range(10):
        np.add.at(poscounts[:,k,:],(cells//33,routes[:,k]),1)
    exposure=poscounts[q["identity"][:,None],np.array(slot)[:,None],
                       hybrids[np.arange(len(slot))[:,None],np.arange(2),np.array(slot)[:,None]]]
    return old,plan,dict(selected_update=u,unique_donors=len(set(idx[:,0])),
        mean_target_index_exposure=exposure.mean(0).tolist(),
        encountered_complete_tuples=[sum(tuple(row) in prior for row in arr.tolist()) for arr in
                                     (ordinary,hybrids[:,0],hybrids[:,1])])


@torch.inference_mode()
def replay(model,mode,ar,q):
    before=fingerprint(model)
    for i,x in enumerate(torch.from_numpy(q["x"])):
        override=None if mode=="ordinary" else torch.tensor(ar["routes"][i:i+1],dtype=torch.long)
        logits,fields=model(x[None,:],diagnostics=True,route_override=override)
        assert logits.dtype==torch.float64 and np.array_equal(logits[0].numpy(),ar["logits"][i])
        assert np.array_equal((2*torch.sigmoid(logits)-1)[0].numpy(),ar["prediction"][i])
        assert np.array_equal(fields["routes"][0].numpy(),ar["routes"][i])
        for k in ("content_active","controller_active","content_nonzero","controller_nonzero"):
            assert torch.all(fields[k]==10)
    assert before==fingerprint(model)


def summarize(ar,q):
    pred=ar["prediction"]
    assert np.array_equal(ar["target_id"],q["identity"]) and np.array_equal(ar["mask_id"],q["mask_ids"])
    wrong=(pred>=0)!=(q["y"]>0)
    exact=~wrong.any(1)
    e=(wrong & (q["x"]==0)).sum(1)
    v=(wrong & (q["x"]!=0)).sum(1)
    distances=((pred[:,None,:]-q["bank"])**2).sum(2)
    near=distances==distances.min(1,keepdims=True)
    identity=near[np.arange(len(exact)),q["identity"]] & (near.sum(1)==1)
    assert np.array_equal(exact,ar["exact"]) and np.array_equal(identity,ar["id_correct"])
    assert np.array_equal(e,ar["erased_wrong"]) and np.array_equal(v,ar["visible_wrong"])
    return exact,dict(exact=int(exact.sum()),identity=int(identity.sum()),erased=int(e.sum()),
                      visible=int(v.sum()),worst=int(exact.reshape(24,64).sum(1).min()))


def match_b(root):
    trial=old_b/f"SM1-B-B-competitive-{root}-M24"
    table=np.load(old_b/f"SM1-B-compile-competitive-{root}-M24/table.npy")
    codes={tuple(row):i for i,row in enumerate(table)}
    t=arrays(trial/"training.npz")
    slots=t["rows"].ravel()
    routes=t["logical_routes"].reshape(-1,16)
    distinct={}
    for s,r in zip(slots,routes):
        code=codes[tuple(r)]
        assert distinct.setdefault(int(s),code)==code
    assert len(distinct)==792
    n=np.zeros((24,16),int)
    for s,c in distinct.items():
        if s%33<32: n[s//33,c]+=1
    assert np.all(n.sum(1)==32)
    g=n.sum(0)
    lookup={}
    for t in range(24):
        for c in range(16):
            nbr=[x for x in range(16) if (c^x).bit_count()==1]
            matched=[]
            for h,l in permutations(nbr,2):
                sh,sl,sc=map(lambda x:frozenset(table[x]),(h,l,c))
                if len({sh,sl,sc})!=3 or len(sc & sh)!=len(sc & sl): continue
                if min(g[h],g[l])==0 or 4*max(g[h],g[l])>5*min(g[h],g[l]): continue
                if n[t,h] < max(n[t,c],n[t,l])+2: continue
                matched.append((-(n[t,h]-n[t,l]),abs(g[h]-g[l]),h,l))
            if matched: lookup[t,c]=min(matched)[2:]
    ar=arrays(trial/"ordinary.npz")
    y=ar["target_id"]; c=ar["codes"]
    eligible=np.array([(int(i),int(k)) in lookup for i,k in zip(y,c)])
    hard=old_hard(trial)
    h=np.isin(y,hard)
    wrong=(ar["erased_wrong"]+ar["visible_wrong"])>0
    return dict(matched_pairs=len(lookup),observed_pairs=len(set(zip(y[eligible],c[eligible]))),
                eligible=int(eligible.sum()),targets=len(set(y[eligible])),whole_wrong=int((wrong&eligible).sum()),
                hard_eligible=int((eligible&h).sum()),hard_wrong=int((eligible&h&wrong).sum()),hard_ids=hard.tolist())


out={"fits":0,"a_replays":[],"b_model_forwards":0,"source":source["source_fingerprint"],"roots":{}}
b_previous=read(new_b/"feasibility-results.json")
for root in (25112501,25112502):
    rr=new_a/"archive"/str(root)
    q=arrays(rr/"queries.npz")
    mask_check(root,q)
    oldbank=arrays(old_a/f"SM1-A-BANK-{root}-M24"/"ordinary.npz")["prediction"].reshape(24,64,16)
    assert np.all(oldbank==q["bank"][:,None,:])
    rec={"checkpoints":{},"B_old_only":match_b(root)}
    for modelname in ("modulated","ordinary_sparse","RNN20","FF20","BANK"):
        p=rr/modelname
        ev={}
        methods=["ordinary"]
        if modelname in ("modulated","ordinary_sparse"):
            old,plan,diag=route_check(root,modelname,q)
            methods.extend(["compatible","unrelated"])
            hard=old_hard(old)
            h=np.isin(q["identity"],hard)
            if modelname=="modulated":
                model=Addressed(modelname,root,24,cfg)
                model.load_state_dict(torch.load(old/"selected.pt",weights_only=True,map_location="cpu"))
                assert fingerprint(model)==read(p/"summary.json")["selected_hash"]
        for mode in methods:
            ar=arrays(p/(mode+".npz"))
            exact,report=summarize(ar,q)
            if len(methods)>1:
                j=methods.index(mode)
                expected=plan["ordinary"] if j==0 else plan["hybrids"][:,j-1]
                assert np.array_equal(ar["routes"],expected) and np.all(ar["activity"]==10)
            if modelname=="modulated":
                replay(model,mode,ar,q)
                out["a_replays"].append([root,modelname,mode,len(exact)])
            ev[mode]=(exact,report)
        outcome={"scores":{m:values[1] for m,values in ev.items()}}
        if len(methods)>1:
            outcome.update(diag)
            eligible=plan["eligible"].astype(bool)
            assert eligible.all()
            a=ev["compatible"][0]
            outcome["matched"]={}
            outcome["hard_ids"]=hard.tolist()
            for ref in ("ordinary","unrelated"):
                o=ev[ref][0]
                repair=a & ~o
                loss=~a & o
                delta=(a.astype(int)-o.astype(int)).reshape(24,64).sum(1)
                outcome["matched"][ref]=dict(repairs=int(repair.sum()),losses=int(loss.sum()),
                    hard_repairs=int(repair[h].sum()),hard_losses=int(loss[h].sum()),
                    eligible=int(eligible.sum()),eligible_wrong=int((~o&eligible).sum()),
                    hard_eligible=int((h&eligible).sum()),hard_eligible_wrong=int((~o&h&eligible).sum()),
                    positive_hard=int((delta[hard]>0).sum()),target_deltas=delta.tolist(),
                    targets_losing_over_four=np.flatnonzero(delta < -4).tolist())
        rec["checkpoints"][modelname]=outcome
    prev=next(row for row in b_previous if row["root"]==root)
    b=rec["B_old_only"]
    for k,v in [("eligible","old_eligible_cues"),("targets","old_eligible_targets"),
                ("whole_wrong","old_eligible_ordinary_wrong"),("hard_wrong","old_eligible_hard_ordinary_wrong"),
                ("matched_pairs","matched_target_code_pairs_across_all_codes"),("hard_eligible","old_eligible_hard_cues")]:
        assert b[k]==prev[v]
    out["roots"][root]=rec
assert len(out["a_replays"])==6
Path(__file__).with_name("results.json").write_text(json.dumps(out,indent=2)+"\n")
print("Verified A fresh-mask, sealed donor/slot and repair logic with six fixed replays; B old-array feasibility counts matched.")
