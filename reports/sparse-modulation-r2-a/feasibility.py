"""Read R1 route/row/error arrays only, with zero model queries or draws of new masks."""
from pathlib import Path
import hashlib
import json
import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "sparse-modulation-a" / "archive"
SOURCES = json.loads((HERE / "feasibility-inputs.json").read_text())
for key, expected in SOURCES.items():
    assert hashlib.sha256((HERE / key).read_bytes()).hexdigest() == expected, key


def gen(root, target, ordinal, tag):
    parts = ("sm-route-diag-v1", 25112577, root, target, ordinal, tag)
    data = "/".join(map(str, parts)).encode("utf-8")
    seed = int.from_bytes(hashlib.sha256(data).digest()[:8], "little") % (2**63)
    return np.random.default_rng(seed)


def audit(method, root, selected):
    trial = ARCHIVE / f"SM1-A-{method}-{root}-M24"
    with np.load(trial / "training.npz", allow_pickle=False) as training:
        rows = training["rows"][selected-100:selected].reshape(-1)
        route = training["logical_routes"][selected-100:selected].reshape(-1, 10)
        assert len(rows) == 3200 and len(route) == 3200
        # Immutable original corpus: 32 corrupted rows followed by one clean row for each target.
        pools = [route[(rows // 33 == t) & (rows % 33 != 32)] for t in range(24)]
    with np.load(trial / "ordinary.npz", allow_pickle=False) as ordinary:
        normal = ordinary["routes"].reshape(24, 64, 10)
        wrong = (ordinary["erased_wrong"] + ordinary["visible_wrong"] > 0).reshape(24, 64)
        assert np.array_equal(ordinary["target_id"], np.arange(24).repeat(64))
    hard = sorted(range(24), key=lambda t: (int((~wrong[t]).sum()), t))[:8]
    donors = []
    for t, pool in enumerate(pools):
        donors.append([
            pool[gen(root, t, j, "A-training-donor").integers(len(pool))] if len(pool) else None
            for j in range(64)
        ])
    slots = np.full((24, 64), -1, dtype=np.int8)
    for t in range(24):
        for j in range(64):
            s = set(normal[t, j].tolist())
            h, l = donors[t][j], donors[(t+1)%24][j]
            if h is None or l is None:
                continue
            for k in gen(root, t, j, "A-slot").permutation(10):
                if h[k] != l[k] and h[k] not in s and l[k] not in s:
                    slots[t,j] = k
                    break
    eligible = slots >= 0
    available = eligible & wrong
    counts = dict(eligible=int(eligible.sum()), eligible_hard=int(eligible[hard].sum()),
                  ordinary_wrong=int(available.sum()), ordinary_wrong_hard=int(available[hard].sum()),
                  hard_targets_with_ordinary_wrong=int(available[hard].any(1).sum()))
    floors = dict(eligible=768,eligible_hard=256,ordinary_wrong=31,ordinary_wrong_hard=11,
                  hard_targets_with_ordinary_wrong=4)
    return dict(method=method, root=root, selected=selected, eligibility_sha256=hashlib.sha256(slots.tobytes()).hexdigest(),
                eligible_per_target=eligible.sum(1).tolist(), ordinary_wrong_eligible_per_target=available.sum(1).tolist(),
                corrupt_donor_records_per_target=list(map(len,pools)), hard_ids=hard, counts=counts, floors=floors,
                all_testable_opportunity_checks=all(counts[k]>=v for k,v in floors.items()),
                unrelated_wrong_eligible=None, unrelated_wrong_hard_eligible=None)


cells = [audit(m,r,u) for m,r,u in [
    ("modulated",25112501,1200), ("modulated",25112502,1200),
    ("ordinary_sparse",25112501,1100), ("ordinary_sparse",25112502,1150)]]
value = dict(job="SM2-A-FEASIBILITY-01", fits=0, model_forwards=0, fresh_masks=0, trials=cells,
             interpretation="Historical ordinary-error and structural opportunity only. Unrelated-control errors, repair outcomes and opportunities on fresh queries remain unknown.")
with (HERE / "feasibility-results.json").open("x") as f:
    json.dump(value, f, indent=2)
    f.write("\n")
for c in cells:
    print(c["method"],c["root"],c["counts"],c["all_testable_opportunity_checks"])
