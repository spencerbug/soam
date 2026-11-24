"""Independent NumPy scoring/resource audit of frozen GCAP-D1 artifacts; no fitting."""

import hashlib
import json
import platform
import resource
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs/gcap-dev-v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generator(*parts):
    key = "/".join(map(str, ("gcap-dev-v1", *parts))).encode()
    value = int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % (2**63)
    return np.random.default_rng(value)


def bank_for(root, config):
    random = generator(root, "patterns")
    accepted = []
    for _ in range(config["max_pattern_proposals"]):
        candidate = 2 * random.integers(0, 2, config["dimension"]) - 1
        if all(np.sum(candidate != old) >= config["minimum_hamming"] for old in accepted):
            accepted.append(candidate)
        if len(accepted) == max(config["loads"]):
            return np.asarray(accepted, dtype=np.float64)
    raise AssertionError("Pattern construction failed")


def main():
    start = time.monotonic()
    config = json.loads((RUN / "config.json").read_text())
    ledger = json.loads((RUN / "ledger.json").read_text())
    source = json.loads((RUN / "source-screen.json").read_text())
    assert ledger["repeat_passed"] and ledger["preflight"]["passed"]
    for name, value in source["hashes"].items():
        assert sha(ROOT / name) == value
        assert sha(RUN / "source" / name) == value
    banks = {root: bank_for(root, config) for root in [*config["roots"], config["fixture_root"]]}
    fields, arrays, fits, presentations, updates = 0, 0, 0, 0, 0
    normalized, macro = [], []
    prediction_bytes = 0
    for ident, receipt in ledger["trials"].items():
        assert receipt["status"] == "complete", ident
        for filename, value in receipt["artifacts"].items():
            assert sha(RUN / filename) == value, filename
        row = json.loads((RUN / ident / "result.json").read_text())
        cell = row["cell"]
        bank = banks[cell["root"]][: cell["load"]]
        assert hashlib.sha256(bank.tobytes()).hexdigest() == row["bank_sha256"]
        count = config["cue_counts"]["screen"]
        identities = np.repeat(np.arange(len(bank)), count)
        with np.load(RUN / ident / "predictions.npz") as saved:
            for key in saved.files:
                prediction = saved[key]
                prediction_bytes += prediction.nbytes
                if key == "blind" and cell["model"] == "BANK":
                    assert key not in row["metrics"]
                    continue
                expected_ids = (identities + 1) % len(bank) if key == "change" else identities
                expected = bank[expected_ids]
                exact = (np.where(prediction >= 0, 1, -1) == expected).all(1)
                errors = np.where(prediction >= 0, 1, -1) != expected
                distance = ((prediction[:, None] - bank[None]) ** 2).sum(2)
                unique = (distance == distance.min(1, keepdims=True)).sum(1) == 1
                correct_id = (distance.argmin(1) == expected_ids) & unique
                per_memory = [float(exact[expected_ids == j].mean()) for j in range(len(bank))]
                calculated = {
                    "exact_recall": exact.mean(),
                    "identity_accuracy": correct_id.mean(),
                    "bit_error": errors.mean(),
                    "worst_association_recall": min(per_memory),
                    "mse": ((prediction - expected) ** 2).mean(),
                }
                recorded = row["metrics"] if key == "prediction" else row["metrics"][key]
                for name, value in calculated.items():
                    assert abs(float(value) - recorded[name]) < 1e-12, (ident, key, name)
                    fields += 1
                assert np.array_equal(per_memory, recorded["per_association_recall"])
                arrays += 1
        metrics = row["metrics"]
        passes = (
            metrics["exact_recall"] >= 0.95
            and metrics["identity_accuracy"] >= 0.95
            and metrics["bit_error"] <= 0.01
            and metrics["worst_association_recall"] >= 0.90
        )
        assert passes == metrics["qualifies"]
        assert row["no_write_verified"] and row["energy_max_increase"] <= 2e-12
        accounting = row["resources"]
        assert accounting["deployment_bytes"] <= config["deployment_bytes"][str(cell["size"])]
        if row["fit"]:
            fits += 1
            updates += row["fit"]["updates"]
            presentations += row["fit"]["training_presentations"]
            state = torch.load(RUN / ident / "selected.pt", weights_only=True)
            h = hashlib.sha256()
            for key, value in sorted(state.items()):
                h.update(key.encode())
                h.update(value.numpy().tobytes())
            assert h.hexdigest() == row["parameter_hash"]
            actual = sum(x.numel() * x.element_size() for x in state.values())
            assert actual == accounting["persistent_bytes"]
            trainable = sum(
                x.numel() for name, x in state.items() if name not in ("ph", "pg", "indices")
            )
            assert trainable == accounting["trainable_parameters"]
            assert (
                row["fit"]["selected_update"]
                <= row["fit"]["updates"]
                <= (12 if cell["phase"] == "fixture" else 1200)
            )
        if cell["phase"] == "screen":
            name, n = cell["model"], cell["size"]
            if name == "BANK":
                units = None
            elif name == "RNN2":
                units = 2 * n
            elif name == "FF":
                units = 2 * state["w1"].shape[0]
            else:
                units = n
            normalized.append(
                {
                    **cell,
                    "indexed_or_hidden_units": units,
                    "retained_scalars": accounting["retained_state_scalars"],
                    "qualifying_load_per_actual_units": cell["load"] / units
                    if passes and units
                    else None,
                    "qualifying_load_per_byte": cell["load"] / accounting["deployment_bytes"]
                    if passes
                    else None,
                }
            )
            macro.append(
                {
                    "model": name,
                    "n": n,
                    "m": cell["load"],
                    "root": cell["root"],
                    "recall": metrics["exact_recall"],
                    "worst": metrics["worst_association_recall"],
                    "change": metrics["change"]["exact_recall"],
                    "qualifies": passes,
                }
            )
    assert fits == 55 and len(macro) == 56 and len(ledger["trials"]) == 63
    assert updates <= config["maximum_optimizer_updates"]
    payload = {
        "status": "pass",
        "scientific_source": source["fingerprint"],
        "source_commit": source["commit"],
        "auditor_sha256": sha(Path(__file__)),
        "verified_trial_artifacts": len(ledger["trials"]),
        "numpy_metric_fields": fields,
        "prediction_arrays_scored": arrays,
        "fits_including_fixture_repeat": fits,
        "optimizer_updates": updates,
        "training_presentations": presentations,
        "uncompressed_prediction_array_bytes": prediction_bytes,
        "normalization": normalized,
        "macro": macro,
        "note": "Raw runner C/N uses base N. RNN2 has 2N units; FF has two hidden layers. This audit records actual units and retained scalars separately; no raw result changed.",
        "cpu_seconds": time.process_time(),
        "wall_seconds": time.monotonic() - start,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if platform.system() == "Darwin" else 1024),
    }
    target = Path(__file__).with_name("audit.json")
    if target.exists():
        raise FileExistsError(target)
    target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in payload.items() if k not in ("normalization", "macro")}))


if __name__ == "__main__":
    main()
