"""Independent scalar local-field replay and exact repeat comparison for WR1."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def main():
    first = json.loads((HERE / "raw/WR1-D1/result.json").read_text())
    repeat = json.loads((HERE / "raw/WR1-V/result.json").read_text())
    assert first == repeat, "Exact fit/evaluation repeat differs"
    fields_checked = 0
    witness = None
    for bank in range(1, 5):
        parent = REPO / f"reports/passive-branch-campaign/shared/PB1-bank{bank:02}"
        with np.load(parent / "evaluator.npz", allow_pickle=False) as arrays:
            keys = arrays["clean"].argmax(-1)
            twins = arrays["twin_partner"]
        with np.load(parent / "parameters.npz", allow_pickle=False) as arrays:
            baseline = arrays["W"]
        job = HERE / f"raw/WR1-D{bank}"
        with np.load(job / "weights.npz", allow_pickle=False) as arrays:
            candidate = arrays["W"]
        reports = {
            arm: json.loads(gzip.decompress((job / (arm + ".json.gz")).read_bytes()))
            for arm in ("cooccurrence", "corrective")
        }
        for arm, weight in (("cooccurrence", baseline), ("corrective", candidate)):
            for member, key in enumerate(keys):
                for group, target in enumerate(key):
                    # Scalar categorical sum: no imported writer or trajectory helper.
                    field = [
                        sum(
                            float(weight[4 * group + c, 4 * j + int(symbol)])
                            for j, symbol in enumerate(key)
                            if j != group
                        )
                        for c in range(4)
                    ]
                    fields_checked += 1
                    margin = field[target] - max(
                        [0.0, *[v for c, v in enumerate(field) if c != target]]
                    )
                    stored = reports[arm]["local"]["members"][str(member)]["coordinates"][group]
                    assert [0.0, *field] == stored["fields"]
                    assert margin == stored["margin"]
                    winners = [i for i, v in enumerate(field) if v == max(field)]
                    repaired = winners[0] + 1 if len(winners) == 1 and max(field) > 0 else 0
                    assert (repaired == target + 1) == (margin > 0)
                    assert repaired == stored["erased_trajectory"]["terminal"][group]
        if witness is None:
            for lower, mate in enumerate(twins):
                if lower > mate:
                    continue
                for member in (lower, int(mate)):
                    for group in np.flatnonzero(keys[lower] != keys[mate]):
                        old = reports["cooccurrence"]["local"]["members"][str(member)][
                            "coordinates"
                        ][int(group)]
                        new = reports["corrective"]["local"]["members"][str(member)]["coordinates"][
                            int(group)
                        ]
                        if old["margin"] <= 0:
                            witness = {
                                "bank": bank,
                                "pair": [lower, int(mate)],
                                "member": member,
                                "group": int(group),
                                "target": int(keys[member, group]) + 1,
                                "baseline": old,
                                "corrective": new,
                            }
                            break
                    if witness is not None:
                        break
                if witness is not None:
                    break
    assert fields_checked == 2048 and witness is not None
    value = {
        "status": "passed",
        "exact_repeat": True,
        "independent_group_fields": fields_checked,
        "witness": witness,
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    destination = HERE / "verification.json"
    with destination.open("x") as handle:
        json.dump(value, handle, sort_keys=True, indent=1)
        handle.write("\n")
    print(json.dumps({k: v for k, v in value.items() if k != "witness"}))


if __name__ == "__main__":
    main()
