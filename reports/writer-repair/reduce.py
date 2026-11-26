"""Fixed descriptive WR1 reduction; no model fitting or result-based selection."""

import gzip
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    rows = [
        "# WR1 pair map",
        "",
        "Both members must pass every local criterion.",
        "",
        "| Bank | Pair | Baseline local | Corrective local | Baseline free /64 | Corrective free /64 | Corrective minimum margin |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    banks = []
    for bank in range(1, 5):
        job = HERE / f"raw/WR1-D{bank}"
        details = {
            arm: json.loads(gzip.decompress((job / (arm + ".json.gz")).read_bytes()))
            for arm in ("cooccurrence", "corrective")
        }
        result = json.loads((job / "result.json").read_text())
        for old, new in zip(
            details["cooccurrence"]["local"]["pairs"],
            details["corrective"]["local"]["pairs"],
            strict=True,
        ):
            assert old["members"] == new["members"]
            pair = old["members"]
            free = {
                arm: sum(r["exact"] for r in data["free_singletons"] if r["member"] in pair)
                for arm, data in details.items()
            }
            rows.append(
                f"| {bank:02} | {pair[0]}/{pair[1]} | {old['robust']} | {new['robust']} | "
                f"{free['cooccurrence']} | {free['corrective']} | {new['worse_member_values']['all']['min_margin']:.9g} |"
            )
        curves = {}
        for arm, data in details.items():
            groups = defaultdict(lambda: {"rows": 0, "target": 0, "twin": 0, "neither": 0})
            keys = {
                member: detail["clean_trajectories"][0]["start"]
                for member, detail in data["local"]["members"].items()
            }
            for row in data["erasures"]:
                member = row["member"]
                other = next(i for i in row["pair"] if i != member)
                for order, terminal in enumerate(row["terminal"]):
                    label = f"{row['kind']}/{row['size']}/order{order}/" + (
                        "ambiguous" if len(row["compatible"]) > 1 else "identifiable"
                    )
                    count = groups[label]
                    count["rows"] += 1
                    category = (
                        "target"
                        if terminal == keys[str(member)]
                        else ("twin" if terminal == keys[str(other)] else "neither")
                    )
                    count[category] += 1
            curves[arm] = dict(groups)
        result["curves"] = curves
        banks.append(result)
    summary = {
        "banks": banks,
        "primary_all_pairs_pass": all(
            b["scores"]["corrective"]["robust_pairs"] == 8 for b in banks
        ),
        "secondary_all_free_singletons_pass": all(
            b["scores"]["corrective"]["free_singletons_exact"] == 512 for b in banks
        ),
    }
    with (HERE / "summary.json").open("x") as handle:
        json.dump(summary, handle, sort_keys=True, indent=1)
        handle.write("\n")
    with (HERE / "pair-map.md").open("x") as handle:
        handle.write("\n".join(rows) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "banks"}))


if __name__ == "__main__":
    main()
