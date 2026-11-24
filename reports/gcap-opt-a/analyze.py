"""Recompute Track A held-out guard metrics and produce its learning curves and tables."""

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "archive"
MODELS = ("GATE", "MOD", "FLAT", "RNN", "RNN2", "FF")
ROOTS = (24112401, 24112402)


def read(path):
    return json.loads(path.read_text())


def output(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_bank(root):
    key = f"gcap-dev-v1/{root}/patterns".encode()
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % 2**63
    gen = np.random.default_rng(seed)
    bank = []
    for _ in range(100_000):
        p = 2 * gen.integers(0, 2, 16) - 1
        if all(np.count_nonzero(p != other) >= 6 for other in bank):
            bank.append(p)
        if len(bank) == 32:
            return np.array(bank, dtype=np.float64)
    raise RuntimeError("Independent bank generation failed")


def pct(x):
    return f"{100 * x:.3f}"


def main():
    ledger = read(ARCHIVE / "ledger.json")
    assert all(s["status"] == "complete" for s in ledger["sessions"])
    assert {c["id"] for c in ledger["inventory"]} == set(ledger["trials"])
    assert ledger["repeat_exact"]
    banks = {key: make_bank(key) for key in [*ROOTS, 24112491]}
    source = read(ARCHIVE / "source.json")
    for k, sha in source["hashes"].items():
        assert digest(ARCHIVE / "source" / k) == sha
    rows, curves = [], {}
    for cell in ledger["inventory"]:
        folder = ARCHIVE / cell["id"]
        record = ledger["trials"][cell["id"]]
        assert record["status"] == "complete"
        for k, sha in record["artifacts"].items():
            assert digest(folder / k) == sha
        data = read(folder / "result.json")
        assert data["source_fingerprint"] == source["fingerprint"] and data["no_write_verified"]
        bank = banks[cell["root"]]
        assert hashlib.sha256(bank.tobytes()).hexdigest() == data["bank_sha256"]
        ids = np.repeat(np.arange(32), 64)
        with np.load(folder / "predictions.npz") as arrays:
            for key in arrays.files:
                if key == "blind" and cell["model"] == "BANK":
                    continue
                expected_ids = (ids + 1) % 32 if key == "change" else ids
                prediction = arrays[key]
                bits = (prediction >= 0) != (bank[expected_ids] > 0)
                exact = ~bits.any(axis=1)
                distance = ((prediction[:, None, :] - bank[None, :, :]) ** 2).sum(-1)
                unique = (distance == distance.min(-1, keepdims=True)).sum(-1) == 1
                computed = [
                    exact.mean(),
                    (unique & (distance.argmin(-1) == expected_ids)).mean(),
                    bits.mean(),
                    min(exact[expected_ids == j].mean() for j in range(32)),
                ]
                metrics = data["metrics"] if key == "prediction" else data["metrics"][key]
                assert computed == [
                    metrics[k]
                    for k in (
                        "exact_recall",
                        "identity_accuracy",
                        "bit_error",
                        "worst_association_recall",
                    )
                ]
        if cell["phase"] != "screen":
            continue
        metrics, fit, mem = data["metrics"], data["fit"], data["resources"]
        row = dict(cell)
        for key in (
            "exact_recall",
            "identity_accuracy",
            "bit_error",
            "worst_association_recall",
            "qualifies",
        ):
            row[key] = metrics[key]
        for key in ("clean", "first", "change", "blind", "open", "no_content"):
            row[key] = metrics.get(key, {}).get("exact_recall")
        row.update(
            mean_gate=data["mean_gate"],
            energy_max_increase=data["energy_max_increase"],
            resources=mem,
            cpu_seconds=data["cpu_seconds"],
            wall_seconds=data["wall_seconds"],
        )
        if fit:
            hist = fit["validation_history"]
            curves[(cell["root"], cell["model"], cell["arm"])] = hist
            assert len(hist) == 25 and fit["updates"] == 1200
            losses = [v["loss"] for v in hist]
            best = min(losses)
            assert hist[losses.index(best)]["update"] == fit["selected_update"]
            row.update(
                selected_update=fit["selected_update"],
                best_bce=best,
                last_five_range=max(losses[-5:]) - min(losses[-5:]),
                final_minus_best=losses[-1] - best,
                first_plateau=fit["historical_first_plateau"],
                terminal_plateau=fit["historical_terminal_plateau"],
                training_presentations=fit["training_presentations"],
                distinct_records=data["exposure"]["distinct_records_including_clean"],
                training_cpu_seconds=fit["training_cpu_seconds"],
                training_energy_evaluations=fit["training_energy_evaluations"],
            )
        rows.append(row)
    output("root-results.json", rows)
    by = {(r["root"], r["model"], r["arm"]): r for r in rows}
    paired = []
    for root in ROOTS:
        for model in MODELS:
            c, d = [by[root, model, arm] for arm in ("constant", "decay")]
            delta = {
                k: d[k] - c[k]
                for k in (
                    "exact_recall",
                    "identity_accuracy",
                    "bit_error",
                    "worst_association_recall",
                    "best_bce",
                    "last_five_range",
                )
            }
            passes = {
                "exact_gain": delta["exact_recall"] >= 0.02,
                "bce_improves": delta["best_bce"] < 0,
                "worst_guard": delta["worst_association_recall"] >= -1 / 64,
                "ber_guard": delta["bit_error"] <= 0.001,
            }
            paired.append(
                {
                    "root": root,
                    "model": model,
                    "delta": delta,
                    "passes": passes,
                    "signal": all(passes.values()),
                    "noise_signature": all(passes.values()) and delta["last_five_range"] < 0,
                }
            )
    output("paired-results.json", paired)
    # Full per-root values make variation across independent roots visible.
    lines = [
        "# Track A per-root evidence",
        "",
        "All recall and error columns are percentages. BCE columns are absolute validation losses. The complete prediction arrays, per-association scores and validation histories are in the trial directories.",
        "",
        "| Root | Model | Schedule | Exact | Identity | BER | Worst | Usable | Selected update | Best BCE | Late BCE range | Final minus best BCE |",
        "|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for r in rows:
        values = [
            str(r["root"]),
            r["model"],
            r["arm"],
            *[
                pct(r[k])
                for k in (
                    "exact_recall",
                    "identity_accuracy",
                    "bit_error",
                    "worst_association_recall",
                )
            ],
            str(r["qualifies"]),
            str(r.get("selected_update", "—")),
            *[
                f"{r[k]:.6f}" if k in r else "—"
                for k in ("best_bce", "last_five_range", "final_minus_best")
            ],
        ]
        lines.append("| " + " | ".join(values) + " |")
    (HERE / "root-tables.md").write_text("\n".join(lines) + "\n")
    fig, axes = plt.subplots(
        2, 3, figsize=(10.5, 5.8), sharex=True, sharey=True, constrained_layout=True
    )
    for ax, model in zip(axes.flat, MODELS, strict=True):
        for root, style in zip(ROOTS, ("-", "--"), strict=True):
            for arm, color in (("constant", "#44536b"), ("decay", "#b64515")):
                h = curves[root, model, arm]
                ax.plot(
                    [v["update"] for v in h],
                    [v["loss"] for v in h],
                    style,
                    color=color,
                    lw=1.5,
                    label=f"{arm}, root {ROOTS.index(root) + 1}",
                )
        ax.axvline(600, color="#bbbbbb", lw=0.7)
        ax.set_title(model)
        ax.set_yscale("log")
        ax.grid(alpha=0.2)
        ax.set_xticks([0, 600, 1200])
    axes[0, 0].legend(fontsize=7)
    fig.supxlabel("Optimizer updates")
    fig.supylabel("Validation binary cross entropy (log scale)")
    fig.savefig(HERE / "validation-curves.png", dpi=150)
    plt.close(fig)
    inventory = {
        str(p.relative_to(ARCHIVE)): digest(p) for p in sorted(ARCHIVE.rglob("*")) if p.is_file()
    }
    output("archive-sha256.json", inventory)
    print(
        json.dumps(
            {
                "archive_files": len(inventory),
                "archive_bytes": sum((ARCHIVE / k).stat().st_size for k in inventory),
                "audited_trials": len(ledger["trials"]),
                "common_source": source["fingerprint"],
                "all_no_write": True,
            }
        )
    )


if __name__ == "__main__":
    main()
