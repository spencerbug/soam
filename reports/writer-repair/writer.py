"""WR1's fixed symmetric half-space writer; fitting accepts clean codes only."""

from __future__ import annotations

import numpy as np
import torch

EPOCHS = 1024
TOLERANCE = 1e-10
GRID = 2.0**-20


def constraints(clean):
    x = torch.as_tensor(np.array(clean, copy=True), dtype=torch.float64, device="cpu")
    if x.shape != (16, 16, 4) or not bool(((x == 0) | (x == 1)).all()):
        raise ValueError("Expected the archived sixteen one-hot keys")
    if not bool((x.sum(-1) == 1).all()):
        raise ValueError("Non-categorical clean key")
    row, col = torch.triu_indices(64, 64, offset=1)
    cross = row // 4 != col // 4
    row, col = row[cross], col[cross]
    assert len(row) == 1920
    rows, labels = [], []
    for member in range(16):
        for group in range(16):
            target = int(x[member, group].argmax()) + 1
            outside = x[member].flatten().clone()
            outside[4 * group : 4 * group + 4] = 0
            for competitor in range(5):
                if competitor == target:
                    continue
                contrast = torch.zeros(64, dtype=torch.float64)
                contrast[4 * group + target - 1] = 1
                if competitor:
                    contrast[4 * group + competitor - 1] = -1
                feature = contrast[row] * outside[col] + outside[row] * contrast[col]
                rows.append(feature)
                labels.append((member, group, target, competitor))
    matrix = torch.stack(rows)
    norms = (matrix * matrix).sum(1)
    assert matrix.shape == (1024, 1920)
    assert bool(((norms == 15) | (norms == 30)).all())
    return matrix, norms, row, col, labels


def project(weight, feature, squared_norm):
    margin = float(torch.dot(feature, weight))
    if margin < 1.0:
        weight.add_(feature, alpha=(1.0 - margin) / float(squared_norm))
        return True
    return False


def unpack(weight, row, col):
    matrix = torch.zeros((64, 64), dtype=torch.float64)
    matrix[row, col] = weight
    matrix[col, row] = weight
    return matrix.numpy().copy()


def fit(clean, checkpoint):
    """One deterministic attempt. No evaluation data or outcome-driven parameters."""
    features, norms, row, col, _ = constraints(clean)
    weight = torch.zeros(1920, dtype=torch.float64)
    history = []
    corrections = 0
    reason = "epoch_limit"
    for epoch in range(1, EPOCHS + 1):
        changed = 0
        for feature, norm in zip(features, norms, strict=True):
            changed += int(project(weight, feature, norm))
        corrections += changed
        margins = features @ weight
        norm = float(torch.linalg.vector_norm(weight))
        if not bool(torch.isfinite(weight).all()):
            raise ValueError("Nonfinite fit")
        record = {
            "epoch": epoch,
            "min_margin": float(margins.min()),
            "max_violation": max(0.0, 1.0 - float(margins.min())),
            "violated": int((margins < 1.0 - TOLERANCE).sum()),
            "weight_norm": norm,
            "corrections": changed,
            "cumulative_corrections": corrections,
            "constraint_visits": epoch * 1024,
        }
        history.append(record)
        checkpoint(record)
        if record["violated"] == 0:
            reason = "margin_target"
            break
        if norm > 1e6:
            reason = "norm_limit"
            break
    return unpack(weight, row, col), {
        "stop_reason": reason,
        "history": history,
        "unique_clean_keys": 16,
        "clean_presentations": 16 * len(history),
        "constraint_visits": 1024 * len(history),
        "corrections": corrections,
    }


def finalize(raw, baseline):
    baseline_norm = float(np.linalg.norm(baseline))
    raw_norm = float(np.linalg.norm(raw))
    factor = baseline_norm / raw_norm if raw_norm else 0.0
    scaled = raw * factor
    quantized = np.rint(scaled / GRID) * GRID
    assert np.array_equal(quantized, quantized.T)
    assert all(not quantized[g : g + 4, g : g + 4].any() for g in range(0, 64, 4))
    assert np.max(np.abs(quantized - scaled)) <= GRID / 2
    quantized.flags.writeable = False
    return quantized, {
        "scale": factor,
        "raw_frobenius": raw_norm,
        "baseline_frobenius": baseline_norm,
        "quantized_frobenius": float(np.linalg.norm(quantized)),
        "grid": GRID,
        "max_rounding_error": float(np.max(abs(quantized - scaled))),
    }
