"""Report all cells and limits; never turn the development screen into confirmation."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .runner import dump


def report(run):
    rows = []
    for ident, entry in run.ledger["trials"].items():
        if entry["status"] == "complete":
            rows.append(json.loads((run.output / ident / "result.json").read_text()))
    out = run.output / "report"
    out.mkdir(exist_ok=True)
    scientific = [r for r in rows if r["cell"]["phase"] == "screen"]
    completed = len(scientific)
    all_complete = completed == 56 and run.ledger.get("repeat_passed", False)
    lines = [
        "# GCAP-D1 development screen",
        "",
        "November 24, 2026 · SOAM-111",
        "",
        f"Status: {'complete' if all_complete else 'partial'}; {completed}/56 screen cells (48 fits + 8 BANK evaluations).",
        f"Exact scientific repeat passed: {run.ledger.get('repeat_passed', False)}.",
        "",
        "This is a two-root development screen, not a confirmation result or an estimate of optimal capacity.",
        "Criteria: >=95% exact and identity recall, <=1% mean bit error, >=90% worst-association recall; 25% cue erasure.",
        "",
        "| Model | N | M | Root | Exact recall | Worst association | Bit error | Updates | Plateau | Qualifies |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for row in scientific:
        c, m, f = row["cell"], row["metrics"], row["fit"]
        lines.append(
            f"| {c['model']} | {c['size']} | {c['load']} | {c['root']} | {m['exact_recall']:.4f} | {m['worst_association_recall']:.4f} | {m['bit_error']:.4f} | {f['updates'] if f else 0} | {f['plateau_reached'] if f else 'n/a'} | {m['qualifies']} |"
        )
    lines += [
        "",
        "## Largest tested qualifying load",
        "",
        "Both roots must qualify. A pass at M=32 is right-censored; no pass means no qualifying tested load, not zero true capacity.",
        "| Model | N | Qualifying tested loads | C/N | Deployment bytes | C/byte |",
        "| --- | ---: | --- | ---: | ---: | ---: |",
    ]
    summaries = []
    for n in run.config["sizes"]:
        for name in [*run.config["models"], "BANK"]:
            group = [r for r in scientific if r["cell"]["size"] == n and r["cell"]["model"] == name]
            passing = []
            for load in run.config["loads"]:
                cells = [r for r in group if r["cell"]["load"] == load]
                if len(cells) == len(run.config["roots"]) and all(
                    r["metrics"]["qualifies"] for r in cells
                ):
                    passing.append(load)
            capacity = max(passing) if passing else None
            matching = [r for r in group if r["cell"]["load"] == capacity]
            memory = max(r["resources"]["deployment_bytes"] for r in matching) if matching else None
            ratio = capacity / n if capacity is not None and name != "BANK" else None
            per_byte = capacity / memory if capacity is not None else None
            summaries.append(
                {
                    "model": name,
                    "size": n,
                    "qualifying_loads": passing,
                    "largest_tested_qualifying_load": capacity,
                    "associations_per_unit": ratio,
                    "associations_per_retained_scalar": capacity / (2 * n)
                    if capacity and name == "GATE"
                    else None,
                    "deployment_bytes": memory,
                    "associations_per_byte": per_byte,
                    "right_censored": capacity == max(run.config["loads"]),
                }
            )
            lines.append(f"| {name} | {n} | {passing} | {ratio} | {memory} | {per_byte} |")
    limited = sum(bool(r["fit"] and r["fit"]["optimization_limited"]) for r in scientific)
    lines += [
        "",
        "## Interpretation limits",
        "",
        f"{limited}/48 planned neural fits exhausted the update cap without the declared plateau.",
        "The corpus roots are the independent units; individual cues are correlated. No confidence interval or confirmed advantage is claimed.",
        "Counts describe this distance-constrained 16-bit ensemble and fixed projections. Only two loads were tested; neither maximum capacity nor a scaling law is measured.",
        "BANK is an explicit-storage control; its N column identifies the common budget context, not neural units. GATE uses two state scalars per indexed unit.",
        "Matched parameter counts (RNN) and matched state counts (RNN2) answer different questions. All weights, projections, readouts, scratch and retained state are counted under a common deployment ceiling; byte counts are not identical.",
        "Gate interventions and energy descent are diagnostics, not proof of a learned graph. No action, online acquisition, or sensorimotor-learning claim is made.",
        "",
        "## Provenance and resources",
        "",
        f"Scientific source fingerprint: `{run.identity['fingerprint']}`.",
        "Per-cell records retain their actual source commit; fixture and screen receipts are separate.",
        f"Preflight: `{json.dumps(run.ledger['preflight'], sort_keys=True)}`.",
        f"Experiment sessions before report completion: `{json.dumps(run.ledger['sessions'], sort_keys=True)}`.",
        "See results.json, cell result/checkpoint/prediction files, source snapshot, config.json and ledger.json. Report-phase resources are finalized in ledger.json.",
    ]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    dump(
        out / "results.json",
        {
            "complete": all_complete,
            "summaries": summaries,
            "rows": rows,
            "optimization_limited_cells": limited,
            "repeat_passed": run.ledger.get("repeat_passed", False),
        },
    )
    if scientific:
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        for ax, n in zip(axes, run.config["sizes"], strict=True):
            for name in [*run.config["models"], "BANK"]:
                cells = [
                    r for r in scientific if r["cell"]["size"] == n and r["cell"]["model"] == name
                ]
                xs, ys, lows, highs = [], [], [], []
                for load in run.config["loads"]:
                    values = [
                        r["metrics"]["exact_recall"] for r in cells if r["cell"]["load"] == load
                    ]
                    if values:
                        xs.append(load)
                        ys.append(sum(values) / len(values))
                        lows.append(min(values))
                        highs.append(max(values))
                if xs:
                    ax.plot(xs, ys, marker="o", label=name)
                    ax.fill_between(xs, lows, highs, alpha=0.08)
            ax.axhline(0.95, color="black", linestyle="--", linewidth=1)
            ax.set(
                title=f"N={n}; two development roots",
                xlabel="Stored associations M",
                ylim=(-0.02, 1.02),
            )
        axes[0].set_ylabel("Exact recall from 25% erased cues")
        axes[1].legend(fontsize=8, loc="lower right")
        fig.suptitle("GCAP-D1: means and root ranges; no confirmation intervals")
        fig.tight_layout()
        fig.savefig(out / "recall.png", dpi=160)
        plt.close(fig)
    print(
        json.dumps(
            {"complete": all_complete, "screen_cells": completed, "report": str(out / "report.md")}
        ),
        flush=True,
    )
