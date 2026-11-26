"""Read sealed CB1-B reductions and emit a Markdown census without recurrent calls."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A_ROBUST = {2:{(0,15),(2,7),(5,13)},4:{(6,12)}}

def main():
    lines = ["# Four exposed PB1 banks", "",
             "Within each pair, slash-separated values follow the printed member order. Ordinary columns count masks with any exact lane. Privileged counts masks for which all four blank choices recover in both orders. Each member has eight resolving masks. Double/triple counts are exact in both orders out of ten distinguishing subsets. The paired differences show privileged-only and ordinary-only masks.", "",
             "|Bank|Members|A singleton class|Double/triple|Retained|Restart|Privileged|Priv-only / reverse vs retained (by member)|Priv-only / reverse vs restart (by member)|Joint interpretation|",
             "|---|---|---|---|---|---|---|---|---|---|"]
    curves, bybank, routes = {},[],Counter()
    for bank in range(1,5):
        folder = ROOT/f"raw/CB1-B-D{bank:02d}"
        value=json.loads((folder/"reduction.json").read_text())
        totals=Counter()
        for pair in value["pairs"]:
            m=pair["members"]
            robust=tuple(pair["pair"]) in A_ROBUST.get(bank,set())
            route=(("access" if pair["access_mask_criterion"] else "")+
                   (" narrow" if pair["narrow_curve_criterion"] else "")).strip() if robust else "distinguishing write defect"
            route=route or "robust singleton, mixed"
            routes[route]+=1
            def fmt(func):
                return "/".join(str(func(x)) for x in m)
            row=[bank,fmt(lambda x:x["member"]),"robust" if robust else "defect",
                 fmt(lambda x:sum(x["exact_both_by_size"]["distinguishing"].get(str(k),0) for k in (2,3)))]
            for key in ("A_any","B_any","robust_privileged_masks"):
                row.append(fmt(lambda x:x["access"][key]))
            for tag in ("A","B"):
                row.append(", ".join(f"{x['access'][tag+'_privileged_only']}/{x['access'][tag+'_ordinary_only']}" for x in m))
            lines.append("|"+"|".join(map(str,[*row,route]))+"|")
            for x in m:
                totals.update(x["access"])
        bybank.append((bank,totals))
        for r in value["curves"]:
            key=(r["kind"],r["size"],r["compatible"],r["order"])
            curves.setdefault(key,Counter()).update(r["counts"])
    lines.extend(["","## Access by bank","","|Bank|Retained /128|Restart /128|Privileged /128|Privileged-only vs retained / restart|Ordinary-only retained / restart|",
                  "|---|---|---|---|---|---|"])
    for bank,t in bybank:
        lines.append(f"|{bank}|{t['A_any']}|{t['B_any']}|{t['robust_privileged_masks']}|{t['A_privileged_only']}/{t['B_privileged_only']}|{t['A_ordinary_only']}/{t['B_ordinary_only']}|")
    lines.extend(["","## Clamped erasure outcomes across four banks","",
        "Each order has its own denominator. Unresolved counts are groups. Stable counts are unchanged second sweeps. Unsupported counts are exact compatible singleton commitments on ambiguous evidence. Ascending is order 0.", "",
        "|Type|Erased|Compatible|Order|N|Target|Twin|Neither|Incomplete|Unresolved|Stable|Unsupported|Incompatible full (ambiguous)|",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|"])
    for k,v in sorted(curves.items()):
        lines.append("|"+"|".join(map(str,[*k,*[v[n] for n in ("n","target","twin","neither","incomplete","unresolved_groups","last_sweep_unchanged","unsupported_compatible_commitment","incompatible_full")]]))+"|")
    lines.extend(["","## Pair counts","",str(dict(routes))])
    with (ROOT/"tables.md").open("x") as handle:
        handle.write("\n".join(lines)+"\n")

if __name__ == "__main__":
    main()
