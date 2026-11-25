"""Count training membership and outcome-conditioned overlap in archived B routes."""
import json
from pathlib import Path

import numpy as np


def choose_two(x):
    return x * (x - 1) // 2


def intersections(ids, routes, select, load):
    groups = []
    lengths = []
    for target in range(load):
        selected = routes[(ids == target) & select]
        groups.append(np.bincount(selected.ravel(), minlength=64))
        lengths.append(len(selected))
    by_target = np.asarray(groups, dtype=np.int64)
    totals = np.asarray(lengths, dtype=np.int64)
    within_pairs = int(choose_two(totals).sum())
    within_sum = int(choose_two(by_target).sum())
    across_pairs = int(choose_two(totals.sum()) - within_pairs)
    across_sum = int(choose_two(by_target.sum(0)).sum() - within_sum)
    return {
        "within_target_pairs": within_pairs,
        "across_target_pairs": across_pairs,
        "within_target_mean_shared_neurons": within_sum / within_pairs if within_pairs else None,
        "across_target_mean_shared_neurons": across_sum / across_pairs if across_pairs else None,
    }


def exact(data):
    return (data["erased_wrong"] + data["visible_wrong"]) == 0


def main():
    directory = Path(__file__).parent
    result = {}
    for row in sorted((directory / "archive").glob("SM1-B-B-*")):
        load = int(row.name.split("-M")[-1])
        with np.load(row / "training.npz") as traces:
            presentations = traces["logical_routes"]
            assert presentations.shape == (1200, 32, 16)
            count = np.bincount(presentations.ravel(), minlength=64)
        with np.load(row / "ordinary.npz") as screen:
            correct = exact(screen)
            ids, routes = screen["target_id"], screen["routes"]
        probes = {}
        if "B-competitive" in row.name:
            for mode in ("code_only", "code_shift", "controller_input_only"):
                with np.load(row / f"{mode}.npz") as pred:
                    assert np.array_equal(pred["target_id"], ids)
                    other = exact(pred)
                probes[mode] = dict(repairs=int((~correct & other).sum()),
                                    losses=int((correct & ~other).sum()),
                                    both_wrong=int((~correct & ~other).sum()))
        result[row.name] = {
            "training_participations_by_neuron": count.tolist(),
            "training_count_range": [int(count.min()), int(count.max())],
            "new_target_exact_hits": int(correct[ids >= 8].sum()) if load == 24 else None,
            "prefix_exact_hits": int(correct[ids < 8].sum()),
            "screen_correct_pairs": intersections(ids, routes, correct, load),
            "screen_error_pairs": intersections(ids, routes, ~correct, load),
            "probe_relative_to_ordinary": probes,
        }
    assert len(result) == 14
    (directory / "usage.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
