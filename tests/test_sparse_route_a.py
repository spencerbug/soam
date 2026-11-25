"""Finite algebra with anonymous inputs only; no fitted model or fresh scientific queries."""

import numpy as np
import torch

from soam.sparse_modulation.route_diag_a import (
    assign,
    choose_slot,
    compare,
    donor_positions,
    guards,
)
from soam.sparse_modulation.route_diag_common import forward_rows
from soam.sparse_modulation.track_a import Addressed


def test_window_clean_exclusion_and_repeated_presentation_weight():
    ids = np.arange(24).repeat(33)
    masks = np.tile([*range(32), -1], 24)
    rows = np.full((102, 32), 32, dtype=np.int64)
    rows[0, 0] = 0  # just outside the chosen 100-update window
    rows[1, 0:2] = 1  # repeated record, two eligible presentations
    rows[100, 0] = 33
    rows[101, 0] = 66  # after selection
    d = donor_positions(rows, ids, masks, 101, 25112591)
    assert set(d[0]) == {32, 33} and set(d[1]) == {3200}
    assert np.all(d[2:] == -1)


def test_same_slot_fallback_and_unconditional_donor_multiset():
    normal = np.tile(np.arange(10, dtype=np.uint8), (3, 1))
    training = np.array(
        [[10, *range(1, 10)], [11, *range(1, 10)], [0, *range(1, 10)]], dtype=np.uint8
    )
    d = assign(normal, training, np.arange(3).reshape(3, 1), 25112591)
    assert d["slot"].tolist() == [0, -1, -1]
    assert np.array_equal(d["hybrids"][1:, 0], normal[1:])
    assert d["hybrids"][0, :, 0].tolist() == [10, 11]
    assert sorted(d["donors"][:, 0]) == sorted(d["donors"][:, 1])
    assert d["donors"][d["eligible"]].tolist() == [[0, 1]]
    assert choose_slot(normal[0], training[0], training[0], list(range(10))) == -1


def test_only_changed_queries_trigger_extra_forwards():
    model = Addressed("modulated", 25112591, 24, {"projection_seed": 25112599})
    x = torch.tensor([[1.0, -1.0, 0.0, 1.0] * 4] * 2, dtype=torch.float64)
    args = (model, x, {"x": x}, "modulated", lambda: None)
    base, n = forward_rows(*args)
    assert n == 2
    mask = np.array([False, True])
    h = base["routes"].copy()
    h[1, 0] = next(j for j in range(64) if j not in h[1])
    copied, n = forward_rows(*args, overrides=h, fallback=base, eligible=mask)
    assert n == 1 and np.array_equal(copied["logits"][0], base["logits"][0])
    assert copied["rank_comparisons"][1] == 0
    assert np.array_equal(copied["routes"], h)


def test_joint_whole_hard_and_opportunity_boundaries():
    ids = np.arange(24).repeat(64)
    o = np.ones(1536, bool)
    o.reshape(24, 64)[:, :8] = False

    def scores(e):
        return {
            "exact": e.copy(),
            "id_correct": e.copy(),
            "erased_wrong": (~e).astype(int),
            "visible_wrong": np.zeros(len(e), int),
        }

    base = scores(o)
    better = scores(o)
    for i in list(range(0, 1536, 64)) + list(range(1, 7 * 64, 64)):
        better["exact"][i] = True
    elig = np.ones(1536, bool)
    hard = list(range(8))
    assert compare(better, base, elig)["net"] == 31
    assert guards(better, base, base, elig, ids, hard)["joint"]
    better["exact"][0] = False
    assert not guards(better, base, base, elig, ids, hard)["guards"]["net_vs_ordinary"]
    result = guards(better, base, scores(np.ones(1536, bool)), elig, ids, hard)
    assert not result["opportunity_sufficient"] and not result["joint"]
