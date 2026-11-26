"""Reduce previously sealed B rows without calling recurrent dynamics."""
import argparse
from collections import Counter
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def reduce_root(folder):
    keysfile = read(folder/"keys.json")
    keys, twins = keysfile["keys"], keysfile["twins"]
    curves, access = {}, {}
    members = [{} for _ in keys]
    for row in read(folder/"erasures.json"):
        m, size, kind = row["member"], row["size"], row["kind"]
        exact = []
        for lane, state in enumerate(row["terminal"]):
            name = (m,kind,size,len(row["compatible"]),lane)
            count = curves.setdefault(name,Counter())
            status = "target" if state==keys[m] else "twin" if state==keys[twins[m]] else "neither"
            count.update(["n",status])
            count["last_sweep_unchanged"] += row["last_sweep_unchanged"][lane]
            count["unresolved_groups"] += state.count(0)
            count["incomplete"] += int(0 in state)
            if len(row["compatible"]) > 1:
                count["unsupported_compatible_commitment"] += int(status!="neither")
                count["incompatible_full"] += int(status=="neither" and 0 not in state)
            exact.append(status == "target")
        bysize = members[m].setdefault(kind,Counter())
        bysize[size] += int(all(exact))
    for row in read(folder/"access.json"):
        m = row["member"]
        acc = access.setdefault(m,Counter())
        acc["masks"]+=1
        ordinary = {p:keys[m] in states for p,states in row["ordinary"].items()}
        robust = True
        for probe in row["privileged"]:
            blank = probe["blank"]
            kind = "shared" if keys[m][blank] == keys[twins[m]][blank] else "distinguishing"
            flags = [s==keys[m] for s in probe["terminal"]]
            acc[kind+"_blank_cases"]+=1
            acc[kind+"_blank_both"]+=all(flags)
            acc["privileged_lane_hits"]+=sum(flags)
            acc["privileged_last_sweep_unchanged"]+=sum(probe["last_sweep_unchanged"])
            robust &= all(flags)
        acc["robust_privileged_masks"]+=robust
        for policy, hit in ordinary.items():
            acc[policy+"_any"]+=hit
            acc[policy+"_privileged_only"]+=robust and not hit
            acc[policy+"_ordinary_only"]+=hit and not robust
    pairs = []
    for m,twin in enumerate(twins):
        if m>=twin:
            continue
        pair = [m,twin]
        robust_access = all(access[i]["robust_privileged_masks"]>=6 and
                          all(access[i][p+"_privileged_only"]>=3 and
                              access[i][p+"_ordinary_only"]<=1 for p in ("A","B")) for i in pair)
        narrow = min(sum(members[i]["distinguishing"][s] for s in (2,3)) for i in pair)<=2
        pairs.append(dict(pair=pair,access_mask_criterion=robust_access,
                          narrow_curve_criterion=narrow,
                          members=[dict(member=i,exact_both_by_size=members[i],access=access[i])
                                   for i in pair]))
    return dict(pairs=pairs,curves=[dict(member=m,kind=k,size=s,compatible=c,order=l,counts=v)
               for (m,k,s,c,l),v in curves.items()])


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    args=p.parse_args()
    with (args.folder/"reduction.json").open("x") as f:
        json.dump(reduce_root(args.folder),f,indent=1)
