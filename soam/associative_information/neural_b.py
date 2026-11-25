"""Frozen neural fits and one-query diagnostics for independent payload storage."""

import copy
import math
import time
from collections import defaultdict
from contextlib import nullcontext

import numpy as np
import torch
import torch.nn.functional as F
from torch.overrides import TorchFunctionMode

from soam.capacity.models import fingerprint
from soam.capacity.runner import save_tensor
from soam.sparse_modulation.common import policy_objective
from soam.sparse_modulation.common import seed as legacy_seed
from soam.sparse_modulation.track_a import build_model

from .data import array_digest, make_bank, records, score_payload, seed

CONFIG = {"projection_seed": 251125199, "dimension": 16}
KINDS = {
    "mod_cue": "modulated",
    "mod_stable": "modulated",
    "sparse_cue": "ordinary_sparse",
    "sparse_stable": "ordinary_sparse",
    "rnn20": "RNN20",
}
ACTIVITY = ("content_active", "controller_active", "content_nonzero", "controller_nonzero")


def stable_table(root):
    rows = [
        np.random.default_rng(seed(root, "stable-support", t)).choice(64, 10, replace=False)
        for t in range(16)
    ]
    table = torch.tensor(np.array(rows), dtype=torch.int64)
    if (table.sort(dim=1).values.diff(dim=1) == 0).any():
        raise ValueError("Nonunique supplied row")
    return table


def method_seeds(root, kind):
    if kind == "RNN20":
        family, names = "RNN20", ("W", "D")
    else:
        family = "A-paired"
        names = ("E", "address_bias", "Wcc", "Dc", "Wch", "Whc", "Whh", "Dh")
    return {
        "minibatch": seed(root, "B-presentations"),
        "exploration": seed(root, "B-exploration"),
        "stable_rows": [seed(root, "stable-support", t) for t in range(16)],
        "historical_parameter_namespace": "sm-cap-v1",
        "parameter_seeds": {n: legacy_seed(root, 16, family, n, "initialization") for n in names},
        "projection_seeds": {
            n: legacy_seed(CONFIG["projection_seed"], n, "projection")
            for n in (("R20",) if kind == "RNN20" else ("P64", "Q16"))
        },
    }


def call_limits(row):
    updates = row["updates"]
    limits = {
        "train": 32 * updates,
        "validation": 512 * (updates // 50 + 1),
        "clean": 16,
        "screen": 1024,
    }
    if row["method"] == "mod_stable":
        limits.update(wrong_stable=1024, zero=16)
    if row["method"] == "mod_cue":
        limits.update(clean_latch=1024, cyclic_latch=1024)
    return limits


class GainObserver(TorchFunctionMode):
    """Retain outputs from actual sigmoid operations without replacing their tensors."""

    def __init__(self):
        self.values = []

    def __torch_function__(self, func, types, args=(), kwargs=None):
        result = func(*args, **(kwargs or {}))
        if func is torch.sigmoid:
            self.values.append(result.detach())
        return result


def require_activity(activity, kind, zero_control=False):
    content = 20 if kind == "RNN20" else 10
    controller = 20 - content
    expected = np.array([content, controller, content, controller])
    if activity.ndim != 3 or activity.shape[1:] != (12, 4):
        raise ValueError("Activity trace shape mismatch")
    if np.any(activity[:, :, :2] != expected[:2]):
        raise ValueError("Serviced participation mismatch")
    if (activity[:, :, 2:] > expected[2:]).any() or (
        not zero_control and (activity[:, :, 2:] != expected[2:]).any()
    ):
        raise ValueError("Actual nonzero participation mismatch")


def forward(model, x, route=None, draws=None, zero_control=False):
    observe = model.name == "modulated"
    context = GainObserver() if observe else nullcontext()
    with context:
        logits, extra = model(x, diagnostics=True, route_override=route, training_draws=draws)
    if not torch.isfinite(logits).all():
        raise FloatingPointError("Nonfinite output")
    actual = extra["routes"]
    if route is not None and (actual is None or not torch.equal(route, actual)):
        raise ValueError("Wrong actual support")
    if actual is not None and (
        (actual < 0).any()
        or (actual >= 64).any()
        or (actual.sort(dim=1).values.diff(dim=1) == 0).any()
    ):
        raise ValueError("Invalid actual support")
    activity = torch.stack([extra[k] for k in ACTIVITY], dim=-1).numpy()
    require_activity(activity, model.name, zero_control)
    gains = None
    if observe:
        rank_calls = int(route is None) + int(draws is not None)
        if len(context.values) != rank_calls + 12:
            raise ValueError("Gate trace does not match original rank and settling operations")
        gains = torch.stack(context.values[rank_calls:], dim=1).numpy()
        if gains.shape != (len(x), 12, 10) or not np.all((gains > 0) & (gains < 1)):
            raise ValueError("Invalid executed multiplicative gate")
    return logits, extra, activity.astype(np.uint8), gains


def summaries(values):
    return np.stack((values.min(axis=0), values.max(axis=0), values.sum(axis=0)), axis=-1)


def route_for(method, table, ids):
    return table[ids] if method.endswith("_stable") else None


def offpath_mask(param, active):
    mask = torch.ones_like(param, dtype=torch.bool)
    for axis, size in enumerate(param.shape):
        if size == 64:
            shape = [1] * param.ndim
            shape[axis] = 64
            mask &= active.reshape(shape)
    return ~mask


@torch.no_grad()
def validate(model, data, method, table, budget):
    before = fingerprint(model)
    total_loss = 0.0
    correct = 0
    activity_summary, gain_summary = [], []
    for first in range(0, len(data["x"]), 128):
        part = slice(first, first + 128)
        ids = data["identity"][part]
        budget.consume("validation", len(ids))
        logits, _, activity, gains = forward(model, data["x"][part], route_for(method, table, ids))
        labels = data["y"][part]
        total_loss += float(
            F.binary_cross_entropy_with_logits(logits, (labels + 1) / 2, reduction="sum")
        )
        correct += int(((logits >= 0) == (labels > 0)).all(dim=1).sum())
        activity_summary.append(summaries(activity))
        if gains is not None:
            gain_summary.append(summaries(gains))
    if before != fingerprint(model):
        raise RuntimeError("Validation inference changed state")
    return (
        total_loss / data["y"].numel(),
        correct / len(data["y"]),
        np.array(activity_summary),
        np.array(gain_summary) if gain_summary else None,
    )


def fit(model, method, row, data, table, budget, dest):
    root, horizon = row["root"], row["updates"]
    rng = np.random.default_rng(seed(root, "B-presentations"))
    erng = np.random.default_rng(seed(root, "B-exploration"))
    opt = torch.optim.Adam(model.parameters(), lr=0.01, betas=(0.9, 0.999), eps=1e-8)
    nparams = sum(p.numel() for p in model.parameters())
    training, val = data["train"], data["validation"]
    history, train_gates, val_gates, val_activity = [], [], [], []
    draws_log, schedule, route_log, activity_log, unions, rank_cost = [], [], [], [], [], []
    gate_examples = {}
    training_loss = []
    writes = defaultdict(lambda: [0, 0])
    best_loss = math.inf
    best = None
    selected = None
    t0 = time.process_time()
    validation_cpu = 0.0
    for u in range(horizon + 1):
        if u:
            idx = rng.integers(0, len(training["x"]), 32)
            ids = training["identity"][idx]
            x, y = training["x"][idx], training["y"][idx]
            schedule.append(idx)
            draws = None
            if method.endswith("_cue"):
                draws = tuple(
                    torch.from_numpy(a)
                    for a in (
                        erng.random(32) < 0.25,
                        erng.integers(10, size=32),
                        erng.normal(size=32),
                    )
                )
                draws_log.append(np.stack([a.numpy() for a in draws], axis=-1))
            budget.consume("train", 32)
            opt.zero_grad(set_to_none=True)
            logits, extra, activity, gains = forward(model, x, route_for(method, table, ids), draws)
            activity_log.append(summaries(activity))
            if gains is not None:
                train_gates.append(summaries(gains))
                if u in (1, horizon):
                    gate_examples[f"train_u{u}_first"] = gains[0].copy()
            per = F.binary_cross_entropy_with_logits(logits, (y + 1) / 2, reduction="none").mean(
                dim=1
            )
            loss = (
                policy_objective(per, extra)
                + 1e-4 * sum(p.square().sum() for p in model.parameters()) / nparams
            )
            training_loss.append((float(per.detach().mean()), float(loss.detach())))
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite objective")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            old = {k: p.detach().clone() for k, p in model.named_parameters()}
            opt.step()
            routes = extra["routes"]
            active = torch.zeros(64, dtype=torch.bool)
            if routes is not None:
                active[routes] = True
                route_log.append(routes.numpy().astype(np.uint8))
                unions.append(int(active.sum()))
                rank_cost.append(
                    [
                        int(extra[k].sum()) if k in extra else 0
                        for k in ("rank_comparisons", "diagnostic_rank_comparisons")
                    ]
                )
            for k, p in model.named_parameters():
                changed = old[k] != p.detach()
                writes[k][0] += int(changed.sum())
                writes[k][1] += int((changed & offpath_mask(p, active)).sum())
        if u % 50 == 0:
            v0 = time.process_time()
            loss, exact, act, gain = validate(model, val, method, table, budget)
            validation_cpu += time.process_time() - v0
            history.append({"update": u, "loss": loss, "exact": exact})
            val_activity.append(act)
            if gain is not None:
                val_gates.append(gain)
            if loss < best_loss:
                best_loss, selected = loss, u
                best = copy.deepcopy(model.state_dict())
    model.load_state_dict(best, strict=True)
    save_tensor(dest / "selected.pt", model.state_dict())
    a = {
        "sampled_payload_bce_and_objective": np.array(training_loss),
        "rows": np.asarray(schedule),
        "activity": np.asarray(activity_log),
        "val_activity": np.asarray(val_activity),
    }
    if draws_log:
        a["exploration"] = np.asarray(draws_log)
    if route_log:
        a.update(
            routes=np.asarray(route_log),
            batch_unions=np.asarray(unions, np.uint8),
            rank_work=np.asarray(rank_cost),
        )
    if train_gates:
        a.update(
            train_gain_min_max_sum=np.array(train_gates),
            val_gain_min_max_sum=np.array(val_gates),
            **gate_examples,
        )
    np.savez_compressed(dest / "training.npz", **a)
    return {
        "history": history,
        "selected_update": selected,
        "selected_validation_bce": best_loss,
        "selected_hash": fingerprint(model),
        "training_cpu_including_validation": time.process_time() - t0,
        "validation_cpu": validation_cpu,
        "writes_total_offpath": dict(writes),
        "distinct_practice_rows_presented": len(np.unique(a["rows"])),
        "presentations": 32 * horizon,
        "array_hashes": {k: array_digest(v) for k, v in a.items()},
    }


def intervention_route(method, mode, t, table, clean_routes):
    if method.endswith("_stable"):
        return table[[(t + int(mode == "wrong_stable")) % 16]]
    if mode in ("clean_latch", "cyclic_latch"):
        return clean_routes[[(t + int(mode == "cyclic_latch")) % 16]]
    return None


@torch.no_grad()
def evaluate(model, method, mode, data, table, clean_routes, budget, dest):
    before = fingerprint(model)
    start = time.process_time()
    n = len(data["x"])
    pred = torch.empty((n, 16), dtype=torch.float64)
    activities, routes, comparisons = [], [], []
    agg = None
    first = None
    for i, x in enumerate(data["x"]):
        t = int(data["identity"][i])
        over = intervention_route(method, mode, t, table, clean_routes)
        if mode == "zero":
            x = torch.zeros_like(x)
        budget.consume(mode, 1)
        logits, e, act, gain = forward(model, x[None], over, zero_control=mode == "zero")
        pred[i] = logits[0]
        activities.append(act[0])
        if e["routes"] is not None:
            routes.append(e["routes"][0].numpy().astype(np.uint8))
            comparisons.append(int(e["rank_comparisons"][0]))
        if gain is not None:
            sample = gain[0]
            if agg is None:
                first = sample.copy()
                agg = summaries(gain)
            else:
                np.minimum(agg[..., 0], sample, out=agg[..., 0])
                np.maximum(agg[..., 1], sample, out=agg[..., 1])
                agg[..., 2] += sample
    if before != fingerprint(model):
        raise RuntimeError("Scored inference changed persistent state")
    sign = torch.where(pred >= 0, 1.0, -1.0).to(torch.float64)
    wrong = sign != data["y"]
    bit_loss = F.binary_cross_entropy_with_logits(
        pred, (data["y"] + 1) / 2, reduction="none"
    ) / math.log(2)
    ids = data["identity"]
    loss_bits_by_key = [float(bit_loss[ids == t].sum(dim=1).mean()) for t in range(16)]
    out = {
        "logits": pred.numpy(),
        "prediction": sign.numpy(),
        "wrong": wrong.numpy(),
        "identity": ids.numpy(),
        "mask_ids": data["mask_ids"].numpy(),
        "activity": np.asarray(activities),
    }
    if routes:
        out.update(routes=np.array(routes), rank_comparisons=np.asarray(comparisons))
    if agg is not None:
        out.update(gates_min_max_sum=agg, first_actual_gates=first)
    np.savez_compressed(dest / (mode + ".npz"), **out)
    return {
        "metrics": score_payload(sign, data["y"], ids),
        "predictive_bits_saved_vs_uniform": 256.0 - sum(loss_bits_by_key),
        "nll_bits_by_key": loss_bits_by_key,
        "cpu_seconds": time.process_time() - start,
        "queries": n,
        "actual_input_sha256": array_digest(
            torch.zeros_like(data["x"]) if mode == "zero" else data["x"]
        ),
        "no_write": True,
        "overridden": method.endswith("_stable") or mode.endswith("latch"),
        "array_hashes": {k: array_digest(v) for k, v in out.items()},
    }, out.get("routes")


def execute(row, dest, budget):
    root, method = row["root"], row["method"]
    kind = KINDS[method]
    table = stable_table(root)
    np.save(dest / "preassigned.npy", table.numpy())
    full_keys, full_payloads = make_bank(root)
    keys, payloads = full_keys[:16], full_payloads[:16]
    datasets = {
        s: records(keys, payloads, root, s) for s in ("train", "validation", "clean", "screen")
    }
    hashes = {s: {k: array_digest(v) for k, v in data.items()} for s, data in datasets.items()}
    model = build_model(kind, root, 16, CONFIG, None)
    initial = fingerprint(model)
    resources = model.resources()
    resources["extra_deployed_route_table_bytes"] = (
        table.numel() * table.element_size() if method.endswith("_stable") else 0
    )
    resources["deployed_bytes_including_route_table"] = (
        resources["deployment_bytes"] + resources["extra_deployed_route_table_bytes"]
    )
    fit_result = fit(model, method, row, datasets, table, budget, dest)
    ev = {}
    clean_routes = None
    model.eval()
    for mode in budget.limits:
        if mode in ("train", "validation"):
            continue
        split = "clean" if mode in ("zero", "clean") else "screen"
        result, route = evaluate(
            model, method, mode, datasets[split], table, clean_routes, budget, dest
        )
        ev[mode] = result
        if mode == "clean" and route is not None:
            clean_routes = torch.from_numpy(route.astype(np.int64))
    return {
        "trial": row,
        "kind": kind,
        "config": CONFIG,
        "seeds": method_seeds(root, kind),
        "bank_hashes": {
            "keys32": array_digest(full_keys),
            "payloads32": array_digest(full_payloads),
            "keys": array_digest(keys),
            "payloads": array_digest(payloads),
        },
        "data_hashes": hashes,
        "preassigned_hash": array_digest(table),
        "initial_hash": initial,
        "resources": resources,
        "fit": fit_result,
        "evaluations": ev,
    }
