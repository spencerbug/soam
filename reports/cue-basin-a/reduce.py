"""Reduce sealed per-bank stability archives without recomputing fields."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path


def summarize(raw_dir):
    lines = ["# Local stability of the archived PB1 twins", "",
             "Each bank contains eight twin pairs. Rows show the strict singleton repair counts of each twin, grouped by distinguishing (D) and shared (S) coordinates. Minimum margins include the inactive competitor. Clean fixed requires zero changes under both visit orders.", "",
             "| Bank | Twins | Clean fixed | D (of 4 each) | S (of 12 each) | All (of 16 each) | Min D margin | Min S margin | Min all margin |",
             "|---|---|---|---|---|---|---|---|---|"]
    witness = []
    totals = []
    seals = {}
    for i in range(1, 5):
        root = f"PB1-bank{i:02}"
        path = raw_dir / (root + ".json.gz")
        data = path.read_bytes()
        seals[path.name] = hashlib.sha256(data).hexdigest()
        record = json.loads(gzip.decompress(data))
        assert record["root"] == root and len(record["pairs"]) == 8
        pairs = record["pairs"]
        totals.append([root, *(sum(p[k] for p in pairs) for k in (
            "robust", "distinguishing_write_failure", "shared_only_failure"))])
        for p in pairs:
            twins = p["members"]
            summary = [p["summary"][str(m)] for m in twins]
            cells = [root, "/".join(map(str, twins)), "/".join("yes" if s["fixed"] else "no" for s in summary)]
            for metric in ("strict", "min_margin"):
                for kind in ("distinguishing", "shared", "all"):
                    cells.append("/".join(str(s[kind][metric]) for s in summary))
            lines.append("| " + " | ".join(cells) + " |")
            for m in twins:
                for row in record["members"][str(m)]["coordinates"]:
                    failed = row["erased_outcome"] != "strict_restoration"
                    rank = 0 if failed and row["distinguishing"] else (1 if failed else 2)
                    sort_key = (rank, row["margin"] if rank == 2 else 0, i, twins[0], m, row["group"])
                    witness.append((sort_key, {"bank": root, "pair": twins, "member": m, **row}))
    lines.extend(["", "| Bank | Robust pairs | Distinguishing failure | Shared-only failure |",
                  "|---|---:|---:|---:|"])
    for row in totals:
        lines.append("| " + " | ".join(map(str, row)) + " |")
    lines.extend(["", "## Leave-one-bank-out prevalence", "",
                  "Each cell gives the number of remaining banks with at least seven of eight qualifying pairs.", "",
                  "| Omitted bank | Robust | Distinguishing failure | Shared-only failure |", "|---|---:|---:|---:|"])
    for omitted in totals:
        others = [r for r in totals if r[0] != omitted[0]]
        counts = [sum(r[i] >= 7 for r in others) for i in range(1,4)]
        lines.append("| " + " | ".join(map(str, [omitted[0], *counts])) + " |")
    trace = min(witness, key=lambda x: x[0])[1]
    lines.extend(["", "## Replayable coordinate witness", "",
                  f"Bank {trace['bank']}, twin pair {trace['pair']}, member {trace['member']}, zero-based group {trace['group']}. The stored symbol is {trace['stored']}. The inactive field and four symbol fields are {trace['fields']}. The strongest competitors are {trace['best_competitors']}, giving a signed margin of {trace['margin']}. The clean local transition is {trace['clean_coordinate']} and the singleton erasure produces {trace['erased_outcome']}. The trace JSON contains both ordered visits and the fifteen clamped coordinates in the initial state.",
                  "", "The four exposed banks are the independent units. The source archives and complete field and trajectory rows are indexed by bank."])
    return "\n".join(lines) + "\n", {"trace": trace, "input_sha256": seals, "bank_counts": totals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report, summary = summarize(args.raw_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "pair-margins.md").open("x") as f:
        f.write(report)
    with (args.output_dir / "trace.json").open("x") as f:
        json.dump(summary, f, allow_nan=False, indent=2)
        f.write("\n")
