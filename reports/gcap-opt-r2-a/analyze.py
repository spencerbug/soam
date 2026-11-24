"""Post-lock Track A evidence extraction, independent error-count checks and curves."""

import hashlib
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "archive"
MODELS = ("GATE", "MOD", "FLAT", "RNN", "RNN2", "FF")


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(k, d):
    (HERE / k).write_text(json.dumps(d, indent=2, sort_keys=True, allow_nan=False) + "\n")


def bank_and_masks(root):
    from itertools import combinations

    def rng(*parts):
        key = "/".join(map(str, ["gcap-dev-v1", *parts])).encode()
        return np.random.default_rng(
            int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % 2**63
        )

    bank = []
    gen = rng(root, "patterns")
    for _ in range(100000):
        trial = 2 * gen.integers(0, 2, 16) - 1
        if all(np.count_nonzero(trial != p) >= 6 for p in bank):
            bank.append(trial)
        if len(bank) == 32:
            break
    masks = []
    for i in range(32):
        pool = rng(root, i, "mask_partition").permutation(1820)[1200:]
        masks.extend(rng(root, i, "screen", "masks").choice(pool, 64, replace=False))
    masks = np.array(masks)
    coords = np.asarray(list(combinations(range(16), 4)))
    erased = np.zeros((2048, 16), dtype=bool)
    erased[np.arange(2048)[:, None], coords[masks]] = True
    return np.array(bank, dtype=np.float64), masks, erased


def main():
    ledger = read(ARCHIVE / "ledger.json")
    source = read(ARCHIVE / "source.json")
    assert ledger["repeat_exact"] and all(s["status"] == "complete" for s in ledger["sessions"])
    assert {r["id"] for r in ledger["inventory"]} == set(ledger["trials"])
    for k, sha in source["hashes"].items():
        assert digest(ARCHIVE / "source" / k) == sha
    roots = [24112403, 24112404]
    byroot = {r: bank_and_masks(r) for r in [*roots, 24112493]}
    summaries, curves = {}, {}
    totals = {
        "updates": 0,
        "presentations": 0,
        "energy_evaluations": 0,
        "base_forward_training_macs": 0,
    }
    allrows = []
    for cell in ledger["inventory"]:
        key, root = cell["id"], cell["root"]
        dest = ARCHIVE / key
        data = read(dest / "result.json")
        assert data["no_write_verified"] and data["source_fingerprint"] == source["fingerprint"]
        meta = ledger["trials"][key]
        assert meta["status"] == "complete"
        for filename, sha in meta["artifacts"].items():
            assert digest(dest / filename) == sha
        bank, mask_ids, missing = byroot[root]
        ids = np.repeat(np.arange(32), 64)
        with np.load(dest / "predictions.npz") as preds, np.load(dest / "aligned.npz") as aligned:
            assert np.array_equal(mask_ids, aligned["masks"]) and np.array_equal(
                ids, aligned["ids"]
            )
            for mode, val in preds.items():
                if mode == "blind" and cell["model"] == "BANK":
                    continue
                target_id = (ids + 1) % 32 if mode == "change" else ids
                wrong = (val >= 0) != (bank[target_id] > 0)
                okay = ~wrong.any(-1)
                d = ((val[:, None, :] - bank[None, :, :]) ** 2).sum(-1)
                match = ((d == d.min(axis=-1, keepdims=True)).sum(-1) == 1) & (
                    d.argmin(-1) == target_id
                )
                m = data["metrics"] if mode == "prediction" else data["metrics"][mode]
                assert [
                    okay.mean(),
                    match.mean(),
                    wrong.mean(),
                    min(okay[target_id == j].mean() for j in range(32)),
                ] == [
                    m[k]
                    for k in (
                        "exact_recall",
                        "identity_accuracy",
                        "bit_error",
                        "worst_association_recall",
                    )
                ]
                if mode == "prediction":
                    assert np.array_equal((wrong & missing).sum(-1), aligned["erased"])
                    assert np.array_equal((wrong & ~missing).sum(-1), aligned["visible"])
        r = {
            "cell": cell,
            "resources": data["resources"],
            "mean_gate": data["mean_gate"],
            "energy_max_increase": data["energy_max_increase"],
        }
        r["metrics"] = {
            k: v for k, v in data["metrics"].items() if isinstance(v, (float, int, bool))
        }
        r["diagnostic_exact"] = {
            k: v["exact_recall"] for k, v in data["metrics"].items() if isinstance(v, dict)
        }
        f = data["fit"]
        if f:
            h = f["validation_history"]
            assert f["selected_update"] == min(h, key=lambda x: x["loss"])["update"]
            r["fit"] = {
                k: f[k]
                for k in (
                    "updates",
                    "selected_update",
                    "best_loss",
                    "training_presentations",
                    "historical_first_plateau",
                    "historical_terminal_plateau",
                    "training_energy_evaluations",
                    "gradient",
                )
            }
            r["exposure"] = f["exposure"]
            totals["updates"] += f["updates"]
            totals["presentations"] += f["training_presentations"]
            totals["energy_evaluations"] += f["training_energy_evaluations"]
            totals["base_forward_training_macs"] += (
                f["training_presentations"] * data["resources"]["base_forward_macs_per_query"]
            )
            if cell["phase"] == "screen":
                curves[root, cell["model"], cell["arm"]] = h
        if cell["phase"] == "screen":
            allrows.append(r)
        summaries[key] = r
    proofs = {}
    for root in roots:
        k = f"R2-A-GATE-projection-{root}"
        a = summaries[f"R2-A-GATE-anchor-{root}"]
        b = summaries[k]
        pp = read(ARCHIVE / k / "paired.json")
        hard, all_ = pp["hard"], pp["all"]
        control = a["metrics"]
        candidate = b["metrics"]
        common = {
            "exact": all_["net"] >= 41,
            "lower_bce": b["fit"]["best_loss"] < a["fit"]["best_loss"],
            "worst_guard": candidate["worst_association_recall"]
            - control["worst_association_recall"]
            >= -1 / 64,
            "ber_guard": candidate["bit_error"] - control["bit_error"] <= 0.001,
        }
        required = {
            "five_hard_positive": hard["positive"] >= 5,
            "hard_net_16": hard["net"] >= 16,
            "hard_missing_only_net_16": hard["missing_only_net"] >= 16,
            "fewer_erased_bit_errors": all_["candidate_erased_bits"] < all_["anchor_erased_bits"],
            "accepted_60": b["fit"]["gradient"]["accepted"] >= 60,
        }
        attainable = (
            hard["available_targets"] >= 5
            and hard["anchor_wrong"] >= 16
            and hard["anchor_missing_only_wrong"] >= 16
        )
        ex = sum(r["excess_joint_wrong"] for r in pp["per_association"])
        proofs[str(root)] = {
            "common": common,
            "specific_components": required,
            "common_signal": all(common.values()),
            "specific_signature": all(common.values()) and all(required.values()),
            "specific_opportunity": attainable,
            "full_bank_gain_opportunity": all_["anchor_wrong"] >= 41,
            "anchor_qualified": control["qualifies"],
            "candidate_qualified": candidate["qualifies"],
            "hard": hard,
            "mirror": pp["mirror"],
            "complement": pp["complement"],
            "all": all_,
            "hard58_up": [r["target"] for r in pp["per_association"] if r["crossing"] == 1],
            "hard58_down": [r["target"] for r in pp["per_association"] if r["crossing"] == -1],
            "sum_per_target_excess_joint_wrong": ex,
        }
    save("decision.json", proofs)
    save("root-results.json", allrows)
    lines = [
        "# Track A fresh-root performance",
        "",
        "Percentages are based on 2,048 reset queries per root. Blank cells denote the lookup bank.",
        "",
        "| Root | Model | Policy | Exact % | ID % | BER % | Worst % | Usable | Best BCE | Selected update | First plateau |",
        "|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|",
    ]
    for r in allrows:
        f = r.get("fit", {})
        m = r["metrics"]
        vals = [
            str(r["cell"]["root"]),
            r["cell"]["model"],
            r["cell"]["arm"],
            *[
                f"{100 * m[k]:.3f}"
                for k in (
                    "exact_recall",
                    "identity_accuracy",
                    "bit_error",
                    "worst_association_recall",
                )
            ],
            str(m["qualifies"]),
            f"{f['best_loss']:.6f}" if f else "",
            str(f.get("selected_update", "")),
            str(f.get("historical_first_plateau", "")),
        ]
        lines.append("| " + " | ".join(vals) + " |")
    (HERE / "root-tables.md").write_text("\n".join(lines) + "\n")
    fig, axes = plt.subplots(
        2, 3, figsize=(10.3, 5.8), sharex=True, sharey=True, constrained_layout=True
    )
    for ax, model in zip(axes.flat, MODELS, strict=True):
        for root, style in zip(roots, ("-", "--"), strict=True):
            for arm, color in (("anchor", "#44536b"), ("projection", "#ae4615")):
                if (root, model, arm) in curves:
                    h = curves[root, model, arm]
                    ax.plot(
                        [r["update"] for r in h],
                        [r["loss"] for r in h],
                        style,
                        color=color,
                        lw=1.4,
                        label=f"{arm}, root {root % 100:02}",
                    )
        ax.set_title(model)
        ax.set_yscale("log")
        ax.grid(alpha=0.2)
        ax.set_xticks([0, 600, 1200])
    axes[0, 0].legend(fontsize=7)
    fig.supxlabel("Optimizer updates")
    fig.supylabel("Validation BCE (log scale)")
    fig.savefig(HERE / "validation-curves.png", dpi=145)
    plt.close(fig)
    fig, axes = plt.subplots(2, 1, figsize=(10.3, 5.1), constrained_layout=True)
    association_lines = [
        "# Aligned association repairs",
        "",
        "Each association has 64 fresh screen masks. Columns show initial and new exact counts, recovered and newly broken cues, and errors on individual erased coordinates. H marks the eight hardest associations under the anchor's separate validation masks.",
    ]
    for ax, root in zip(axes, roots, strict=True):
        paired = read(ARCHIVE / f"R2-A-GATE-projection-{root}" / "paired.json")
        ordered = sorted(
            paired["per_association"], key=lambda r: (r["anchor_validation_correct"], r["target"])
        )
        net = [r["net"] for r in ordered]
        ax.axvspan(-0.5, 7.5, color="#ece2c8", alpha=0.6, zorder=-1)
        ax.bar(range(32), net, color=["#226c65" if v >= 0 else "#b55446" for v in net], width=0.8)
        ax.axhline(0, c="#333333", lw=0.7)
        ax.set_xticks(range(32), [r["target"] for r in ordered], fontsize=7)
        ax.set_ylabel("Repairs − losses")
        ax.set_title(f"Root {root}", loc="left")
        association_lines.extend(
            [
                "",
                f"## Root {root}",
                "",
                "| ID | H | Anchor exact | Projection exact | Repairs | Losses | Net | Missing-only repairs | Missing-only losses | Anchor erased errors | Projection erased errors |",
                "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for rank, r in enumerate(ordered):
            vals = [
                str(r["target"]),
                "H" if rank < 8 else "",
                *[
                    str(r[k])
                    for k in (
                        "anchor_exact",
                        "candidate_exact",
                        "repairs",
                        "losses",
                        "net",
                        "missing_only_repairs",
                        "missing_only_losses",
                        "anchor_erased_bits",
                        "candidate_erased_bits",
                    )
                ],
            ]
            association_lines.append("| " + " | ".join(vals) + " |")
    fig.supxlabel("Association ID, ordered by anchor validation difficulty (hardest first)")
    fig.savefig(HERE / "aligned-repairs.png", dpi=145)
    plt.close(fig)
    (HERE / "aligned-tables.md").write_text("\n".join(association_lines) + "\n")
    files = {
        str(p.relative_to(ARCHIVE)): digest(p) for p in sorted(ARCHIVE.rglob("*")) if p.is_file()
    }
    save("archive-sha256.json", files)
    print(
        json.dumps(
            {
                "audited_trials": len(ledger["trials"]),
                "archive_files": len(files),
                "archive_bytes": sum((ARCHIVE / p).stat().st_size for p in files),
                "totals": totals,
            }
        )
    )


if __name__ == "__main__":
    main()
