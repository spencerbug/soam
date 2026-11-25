"""Create lookup tables and fixed scientific plots from verified B outcomes."""

import json

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ORDER = ("B-competitive", "B-local", "B-permuted", "B-route-ff", "RNN20", "FF20", "BANK")


def render(data, directory):
    rows = [
        "# Sparse B outcomes on the frozen masks",
        "",
        "Percentages except for validation BCE, checkpoint and deployment bytes. Each target contributed 64 screen masks.",
        "",
        "| Root | Load | Model | Exact | Identity | BER | Worst | Qualifies | Selected update | Best BCE | Deployment B |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |",
    ]
    groups = [
        "# Aligned B cue comparisons",
        "",
        "Each comparison counts cases newly correct under the competitive candidate, formerly correct cases lost, and cases incorrect under both. The full per-target rows are in audit-results.json.",
        "",
        "| Root | Load | Reference | Repairs | Losses | Both wrong | Net |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    detail = {}
    for root, root_data in data["results"].items():
        accs = {}
        for load, result in root_data.items():
            outs = result["outcomes"]
            for method in ORDER:
                if method not in outs:
                    continue
                item = outs[method]
                m = item["metrics"]
                rec = next(
                    r
                    for r in data["cells"].values()
                    if str(r["cell"]["root"]) == root
                    and str(r["cell"]["load"]) == load
                    and r["cell"]["method"] == method
                )
                f = rec["fit"]
                best = f"{f['selected_validation_loss']:.6f}" if f else "—"
                rows.append(
                    f"| {root} | {load} | {method} | {m['exact_recall'] * 100:.2f} | {m['identity_accuracy'] * 100:.2f} | {m['bit_error'] * 100:.3f} | {m['worst_association_recall'] * 100:.2f} | {m['qualifies']} | {f['selected_update'] if f else '—'} | {best} | {item['deployment_bytes']:,} |"
                )
            for method, paired in result["paired_by_target"].items():
                counts = {k: sum(t[k] for t in paired) for k in ("repairs", "losses", "both_wrong")}
                counts["net"] = counts["repairs"] - counts["losses"]
                groups.append(
                    f"| {root} | {load} | {method} | {counts['repairs']} | {counts['losses']} | {counts['both_wrong']} | {counts['net']:+d} |"
                )
                if method == "candidate_low_to_high_prefix":
                    accs["prefix_gain"] = counts["net"]
                    accs["prefix_guard"] = counts["net"] >= -10
            accs[load] = {
                n: {
                    "qualifies": o["metrics"]["qualifies"],
                    "matches_actual_activity": o["activity"]["ordinary"].get("matched_nonzero"),
                    "training_nonzero_deficits": o["activity"].get("train_nonzero_deficit_sum"),
                }
                for n, o in outs.items()
            }
            if load == "24":
                cand = outs["B-competitive"]["metrics"]
                accs["relative"] = {}
                for model in ("B-local", "RNN20", "B-permuted"):
                    k = outs[model]["metrics"]
                    accs["relative"][model] = {
                        "exact_delta": cand["exact_recall"] - k["exact_recall"],
                        "ber_delta": cand["bit_error"] - k["bit_error"],
                        "worst_delta": cand["worst_association_recall"]
                        - k["worst_association_recall"],
                    }
                accs["bypass"] = outs["B-competitive"]["modes"]
        detail[root] = accs
    (directory / "cell-outcomes.md").write_text("\n".join(rows) + "\n")
    (directory / "aligned-comparisons.md").write_text("\n".join(groups) + "\n")
    (directory / "decision-inputs.json").write_text(
        json.dumps(detail, indent=2, sort_keys=True) + "\n"
    )

    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 4.3))
    for axis, (root, root_data) in zip(axes, data["results"].items(), strict=True):
        chosen = root_data["24"]["outcomes"]
        names = [m for m in ORDER if m in chosen]
        loc = np.arange(len(names))
        axis.scatter(
            loc,
            [100 * chosen[n]["metrics"]["exact_recall"] for n in names],
            label="Whole-bank exact",
            color="#087f70",
            s=35,
        )
        axis.scatter(
            loc,
            [100 * chosen[n]["metrics"]["worst_association_recall"] for n in names],
            label="Worst target",
            color="#a5402a",
            marker="D",
            s=25,
        )
        axis.axhline(95, color="#087f70", linewidth=0.7, linestyle=":")
        axis.axhline(90, color="#a5402a", linewidth=0.7, linestyle="--")
        axis.set_xticks(loc, [n.removeprefix("B-") for n in names], rotation=32, ha="right")
        axis.set_title(f"Root {root} · 24 targets")
        axis.set_ylim(-2, 104)
        axis.grid(axis="y", color="#e9e9e9")
        axis.spines[["right", "top"]].set_visible(False)
    axes[0].set_ylabel("Correct recall (%)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncols=2, frameon=False)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(directory / "high-load-recall.png", dpi=145)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
    colors = dict(
        zip(
            ORDER,
            ["#02756a", "#cc6b24", "#963865", "#557dcc", "#515151", "#887eb2", "#000000"],
            strict=True,
        )
    )
    for rr, root in enumerate(data["results"]):
        for cc, load in enumerate(("8", "24")):
            axis = axes[rr, cc]
            for method in ORDER:
                records = [
                    r
                    for r in data["cells"].values()
                    if str(r["cell"]["root"]) == root
                    and str(r["cell"]["load"]) == load
                    and r["cell"]["method"] == method
                ]
                if not records or not records[0]["fit"]:
                    continue
                h = records[0]["fit"]["history"]
                axis.plot(
                    [a["update"] for a in h],
                    [a["loss"] for a in h],
                    label=method.removeprefix("B-"),
                    color=colors[method],
                    lw=1.2,
                )
            axis.set_title(f"Root {root} · {load} targets", fontsize=10)
            axis.set_yscale("log")
            axis.grid(axis="y", color="#e7e7e7")
            axis.spines[["right", "top"]].set_visible(False)
    fig.supylabel("Validation BCE (log scale)", x=0.015)
    fig.supxlabel("Optimizer updates", y=0.09)
    fig.legend(
        *axes[0, 1].get_legend_handles_labels(),
        ncols=6,
        loc="lower center",
        frameon=False,
        fontsize=8,
    )
    fig.tight_layout(rect=(0.03, 0.13, 1, 1))
    fig.savefig(directory / "validation-curves.png", dpi=145)
