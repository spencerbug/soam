"""CB1 adjudication. Execute only through the campaign supervisor."""
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parents[1]
result = {"source": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          "A": [], "B": [], "fields": 0, "bank_classes": []}
table = ["# Recovery by exposed bank and pair", "",
         "Slash-separated values follow member order. Fixed means zero clean changes in both orders. D gives strict distinguishing repairs out of four and mD the minimum distinguishing margin. D2–3 and S2–3 give exact recovery in both orders out of ten double/triple masks. R, S and P denote retained any-lane, restart any-lane and all-blanks/both-orders privileged exact masks out of eight. The last two numeric columns give privileged-only minus-direction counts as two separate numbers (+privileged-only, −ordinary-only) per member. W means a distinguishing singleton defect, U means locally robust with unresolved access, A means access-limited.", "",
         "|Bank|Pair|Fixed|D|mD|D2–3|S2–3|R|S|P|vs retained|vs restart|Finding|",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]


def run(w, start, groups):
    state = start.copy()
    history, visits = [state.copy()], []
    for _ in range(2):
        for g in groups:
            columns = [4*i + s-1 for i, s in enumerate(state) if s]
            fields = [0.] + [sum(float(w[4*g+j, c]) for c in columns) for j in range(4)]
            result["fields"] += 1
            top = max(fields[1:])
            old = state[g]
            if top > max(0., fields[old]) and fields[1:].count(top) == 1:
                state[g] = fields.index(top)
            visits.append([g, old, state[g], fields])
        history.append(state.copy())
    return history, visits


for bank in range(1, 5):
    name = f"PB1-bank{bank:02d}"
    archive = REPORTS / "passive-branch-campaign/shared" / name
    with np.load(archive / "parameters.npz") as f:
        w = f["W"]
    with np.load(archive / "evaluator.npz") as f:
        keys = (1+f["clean"].argmax(axis=2)).tolist()
        twins = f["twin_partner"].tolist()
    with gzip.open(REPORTS / f"cue-basin-a/raw/CB1-A-D/{name}.json.gz") as f:
        members = json.load(f)["members"]
    raw = REPORTS / f"cue-basin-b/raw/CB1-B-D{bank:02d}"
    access, erasures = [json.loads((raw / f"{s}.json").read_text()) for s in ("access", "erasures")]
    pairs = [(i, j) for i,j in enumerate(twins) if i < j]
    defects, omissions, classes = [], [], []
    for pair in pairs:
        rows = []
        for i in pair:
            key = keys[i]
            m = members[str(i)]
            fixed = all(v[2] == v[3] for lane in m["clean_trajectories"] for v in lane["visits"])
            assert fixed == m["fixed"]
            margins, all_ok = [], True
            for c in m["coordinates"]:
                g = c["group"]
                stored = key[g]
                fields = c["fields"]
                margin = fields[stored] - max(fields[:stored]+fields[stored+1:])
                end = c["erased_trajectory"]["terminal"][g]
                assert margin == c["margin"] and (end == stored) == (margin > 0)
                all_ok &= margin > 0
                if key[g] != keys[twins[i]][g]:
                    margins.append(margin)
                    if end != stored:
                        defects.append((pair, i, g))
                elif end == 0:
                    omissions.append((pair, i, g))
            counts = []
            for kind in ("distinguishing", "shared"):
                cases = [r for r in erasures if r["member"] == i and r["kind"] == kind and r["size"] in (2,3)]
                assert len(cases) == 10
                counts.append(sum(r["terminal"] == [key,key] for r in cases))
            hits = []
            for r in access:
                if r["member"] != i:
                    continue
                near = r["privileged"]
                assert len({p["blank"] for p in near}) == 4
                hits.append([key in r["ordinary"][arm] for arm in ("A", "B")] +
                            [all(p["terminal"] == [key,key] for p in near)])
            assert len(hits) == 8
            n = [sum(col) for col in zip(*hits)]
            diffs = [(sum(h[2] and not h[j] for h in hits), sum(h[j] and not h[2] for h in hits)) for j in (0,1)]
            rows.append([fixed, sum(x>0 for x in margins), min(margins), *counts, *n,
                         *[f"+{p},−{o}" for p,o in diffs], fixed and all_ok,
                         n[2]>=6 and all(p>=3 and o<=1 for p,o in diffs)])
        robust = all(r[-2] for r in rows)
        label = "W" if min(r[1] for r in rows)<4 else ("A" if robust and all(r[-1] for r in rows) else "U")
        if robust and min(r[3] for r in rows)<=2:
            label += " narrow"
        classes.append(label)
        cells = ["/".join(str(v) for v in col) for col in list(zip(*rows))[:10]]
        table.append("|"+"|".join([str(bank), "/".join(map(str,pair)), *cells, label])+"|")
    result["bank_classes"].append(classes)
    for pair,i,g in defects[:1]+omissions[:1]:
        start = keys[i].copy()
        start[g] = 0
        hist, visits = run(w, start, [g])
        c = members[str(i)]["coordinates"][g]
        assert hist[-1] == c["erased_trajectory"]["terminal"]
        assert all(v[-1] == c["fields"] for v in visits)
        assert [[s,*v[:3],v[-1][1:]] for s,v in enumerate(visits)] == c["erased_trajectory"]["visits"]
        result["A"].append(dict(bank=bank,pair=pair,member=i,stored=keys[i][g],visits=visits,start=start))
    amb = [r for r in erasures if r["kind"]=="distinguishing" and r["size"]==4]
    assert len(amb)==16
    for r in amb:
        start = keys[r["member"]].copy()
        for g in r["free"]:
            start[g] = 0
        possible = [i for i,k in enumerate(keys) if all(not a or a==b for a,b in zip(start,k))]
        assert possible==r["compatible"]==r["pair"]
        other = next(a for a in amb if a["member"]==twins[r["member"]])
        assert r["sweeps"] == other["sweeps"]
    a = next(r for r in amb if r["member"]==0)
    trial = next(r for r in access if r["row"]==32)
    p = min(trial["privileged"],key=lambda x:x["blank"])
    for kind,i,visible,free,expected in [
        ("ambiguous",0,keys[0],a["free"],a["sweeps"]),
        ("privileged",trial["member"],trial["visible"],[j for j,s in enumerate(trial["visible"]) if not s],p["sweeps"])]:
        start = visible.copy()
        for g in free:
            start[g] = 0 if kind=="ambiguous" or g==p["blank"] else keys[i][g]
        if kind=="privileged":
            assert sorted(set(free)-{p["blank"]})==p["supplied"]
            assert [start[g] for g in p["supplied"]]==p["supplied_symbols"]
        for lane, order in enumerate((sorted(free),sorted(free,reverse=True))):
            hist, _ = run(w,start,order)
            assert hist==expected[lane]
        result["B"].append(dict(bank=bank,kind=kind,member=i,free=free,start=start,terminal=[h[-1] for h in expected]))
assert len(result["A"])==5 and len(result["B"])==8 and result["fields"]==138
(HERE/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
(HERE/"pair-map.md").write_text("\n".join(table)+"\n")
print(f"Passed {len(result['A'])} A probes, {len(result['B'])} B cases, {result['fields']} group fields.")
