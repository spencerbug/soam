"""Frozen independent key/payload banks, masked views, digest and sign scoring."""

import hashlib
from itertools import combinations

import numpy as np
import torch


def seed(*parts):
    key = "/".join(map(str, ("soam-info-v1", *parts))).encode("utf-8")
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % 2**63


def array_digest(value):
    if isinstance(value, torch.Tensor):
        value = value.detach().cpu().numpy()
    a = np.asarray(value)
    if a.dtype.kind not in "biuf":
        raise TypeError(f"Unsupported array dtype: {a.dtype}")
    a = np.asarray(a, dtype=a.dtype.newbyteorder("<"), order="C")
    h = hashlib.sha256(b"soam-info-array-v1\0")
    h.update(a.dtype.str.encode("ascii") + b"\0")
    h.update(",".join(map(str, a.shape)).encode("ascii") + b"\0")
    h.update(a.tobytes(order="C"))
    return h.hexdigest()


def make_bank(root):
    gen = np.random.default_rng(seed(root, "keys"))
    keys = []
    for _ in range(1_000_000):
        key = 2 * gen.integers(0, 2, size=16) - 1
        if all(np.count_nonzero(previous != key) >= 6 for previous in keys):
            keys.append(key)
            if len(keys) == 32:
                break
    else:
        raise RuntimeError("Exhausted the key proposal budget without a 32-key bank")
    pgen = np.random.default_rng(seed(root, "payloads"))
    payloads = 2 * pgen.integers(0, 2, size=(32, 16)) - 1
    return torch.tensor(np.array(keys), dtype=torch.float64), torch.tensor(
        payloads, dtype=torch.float64
    )


def records(keys, payloads, root, split):
    if keys.shape != payloads.shape or len(keys.shape) != 2 or keys.shape[1] != 16:
        raise ValueError("Expected equally sized [M,16] key and payload arrays")
    bounds = {"train": (0, 600, 32), "validation": (600, 1200, 32), "screen": (1200, 1820, 64)}
    if split == "clean":
        mask = np.full((len(keys), 1), -1, dtype=np.int64)
    else:
        if split not in bounds:
            raise ValueError(f"Unknown split {split}")
        lower, upper, n = bounds[split]
        selected = []
        for t in range(len(keys)):
            domain = np.random.default_rng(seed(root, t, "mask-partition")).permutation(1820)
            rng = np.random.default_rng(seed(root, t, split, "masks"))
            draw = rng.choice(domain[lower:upper], n, replace=False)
            selected.append(np.append(draw, -1) if split == "train" else draw)
        mask = np.array(selected, dtype=np.int64)
    identity = torch.arange(len(keys), dtype=torch.int64).repeat_interleave(mask.shape[1])
    mask_id = torch.from_numpy(mask.ravel())
    x = keys[identity].clone()
    idx = torch.where(mask_id >= 0)[0]
    if len(idx):
        coords = torch.tensor(list(combinations(range(16), 4)), dtype=torch.int64)
        x[idx[:, None], coords[mask_id[idx]]] = 0
    return {"x": x, "y": payloads[identity].clone(), "identity": identity, "mask_ids": mask_id}


def score_payload(pred_signed, target, identity):
    p, y, ids = [
        np.asarray(t.detach().cpu() if isinstance(t, torch.Tensor) else t)
        for t in (pred_signed, target, identity)
    ]
    if (
        p.shape != y.shape
        or p.ndim != 2
        or p.shape[1] != 16
        or ids.shape != (len(p),)
        or not len(p)
        or not np.all(np.abs(p) == 1)
        or not np.all(np.abs(y) == 1)
    ):
        raise ValueError("Expected aligned signed 16-bit payloads and target identities")
    if ids.dtype.kind not in "iu" or ids.min() != 0 or len(np.unique(ids)) != ids.max() + 1:
        raise ValueError("Expected consecutive integer key identities")
    err = p != y
    exact = ~err.any(axis=1)
    total = np.bincount(ids)
    exact_by_key = np.bincount(ids[exact], minlength=len(total))
    wrong_by_key = [int(err[ids == t].sum()) for t in range(len(total))]
    return {
        "queries": len(p),
        "exact_hits": int(exact.sum()),
        "exact_recall": float(exact.mean()),
        "bit_errors": int(err.sum()),
        "ber": float(err.mean()),
        "per_key_queries": total.tolist(),
        "per_key_exact_hits": exact_by_key.tolist(),
        "per_key_bit_errors": wrong_by_key,
        "per_bit_errors": err.sum(axis=0).tolist(),
        "worst_key_exact": float((exact_by_key / total).min()),
    }
