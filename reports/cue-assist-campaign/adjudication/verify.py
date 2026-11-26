import hashlib
import json
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np

root = Path("/Users/spencerneilan/workspace/soam/reports")
campaign = root / "cue-assist-campaign"
def read(path):
    return json.loads(path.read_text())
def verify(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
for track, contract in read(campaign / "joint-lock.json")["submissions"].items():
    folder = root / ("cue-assist-" + track)
    for name, digest in contract["locked_files_sha256"].items():
        verify(folder / name, digest)
    for name, entry in read(folder / "raw-manifest.json")["files"].items():
        verify(folder / name, entry["sha256"])

result = {}
for bank in sorted((campaign / "shared").glob("bank*")):
    for name, entry in read(bank / "receipt.json")["artifacts"].items():
        verify(bank / name, entry["sha256"])
    with np.load(bank / "observations.npz") as o, np.load(bank / "evaluator.npz") as e:
        x,h,member,stratum = o["x"],o["h"],e["member"],e["stratum"]
        targets = e["payloads"][member] > 0
    records = {}
    with np.load(root / "cue-assist-a/raw/SC1-A-D" / bank.name / "arms.npz") as a, np.load(root / "cue-assist-b/raw/SC1-B-D" / bank.name / "arms.npz") as b:
        for name, archive in [("ph_one_union",a),("ph_full_union",a),("raw_union",b),("kv_union",b)]:
            logits = archive[name+"_logits"]
            differences = (logits >= 0) != targets
            exact = ~differences.any(-1)
            accept = (abs(logits) >= .5).all(-1)
            records[name] = [[int(z[s].sum()) for z in [exact,differences,accept,accept & ~exact]] for s in [stratum==i for i in range(3)]]
            if name == "kv_union":
                collisions = defaultdict(list)
                for row in np.flatnonzero(stratum == 2):
                    collisions[(h[row].tobytes(), x[row].tobytes())].append(row)
                for rows in collisions.values():
                    counts = Counter(member[rows])
                    assert len(counts)==2 and len(set(counts.values()))==1
                    first = rows[0]
                    other = next(r for r in rows if member[r]!=member[first])
                    assert np.all(np.any(targets[first]!=targets[other],axis=-1))
                    assert all(logits[r].tobytes()==logits[first].tobytes() for r in rows)
                records["observable_collision_groups"] = len(collisions)
    result[bank.name] = records
Path("result.json").write_text(json.dumps(result,indent=2)+"\n")
