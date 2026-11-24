"""Render the frozen root-level outcome table and all paired learning curves."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
records = json.loads((ROOT / "paired_results.json").read_text())["records"]
models = ["GATE", "MOD", "FLAT", "RNN", "RNN2", "FF"]
roots = [24112401, 24112402]
rows = [
    "# GCAP-OPT B cell outcomes",
    "",
    (
        "Each root has 2,048 held-out corrupted cues. Rates are percentages. "
        "The selected update minimizes validation BCE across 25 checkpoints."
    ),
    "",
    (
        "| Root | Model | Training masks | Exact | Identity | BER | Worst | Qualifies | "
        "Selected update | Validation BCE |"
    ),
    "| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
]
fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.5), sharex=True, sharey=True)
for model, axis in zip(models, axes.flat, strict=True):
    for root, style in zip(roots, ["-", "--"], strict=True):
        for label, track, arm, color in [
            ("32", "A", "constant", "#555555"),
            ("600", "B", "coverage", "#16665e"),
        ]:
            record = records[f"R1-{track}-{model}-{arm}-{root}"]
            fit, m = record["fit"], record["metrics"]
            rows.append(
                f"| {root} | {model} | {label} | {100 * m['exact_recall']:.2f} | "
                f"{100 * m['identity_accuracy']:.2f} | {100 * m['bit_error']:.3f} | "
                f"{100 * m['worst_association_recall']:.2f} | {m['qualifies']} | "
                f"{fit['selected_update']} | {record['diagnostics']['validation']['loss']:.6f} |"
            )
            history = fit["validation_history"]
            axis.plot(
                [pt["update"] for pt in history],
                [pt["loss"] for pt in history],
                color=color,
                linestyle=style,
                lw=1.25,
                label=f"{label} masks, root {roots.index(root) + 1}",
            )
    axis.set_yscale("log")
    axis.set_title(model)
    axis.grid(axis="y", which="major", color="#dddddd")
    axis.spines[["right", "top"]].set_visible(False)
for root in roots:
    b = records[f"R1-A-BANK-{root}"]["metrics"]
    rows.append(
        f"| {root} | BANK | All 32 targets | {100 * b['exact_recall']:.2f} | "
        f"{100 * b['identity_accuracy']:.2f} | {100 * b['bit_error']:.3f} | "
        f"{100 * b['worst_association_recall']:.2f} | {b['qualifies']} | — | — |"
    )
(ROOT / "cell_outcomes.md").write_text("\n".join(rows) + "\n")
fig.supxlabel("Optimizer updates", y=0.1)
fig.supylabel("Validation binary cross-entropy (log scale)", x=0.02)
fig.legend(*axes.flat[0].get_legend_handles_labels(), loc="lower center", ncols=4, frameon=False)
fig.tight_layout(rect=(0.035, 0.14, 1, 1))
fig.savefig(ROOT / "learning_curves.png", dpi=130)
