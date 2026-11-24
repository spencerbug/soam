"""Deterministic GCAP-D1 pattern banks and disjoint corruption streams."""

import hashlib
from itertools import combinations

import numpy as np
import torch

DTYPE = torch.float64


def seed(*parts):
    text = "/".join(map(str, ("gcap-dev-v1", *parts))).encode()
    return int.from_bytes(hashlib.sha256(text).digest()[:8], "little") % (2**63)


def rng(*parts):
    return np.random.default_rng(seed(*parts))


def patterns(root, config):
    generator = rng(root, "patterns")
    bank = []
    for _ in range(config["max_pattern_proposals"]):
        proposal = 2 * generator.integers(0, 2, size=config["dimension"]) - 1
        if all(
            np.count_nonzero(proposal != previous) >= config["minimum_hamming"] for previous in bank
        ):
            bank.append(proposal)
        if len(bank) == max(config["loads"]):
            return torch.tensor(np.array(bank), dtype=DTYPE)
    raise RuntimeError("Insufficient separated patterns within proposal ceiling")


def projections(n, config):
    generator = rng(config["projection_seed"], n, "projection")
    result = []
    for _ in range(2):
        q, r = np.linalg.qr(generator.normal(size=(n, config["dimension"])))
        signs = np.sign(np.diag(r))
        signs[signs == 0] = 1
        result.append(torch.tensor(q * signs / np.sqrt(2), dtype=DTYPE))
    return result


def corpus(bank, root, split, config):
    splits = ("train", "validation", "screen")
    if split not in splits:
        raise ValueError(split)
    masks = list(combinations(range(config["dimension"]), config["erased"]))
    bounds = np.r_[0, np.cumsum(config["mask_pool_sizes"])]
    if bounds[-1] != len(masks):
        raise ValueError("Mask pools must partition all masks")
    position = splits.index(split)
    xs, ys, identities, mask_ids = [], [], [], []
    for j, pattern in enumerate(bank):
        permutation = rng(root, j, "mask_partition").permutation(len(masks))
        pool = permutation[bounds[position] : bounds[position + 1]]
        chosen = rng(root, j, split, "masks").choice(
            pool, config["cue_counts"][split], replace=False
        )
        for mask_id in [*chosen, *([-1] if split == "train" else [])]:
            x = pattern.clone()
            if mask_id >= 0:
                x[list(masks[mask_id])] = 0
            xs.append(x)
            ys.append(pattern.clone())
            identities.append(j)
            mask_ids.append(int(mask_id))
    return {
        "x": torch.stack(xs),
        "y": torch.stack(ys),
        "identity": torch.tensor(identities),
        "mask_ids": torch.tensor(mask_ids),
    }
