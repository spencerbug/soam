"""Finite training, full-target scoring and no-write diagnostics for GCAP-D1."""

import copy
import hashlib
import time

import numpy as np
import torch
from torch.nn import functional as F

from .data import corpus, rng
from .models import bank_recall, fingerprint


def tensor_hash(tensor):
    return hashlib.sha256(tensor.detach().cpu().numpy().tobytes()).hexdigest()


def score(prediction, target, bank, identities):
    binary = torch.where(prediction >= 0, 1.0, -1.0)
    bits = binary != target
    exact = ~bits.any(-1)
    distance = ((prediction[:, None, :] - bank[None, :, :]) ** 2).sum(-1)
    unique = (distance == distance.min(-1, keepdim=True).values).sum(-1) == 1
    correct_identity = (distance.argmin(-1) == identities) & unique
    per_association = [float(exact[identities == j].double().mean()) for j in range(len(bank))]
    return {
        "exact_recall": float(exact.double().mean()),
        "identity_accuracy": float(correct_identity.double().mean()),
        "bit_error": float(bits.double().mean()),
        "worst_association_recall": min(per_association),
        "per_association_recall": per_association,
        "mse": float(((prediction - target) ** 2).mean()),
    }


def qualifies(metrics, config):
    return (
        metrics["exact_recall"] >= config["recall_target"]
        and metrics["identity_accuracy"] >= config["recall_target"]
        and metrics["bit_error"] <= config["bit_error_ceiling"]
        and metrics["worst_association_recall"] >= config["worst_association_target"]
    )


@torch.no_grad()
def validation(model, data, check):
    total_loss, correct, count = 0.0, 0, 0
    for start in range(0, len(data["x"]), 128):
        check()
        x, y = data["x"][start : start + 128], data["y"][start : start + 128]
        logits, _, _ = model(x)
        if not torch.isfinite(logits).all():
            raise RuntimeError("Nonfinite validation output")
        total_loss += float(F.binary_cross_entropy_with_logits(logits, (y + 1) / 2)) * len(x)
        correct += int(((logits >= 0) == (y > 0)).all(-1).sum())
        count += len(x)
    return {"loss": total_loss / count, "exact_recall": correct / count}


def plateau(history, config):
    if not history or history[-1]["update"] < config["minimum_updates"]:
        return False
    recent = history[-config["plateau_checkpoints"] :]
    if len(recent) < config["plateau_checkpoints"]:
        return False
    losses = [x["loss"] for x in recent]
    accuracy = [x["exact_recall"] for x in recent]
    return (
        max(losses) - min(losses)
        <= max(config["plateau_absolute_loss"], config["plateau_relative_loss"] * min(losses))
        and max(accuracy) - min(accuracy) <= config["plateau_accuracy"]
    )


def fit(
    model,
    bank,
    root,
    config,
    check,
    checkpoint,
    *,
    fixture=False,
    learning_rate_at=None,
    training_inputs=None,
    fixed_horizon=False,
):
    train = corpus(bank, root, "train", config)
    dev = corpus(bank, root, "validation", config)
    generator = rng(root, model.n, len(bank), "presentations")
    optimizer = torch.optim.Adam(
        model.parameters(), lr=config["learning_rate"], betas=(0.9, 0.999), eps=1e-8
    )
    initial_hash = fingerprint(model)
    initial_start = time.process_time()
    history = [{"update": 0, **validation(model, dev, check)}]
    initial_validation_cpu = time.process_time() - initial_start
    best_loss, best_update = history[0]["loss"], 0
    best_state = copy.deepcopy(model.state_dict())
    maximum = config["fixture_updates"] if fixture else config["maximum_updates"]
    visited, presentations = set(), hashlib.sha256()
    energies, training_cpu, validation_cpu = 0, 0.0, initial_validation_cpu
    stopped = False
    for update in range(1, maximum + 1):
        check()
        indices = generator.integers(0, len(train["x"]), size=config["batch_size"])
        visited.update(map(int, indices))
        presentations.update(indices.astype(np.int64).tobytes())
        x, y = train["x"][indices], train["y"][indices]
        if training_inputs is not None:
            x = training_inputs(update, indices, x, y, train["mask_ids"][indices])
        if learning_rate_at is not None:
            for group in optimizer.param_groups:
                group["lr"] = learning_rate_at(update)
        start = time.process_time()
        optimizer.zero_grad(set_to_none=True)
        logits, _, diagnostic = model(x)
        loss = F.binary_cross_entropy_with_logits(logits, (y + 1) / 2)
        regularization = sum((p**2).sum() for p in model.parameters()) / sum(
            p.numel() for p in model.parameters()
        )
        loss = loss + config["regularization"] * regularization
        if not torch.isfinite(loss):
            raise RuntimeError("Nonfinite training loss")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()
        training_cpu += time.process_time() - start
        energies += diagnostic["energy_evaluations"]
        if update % config["validation_every"] == 0 or update == maximum:
            start = time.process_time()
            current = {"update": update, **validation(model, dev, check)}
            validation_cpu += time.process_time() - start
            history.append(current)
            if current["loss"] < best_loss:
                best_loss, best_update = current["loss"], update
                best_state = copy.deepcopy(model.state_dict())
            checkpoint(
                {
                    "update": update,
                    "current": model.state_dict(),
                    "best": best_state,
                    "optimizer": optimizer.state_dict(),
                    "history": history,
                }
            )
            if not fixed_horizon and not fixture and plateau(history[1:], config):
                stopped = True
                break
    model.load_state_dict(best_state)
    return {
        "updates": update,
        "selected_update": best_update,
        "plateau_reached": stopped,
        "optimization_limited": not stopped and not fixture,
        "validation_history": history,
        "initial_parameter_hash": initial_hash,
        "selected_parameter_hash": fingerprint(model),
        "training_cpu_seconds": training_cpu,
        "validation_cpu_seconds": validation_cpu,
        "training_energy_evaluations": energies,
        "training_presentations": update * config["batch_size"],
        "distinct_training_records_seen": len(visited),
        "training_corpus_records": len(train["x"]),
        "distinct_complete_associations": len(bank),
        "presentations_sha256": presentations.hexdigest(),
        "training_cues_sha256": tensor_hash(train["x"]),
        "validation_cues_sha256": tensor_hash(dev["x"]),
    }


@torch.no_grad()
def evaluate(model, bank, root, config, check):
    data = corpus(bank, root, "screen", config)
    before = fingerprint(model) if model is not None else tensor_hash(bank)
    collected = {
        key: [] for key in ("prediction", "first", "change", "blind", "open", "no_content")
    }
    energy_max, energy_evaluations, gate_sum, activity_sum, state_count = 0.0, 0, 0.0, 0.0, 0
    example_energy = None
    for start in range(0, len(data["x"]), 128):
        check()
        x = data["x"][start : start + 128]
        ids = data["identity"][start : start + 128]
        change_x = bank[(ids + 1) % len(bank)] * (x != 0)
        if model is None:
            prediction = bank_recall(x, bank)
            first, change, blind = prediction, bank_recall(change_x, bank), prediction
        else:
            logits, state, diagnostics = model(x, diagnostics=True)
            prediction = 2 * torch.sigmoid(logits) - 1
            first = 2 * torch.sigmoid(model(x, steps=1)[0]) - 1
            change = 2 * torch.sigmoid(model(change_x, initial=state)[0]) - 1
            blind = 2 * torch.sigmoid(model(torch.zeros_like(x), initial=state)[0]) - 1
            energy_evaluations += diagnostics["energy_evaluations"]
            if diagnostics["energy"]:
                energy = torch.stack(diagnostics["energy"])
                energy_max = max(energy_max, float((energy[1:] - energy[:-1]).max()))
                if example_energy is None:
                    example_energy = energy[:, 0].tolist()
            if state is not None:
                activity_sum += float(state[0].abs().mean(-1).sum())
                if state[1] is not None:
                    gate_sum += float(state[1].mean(-1).sum())
                state_count += len(x)
            if model.name == "GATE":
                for key, intervention in (("open", "all_open"), ("no_content", "no_content")):
                    value = 2 * torch.sigmoid(model(x, intervention=intervention)[0]) - 1
                    collected[key].append(value)
        for key, value in (
            ("prediction", prediction),
            ("first", first),
            ("change", change),
            ("blind", blind),
        ):
            if not torch.isfinite(value).all():
                raise RuntimeError("Nonfinite evaluation output")
            collected[key].append(value)
    arrays = {key: torch.cat(values) for key, values in collected.items() if values}
    ids, targets = data["identity"], data["y"]
    metrics = score(arrays["prediction"], targets, bank, ids)
    metrics["qualifies"] = qualifies(metrics, config)
    for key in arrays.keys() - {"prediction"}:
        alternate_ids = (ids + 1) % len(bank) if key == "change" else ids
        if key == "blind" and model is None:
            continue  # BANK has no declared autonomous state; do not fabricate blind recall.
        metrics[key] = score(arrays[key], bank[alternate_ids], bank, alternate_ids)
    if model is None:
        clean = bank_recall(bank, bank)
    else:
        clean = 2 * torch.sigmoid(model(bank)[0]) - 1
    metrics["clean"] = score(clean, bank, bank, torch.arange(len(bank)))
    after = fingerprint(model) if model is not None else tensor_hash(bank)
    if after != before:
        raise RuntimeError("Inference changed persistent memory")
    if model is not None and model.name == "GATE" and energy_max > config["energy_tolerance"] * 2:
        raise RuntimeError("Fixed-input energy increased")
    return {
        "metrics": metrics,
        "no_write_verified": True,
        "parameter_hash": after,
        "screen_cues_sha256": tensor_hash(data["x"]),
        "bank_sha256": tensor_hash(bank),
        "energy_max_increase": energy_max,
        "example_energy": example_energy,
        "screen_base_energy_evaluations": energy_evaluations,
        "mean_gate": gate_sum / state_count if state_count else None,
        "mean_abs_content": activity_sum / state_count if state_count else None,
        "screen_cue_records": len(data["x"]),
    }, arrays
