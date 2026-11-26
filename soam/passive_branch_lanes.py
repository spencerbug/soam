"""PB1 symmetric sensory memory, shared retained/restart kernel and provenance of actual reads."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=1, allow_nan=False) + "\n")
    temp.replace(path)


def symbols(x):
    return (x.argmax(axis=-1) + 1).astype(np.uint8) * x.any(axis=-1)


def sensory(x, observed):
    require(
        x.shape == (16, 4)
        and x.dtype == np.float64
        and np.all((x == 0) | (x == 1))
        and np.all(x.sum(1) <= 1)
        and x.sum() == observed,
        "Invalid ordinary sensory input",
    )


def fit_cue(clean):
    require(
        clean.shape == (16, 16, 4)
        and clean.dtype == np.float64
        and np.all((clean == 0) | (clean == 1))
        and np.all(clean.sum(2) == 1),
        "Clean sensory acquisition",
    )
    s = clean.reshape(16, 64)
    require(np.unique(s, axis=0).shape[0] == 16, "Duplicate acquired cue")
    centered = s - 0.25
    w = (centered.T @ centered) / 16
    for g in range(16):
        block = slice(4 * g, 4 * g + 4)
        w[block, block] = 0
    require(np.array_equal(w, w.T), "Cue weight symmetry")
    w.flags.writeable = False
    return w


def lanes(w, obs, late, prior):
    require(w.dtype == np.float64 and w.shape == (64, 64), "Invalid acquired cue matrix")
    free = np.flatnonzero(~obs.any(axis=1))
    known = obs.any(axis=1)
    fields = np.zeros((16, 4), dtype=np.float64)
    for g in free:
        fields[g] = w[4 * g : 4 * g + 4] @ obs.reshape(64)
    order = np.argsort(-fields[free], axis=1, kind="stable")
    ordered = np.take_along_axis(fields[free], order, axis=1)
    pivot_pos = int(np.argmin(ordered[:, 0] - ordered[:, 1]))
    pivot = int(free[pivot_pos])
    seeds = order[pivot_pos, :2].astype(np.uint8)
    if prior is not None:
        require(
            prior.shape == (2, 16, 4)
            and prior.dtype == np.float64
            and np.all((prior == 0) | (prior == 1))
            and np.all(prior.sum(axis=2) <= 1),
            "Invalid warm state",
        )
    init = np.repeat(obs[None], 2, axis=0) if prior is None else prior.copy()
    init[:, known] = obs[known]
    terminal = init.copy()
    states = np.empty((2, 3, 16), dtype=np.uint8)
    visit = np.full((2, 2, 16), -1, dtype=np.int8)
    field_trace = np.zeros((2, 2, 16, 4), dtype=np.float64)
    energy = np.empty((2, 3), dtype=np.float64)
    for lane in range(2):
        s = terminal[lane]
        s[pivot] = 0
        s[pivot, seeds[lane]] = 1
        v = s.reshape(64)
        states[lane, 0] = symbols(s)
        energy[lane, 0] = -0.5 * (v @ w @ v)
        itinerary = free if lane == 0 else free[::-1]
        for t in range(2):
            running = energy[lane, t]
            for g in itinerary:
                f = w[4 * g : 4 * g + 4] @ v
                field_trace[lane, t, g] = f
                top = f.max()
                best = np.flatnonzero(f == top)
                old = f @ s[g]
                visit[lane, t, g] = 0
                if len(best) == 1 and top > 0 and top > old:
                    vspot = int(best[0])
                    s[g] = 0
                    s[g, vspot] = 1
                    running -= top - old
                    visit[lane, t, g] = vspot + 1
            states[lane, t + 1] = symbols(s)
            energy[lane, t + 1] = -0.5 * (v @ w @ v)
            require(
                running == energy[lane, t + 1]
                and running <= energy[lane, t]
                and np.array_equal(s[known], obs[known]),
                "Cue clamp or energy discrepancy",
            )
    scores = np.zeros(2)
    support = np.zeros((2, 2, 4))
    if late is not None:
        ids = np.flatnonzero(late.any(axis=1))
        for i in range(2):
            withheld = terminal[i].copy()
            withheld[ids] = 0
            for j, g in enumerate(ids):
                f = w[4 * g : 4 * g + 4] @ withheld.reshape(64)
                support[i, j] = f
                c = int(late[g].argmax())
                scores[i] += f[c] - np.max(f[np.arange(4) != c])
    weights = np.full(2, 0.5)
    if scores[0] != scores[1]:
        weights[:] = 0.0
        weights[scores.argmax()] = 1.0
    return {
        "states": states,
        "terminal": terminal,
        "visit": visit,
        "energy": energy,
        "pivot": np.int64(pivot),
        "categories": seeds,
        "seed_fields": fields,
        "scores": scores,
        "weights": weights,
        "support_fields": support,
        "preseed": symbols(init),
        "visit_fields": field_trace,
    }


def first(W, x):
    """No context, identity, feature, future observation or order index enters these lanes."""
    sensory(x, 10)
    return lanes(W, x, None, None)


def second(W, x, h, prior=None):
    """Cold has only observed x/h; warm adds the two G1 sensory states."""
    sensory(x, 10)
    sensory(h, 2)
    require(not np.any(h.any(1) & x.any(1)), "Overlapping passive glimpses")
    return lanes(W, x + h, h, prior)
