"""Align selected predictions by named target and corruption mask after training."""

from pathlib import Path

import numpy as np
import torch

from .data import corpus
from .models import bank_recall, fingerprint


@torch.no_grad()
def save_aligned(dest, model, bank, root, config, predicted, check):
    before = fingerprint(model) if model is not None else None
    dev = corpus(bank, root, "validation", config)
    values = []
    for start in range(0, len(dev["x"]), 128):
        check()
        x = dev["x"][start : start + 128]
        values.append(bank_recall(x, bank) if model is None else model(x)[0])
    correct = ((torch.cat(values) >= 0) == (dev["y"] > 0)).all(-1)
    screen = corpus(bank, root, "screen", config)
    errors = (predicted >= 0) != (screen["y"] > 0)
    missing = screen["x"] == 0
    if model is not None and fingerprint(model) != before:
        raise RuntimeError("Validation inference modified persistent tensors")
    np.savez_compressed(
        dest / "aligned.npz",
        root=root,
        ids=screen["identity"].numpy(),
        masks=screen["mask_ids"].numpy(),
        erased=(errors & missing).sum(-1).numpy(),
        visible=(errors & ~missing).sum(-1).numpy(),
        validation_ids=dev["identity"].numpy(),
        validation_masks=dev["mask_ids"].numpy(),
        validation_correct=correct.numpy(),
    )


def group_metrics(rows, ids):
    keys = (
        "repairs",
        "losses",
        "net",
        "missing_only_repairs",
        "missing_only_losses",
        "missing_only_net",
        "anchor_wrong",
        "candidate_wrong",
        "joint_wrong",
        "anchor_missing_only_wrong",
        "anchor_erased_bits",
        "candidate_erased_bits",
        "anchor_visible_bits",
        "candidate_visible_bits",
    )
    return {
        **{k: sum(rows[i][k] for i in ids) for k in keys},
        "ids": [int(i) for i in ids],
        "positive": sum(rows[i]["net"] > 0 for i in ids),
        "available_targets": sum(rows[i]["anchor_wrong"] > 0 for i in ids),
    }


def compare(anchor_dir, candidate_dir):
    with (
        np.load(Path(anchor_dir) / "aligned.npz") as a,
        np.load(Path(candidate_dir) / "aligned.npz") as b,
    ):
        for key in ("root", "ids", "masks", "validation_ids", "validation_masks"):
            if not np.array_equal(a[key], b[key]):
                raise RuntimeError(f"Unpaired {key}")
        ids, masks = a["ids"], a["masks"]
        if len(set(zip(ids.tolist(), masks.tolist(), strict=True))) != 2048:
            raise ValueError("Nonunique or incomplete screen keys")
        rows, ranks = [], []
        for i in range(32):
            ix = ids == i
            if sum(ix) != 64:
                raise ValueError("Wrong per-association denominator")
            ae, av, be, bv = a["erased"][ix], a["visible"][ix], b["erased"][ix], b["visible"][ix]
            aw, bw = (ae + av) > 0, (be + bv) > 0
            repairs, losses = aw & ~bw, ~aw & bw
            row = {
                "target": i,
                "anchor_exact": int((~aw).sum()),
                "candidate_exact": int((~bw).sum()),
                "repairs": int(repairs.sum()),
                "losses": int(losses.sum()),
                "net": int(repairs.sum() - losses.sum()),
                "joint_wrong": int((aw & bw).sum()),
                "anchor_wrong": int(aw.sum()),
                "candidate_wrong": int(bw.sum()),
                "anchor_missing_only_wrong": int(((ae > 0) & (av == 0)).sum()),
                "anchor_erased_bits": int(ae.sum()),
                "anchor_visible_bits": int(av.sum()),
                "candidate_erased_bits": int(be.sum()),
                "candidate_visible_bits": int(bv.sum()),
            }
            row["expected_joint_wrong"] = row["anchor_wrong"] * row["candidate_wrong"] / 64
            row["excess_joint_wrong"] = row["joint_wrong"] - row["expected_joint_wrong"]
            row["anchor_qualifies_worst"] = row["anchor_exact"] >= 58
            row["candidate_qualifies_worst"] = row["candidate_exact"] >= 58
            row["crossing"] = int(row["candidate_qualifies_worst"]) - int(
                row["anchor_qualifies_worst"]
            )
            for kind, event, e, v in (("repairs", repairs, ae, av), ("losses", losses, be, bv)):
                for label, mask in (
                    ("missing_only", (e > 0) & (v == 0)),
                    ("visible_only", (v > 0) & (e == 0)),
                    ("mixed", (e > 0) & (v > 0)),
                ):
                    row[f"{label}_{kind}"] = int((event & mask).sum())
            row["missing_only_net"] = row["missing_only_repairs"] - row["missing_only_losses"]
            if row["net"] != row["candidate_exact"] - row["anchor_exact"]:
                raise AssertionError("Paired net identity failed")
            rows.append(row)
        for item in (a, b):
            counts = np.bincount(
                item["validation_ids"], weights=item["validation_correct"], minlength=32
            )
            for row, count in zip(rows, counts, strict=True):
                row[
                    "anchor_validation_correct" if item is a else "candidate_validation_correct"
                ] = int(count)
            ranks.append(np.lexsort((np.arange(32), counts))[:8].tolist())
        hard, mirror = ranks
        return {
            "root": int(a["root"]),
            "per_association": rows,
            "hard": group_metrics(rows, hard),
            "mirror": group_metrics(rows, mirror),
            "complement": group_metrics(rows, [i for i in range(32) if i not in hard]),
            "all": group_metrics(rows, list(range(32))),
        }
