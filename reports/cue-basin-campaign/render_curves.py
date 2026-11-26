"""Render the frozen CB1 endpoint counts; no model, field or fitting calls."""
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def main():
    counts = Counter()
    for bank in range(1, 5):
        path = ROOT / f"reports/cue-basin-b/raw/CB1-B-D{bank:02}/reduction.json"
        for row in json.loads(path.read_text())["curves"]:
            for metric, value in row["counts"].items():
                counts[(row["kind"], row["size"], row["order"], metric)] += value
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), layout="constrained")
    for kind, color, label in [("distinguishing", "#a33232", "Distinguishing groups"),
                               ("shared", "#24666d", "Matched shared groups")]:
        for order, style in [(0, "-"), (1, "--")]:
            rate = [counts[kind, n, order, "target"] / counts[kind, n, order, "n"] for n in (1, 2, 3)]
            axes[0].plot([1, 2, 3], rate, style, marker="o", color=color,
                         label=label + (", ascending" if order == 0 else ", descending"))
    axes[0].set(xlabel="Erased groups", ylabel="Exact target recovery",
                title="Identifiable observations", xticks=[1, 2, 3], ylim=(0, 1.07))
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")
    axes[0].grid(axis="y", alpha=.18)
    bottom = [0, 0]
    for metric, color, label in [("target", "#3f788b", "Designated target"),
                                 ("twin", "#9fbac3", "Other compatible twin"),
                                 ("neither", "#ad6a57", "Neither key")]:
        values = [counts["distinguishing", 4, order, metric] for order in (0, 1)]
        axes[1].bar([0, 1], values, bottom=bottom, color=color, label=label, width=.55)
        for x, value in enumerate(values):
            axes[1].text(x, bottom[x] + value / 2, str(value), ha="center", va="center")
        bottom = [x + y for x, y in zip(bottom, values)]
    axes[1].set(xticks=[0, 1], xticklabels=["Ascending", "Descending"], ylim=(0, 67),
                ylabel="Member-labelled rows", title="All four differences erased: ambiguous")
    axes[1].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(.5, -.09))
    fig.suptitle("Frozen PB1 cue dynamics — four exposed banks", fontsize=13)
    for ext in ("png", "svg"):
        path = OUT / ("recovery-curves." + ext)
        if path.exists():
            raise FileExistsError(path)
        fig.savefig(path, dpi=160)
    plt.close(fig)
    print("Rendered locked counts only; zero new fields, trajectories, fits or builds.")


if __name__ == "__main__":
    main()
