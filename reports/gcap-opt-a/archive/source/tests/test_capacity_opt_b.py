"""No-fit checks of the GCAP-OPT coverage sampling intervention."""

import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
import torch

from soam.capacity.data import corpus, rng
from soam.capacity.opt_b import CoverageSampler

CONFIG = json.loads(
    (Path(__file__).parents[1] / "docs/protocols/gated_capacity_dev_v1.json").read_text()
)
ROOT = 731116
BANK = torch.tensor([[1, -1] * 8, [-1, 1] * 8], dtype=torch.float64)


def test_coverage_mask_pool_matches_partition_and_contains_entire_practice_set():
    sampler = CoverageSampler(BANK, ROOT, CONFIG)
    for identity in range(len(BANK)):
        train, validation, screen = np.split(
            rng(ROOT, identity, "mask_partition").permutation(1820), [600, 1200]
        )
        pooled = set(sampler.mask_ids[identity])
        assert len(pooled) == 600 and pooled == set(train)
        assert pooled.isdisjoint(validation) and pooled.isdisjoint(screen)
        legacy = corpus(BANK, ROOT, "train", CONFIG)
        practiced = set(legacy["mask_ids"][legacy["identity"] == identity].tolist()) - {-1}
        assert len(practiced) == 32 and practiced < pooled
    assert sum(sampler.resource_bytes.values()) == (1820 * 4 + len(BANK) * 600) * 8


def test_coverage_preserves_slots_targets_and_uses_uniform_replacement():
    fixed = corpus(BANK, ROOT, "train", CONFIG)
    # A repeated slot forces two potential masks for one target and tests replacement.
    indices = np.tile([0, 32, 0, 36, 65], 400)
    x, y = fixed["x"][indices], fixed["y"][indices]
    x_before, y_before = x.clone(), y.clone()
    sampler = CoverageSampler(BANK, ROOT, CONFIG)
    replay = CoverageSampler(BANK, ROOT, CONFIG)
    expected_rng = rng(ROOT, "gcap-opt-b", "coverage_draws")
    digests = [hashlib.sha256(), hashlib.sha256()]
    for update in (1, 2):
        altered, actual = sampler(update, indices, x, y)
        reproduced, repeated_ids = replay(update, indices, x, y)
        ids = indices // 33
        clean = indices % 33 == 32
        rows = np.flatnonzero(~clean)
        expected = sampler.mask_ids[ids[rows], expected_rng.integers(600, size=len(rows))]
        assert np.array_equal(actual[rows], expected)
        assert set(actual[clean]) == {-1}
        assert len(set(actual)) > 32
        assert altered.dtype == torch.float64
        assert torch.equal(altered[clean], y[clean])
        assert torch.equal((altered[~clean] == 0).sum(1), torch.full((len(rows),), 4))
        assert torch.equal(altered[altered != 0], y[altered != 0])
        assert torch.equal(altered, reproduced) and np.array_equal(actual, repeated_ids)
        for mask_id in np.unique(actual[rows]):
            where = np.flatnonzero(actual == mask_id)[0]
            coordinates = np.flatnonzero(altered[where].numpy() == 0)
            assert tuple(coordinates) == MASKS[mask_id]
        digests[update - 1].update(actual.tobytes())
    assert digests[0].digest() != digests[1].digest()
    assert torch.equal(x, x_before) and torch.equal(y, y_before)


MASKS = list(combinations(range(16), 4))


def test_clean_only_and_invalid_slots():
    fixed = corpus(BANK, ROOT, "train", CONFIG)
    sampler = CoverageSampler(BANK, ROOT, CONFIG)
    clean = np.array([32, 65])
    x, y = fixed["x"][clean], fixed["y"][clean]
    result, masks = sampler(1, clean, x, y)
    assert torch.equal(result, x) and masks.tolist() == [-1, -1]
    with pytest.raises(ValueError, match="record index"):
        sampler(2, np.array([-1, 100]), x, y)
