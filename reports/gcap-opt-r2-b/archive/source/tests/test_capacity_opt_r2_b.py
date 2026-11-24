"""Analytic and synthetic, no-fit tests of the proposed CUE replay reordering."""

import numpy as np
import pytest

from soam.capacity.opt_r2_b import balance_block


def by_hand(block, slots):
    by_identity = {}
    for position, index in enumerate(block.flat):
        by_identity.setdefault(index // slots, []).append(position)
    destinations = [[] for _ in range(50)]
    position_order = [pos for group in by_identity.values() for pos in group]
    for turn, position in enumerate(position_order):
        destinations[turn % 50].append(position)
    return np.array([[block.flat[pos] for pos in sorted(batch)] for batch in destinations])


@pytest.mark.parametrize("case", ["typical", "skewed", "single", "all_unique"])
def test_equal_multiset_and_batch_counts_even_under_imbalance(case):
    rng = np.random.default_rng(413)
    slots = 33
    if case == "typical":
        source = rng.integers(0, 32 * slots, size=1600)
    elif case == "skewed":
        source = rng.permutation([0] * 1568 + list(range(1, 33)))
        source[source != 0] *= slots
    elif case == "single":
        source = np.repeat(32, 1600)
    else:
        source = np.arange(1600)
        slots = 1
    block = np.asarray(source, dtype=np.int64).reshape(50, 32)
    before = block.copy()
    result = balance_block(block, slots)
    assert result.dtype == np.int64 and result.shape == (50, 32)
    assert np.array_equal(result, by_hand(block, slots))
    assert np.array_equal(result, balance_block(block.copy(), slots))
    assert np.array_equal(block, before)
    assert np.array_equal(np.sort(block, axis=None), np.sort(result, axis=None))
    assert not np.shares_memory(block, result)
    ids = result // slots
    for ident in np.unique(ids):
        counts = (ids == ident).sum(axis=1)
        assert counts.max() - counts.min() <= 1
    if case == "typical":
        original_diversity = np.mean([len(np.unique(row // slots)) for row in block])
        balanced_diversity = np.mean([len(np.unique(row)) for row in ids])
        assert balanced_diversity > original_diversity


def test_reject_partial_and_bad_blocks():
    for block, slots in [
        (np.zeros((49, 32), dtype=np.int64), 33),
        (np.zeros((50, 32), dtype=np.float64), 33),
        (-np.ones((50, 32), dtype=np.int64), 33),
        (np.zeros((50, 32), dtype=np.int64), 0),
    ]:
        with pytest.raises(ValueError):
            balance_block(block, slots)
