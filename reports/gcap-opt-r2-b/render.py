"""Render the per-root endpoint table, complete curves and named-association error changes."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

D = Path(__file__).parent
z = json.loads((D / "paired_results.json").read_text())
rows = [
    "# Round-two B cell results",
    "",
    (
        "Percentages refer to 2,048 screen cues per root. The minimum refers to 64 cues per target. "
        "Each root supplies only one training realization per policy."
    ),
    "",
    (
        "| Root | Model | Policy | Exact % | Identity % | BER % | Worst % | Qualifies | "
        "Selected update | Validation BCE |"
    ),
    "| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
]
for r in z["records"].values():
    m, c, f = r["metrics"], r["cell"], r["fit"]
    rows.append(
        f"| {c['root']} | {c['model']} | {c['arm']} | {100 * m['exact_recall']:.2f} | "
        f"{100 * m['identity_accuracy']:.2f} | {100 * m['bit_error']:.3f} | "
        f"{100 * m['worst_association_recall']:.2f} | {m['qualifies']} | "
        f"{f['selected_update'] if f else '—'} | {format(f['best_loss'], '.6f') if f else '—'} |"
    )
(D / "cell_outcomes.md").write_text("\n".join(rows) + "\n")
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
for a, (root, pair) in zip(ax, z["comparisons"].items(), strict=True):
    ids = list(range(32))
    repairs = [r["repairs"] for r in pair["rows"]]
    minus_losses = [-r["losses"] for r in pair["rows"]]
    a.bar(ids, repairs, color="#147464", label="Control errors repaired", width=0.78)
    a.bar(ids, minus_losses, color="#aa5033", label="Previously correct cues lost", width=0.78)
    a.scatter(
        pair["hard"]["ids"],
        np.zeros(8),
        marker="D",
        s=19,
        color="#14202b",
        label="Anchor validation hard eight",
        zorder=3,
    )
    a.axhline(0, color="#777777", linewidth=0.63)
    a.set_title(f"Root {root}", loc="left", fontsize=11)
    a.set_ylabel("Cues per target")
    a.spines[["right", "top"]].set_visible(False)
    a.set_xticks(np.arange(32))
    a.tick_params(axis="x", labelsize=8)
ax[-1].set_xlabel("Association ID (64 held-out cues each)")
fig.legend(*ax[0].get_legend_handles_labels(), ncols=3, loc="lower center", frameon=False)
fig.tight_layout(rect=(0, 0.065, 1, 1))
fig.savefig(D / "aligned_repairs.png", dpi=135)
plt.close(fig)
fig, axes = plt.subplots(2, 3, figsize=(9, 5.8), sharex=True, sharey=True)
for a, model in zip(axes.flat, ["GATE", "MOD", "FLAT", "RNN", "RNN2", "FF"], strict=True):
    for root, style in ((24112403, "-"), (24112404, "--")):
        for track, arm, color in [("B", "balanced", "#147464"), ("A", "anchor", "#555555")]:
            if arm == "anchor" and model != "GATE":
                continue
            hist = z["records"][f"R2-{track}-{model}-{arm}-{root}"]["fit"]["validation_history"]
            a.plot(
                [x["update"] for x in hist],
                [x["loss"] for x in hist],
                linestyle=style,
                color=color,
                linewidth=1.25,
                label=f"{arm}, root {root % 100}",
            )
    a.set_title(model)
    a.set_yscale("log")
    a.grid(axis="y", color="#dedede")
    a.spines[["right", "top"]].set_visible(False)
fig.supxlabel("Optimizer updates", y=0.105)
fig.supylabel("Validation BCE (log scale)", x=0.02)
fig.legend(*axes.flat[0].get_legend_handles_labels(), ncols=4, loc="lower center", frameon=False)
fig.tight_layout(rect=(0.035, 0.14, 1, 1))
fig.savefig(D / "learning_curves.png", dpi=135)
matrix = [
    "# Aligned association counts",
    "",
    (
        "Each row compares the same 64 held-out masks for one target. R and L count anchor errors "
        "repaired and formerly correct responses lost. The two validation counts each use 32 other masks."
    ),
    "",
]
for root, contrast in z["comparisons"].items():
    matrix.extend(
        [
            f"## Root {root}",
            "",
            (
                "| Target | Validation anchor / balanced | Exact anchor / balanced | R | L | "
                "Both wrong | Erased-bit errors anchor / balanced | 58/64 transition |"
            ),
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        ]
    )
    for r in contrast["rows"]:
        status = (
            "up"
            if r["threshold_crossing"] == 1
            else "down"
            if r["threshold_crossing"] == -1
            else "—"
        )
        matrix.append(
            f"| {r['target']} | {r['anchor_validation_correct']} / {r['candidate_validation_correct']} | "
            f"{r['anchor_exact']} / {r['candidate_exact']} | {r['repairs']} | {r['losses']} | "
            f"{r['both_wrong']} | {r['anchor_erased_errors']} / {r['candidate_erased_errors']} | {status} |"
        )
    matrix.append("")
(D / "association_counts.md").write_text("\n".join(matrix).rstrip() + "\n")
