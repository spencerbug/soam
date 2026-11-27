"""Prespecified WR2 decision and pair tables, using sealed outcomes only."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def contrast(banks, a, b):
    gains, bit_ok, member_ok = [], [], []
    for bank in banks:
        new, old = (bank["arms"][key]["resolved"] for key in (a, b))
        gains.append(new["exact"] - old["exact"])
        bit_ok.append(new["wrong_bits"] <= old["wrong_bits"])
        member_ok.append(
            all(
                x - y >= -1
                for x, y in zip(new["per_member_exact"], old["per_member_exact"], strict=True)
            )
        )
    return {
        "gains": gains,
        "bit_guards": bit_ok,
        "member_guards": member_ok,
        "pass_effect": sum(g >= 13 for g in gains) >= 3
        and min(gains) > 0
        and all(bit_ok)
        and all(member_ok),
        "leave_one_out_total_gains": [sum(gains) - g for g in gains],
    }


def main():
    banks = [json.loads((HERE / f"raw/WR2-D{i}/result.json").read_text()) for i in range(1, 5)]
    primary = contrast(banks, "corrective-restart", "cooccurrence-restart")
    secondary = contrast(banks, "corrective-retain", "corrective-restart")
    reliability = {}
    for arm in banks[0]["arms"]:
        reliability[arm] = [
            b["arms"][arm]["resolved"]["accepted"] >= 231
            and all(b["arms"][arm][s]["accepted_wrong"] <= 12 for s in ("resolved", "ambiguous"))
            for b in banks
        ]
    lines = [
        "# WR2 pair-level resolving feature recovery",
        "",
        "Counts are out of 32 decisions per pair.",
        "",
        "| Bank | Pair | Old restart | New restart | Old retain | New retain |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for i, bank in enumerate(banks, 1):
        for a, b in enumerate(bank["twins"]):
            if a >= b:
                continue
            counts = [
                sum(bank["arms"][arm]["resolved"]["per_member_exact"][j] for j in (a, b))
                for arm in (
                    "cooccurrence-restart",
                    "corrective-restart",
                    "cooccurrence-retain",
                    "corrective-retain",
                )
            ]
            lines.append(f"| {i} | {a}/{b} | " + " | ".join(map(str, counts)) + " |")
    with (HERE / "pair-map.md").open("x") as handle:
        handle.write("\n".join(lines) + "\n")
    summary = {
        "banks": banks,
        "primary": primary,
        "secondary": secondary,
        "reliability": reliability,
    }
    with (HERE / "summary.json").open("x") as handle:
        json.dump(summary, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "banks"}))


if __name__ == "__main__":
    main()
