"""Round-two algebra, identity and paired-outcome checks, without model fitting."""

import json

import numpy as np
import pytest
import torch

from soam.capacity.opt_r2_a import direction
from soam.capacity.opt_r2_common import ROOT, inventory, stream_plan
from soam.capacity.opt_r2_evaluation import compare


def test_veto_and_descent_before_adam():
    e = torch.tensor([1.0, 0.0], dtype=torch.float64)
    zero = torch.zeros_like(e)
    for v in (e, zero, torch.tensor([0.0, 1.0], dtype=e.dtype)):
        value, stats = direction(e, v, zero)
        assert torch.equal(value, e + v) and stats["accepted"] == 0
    for ee, v in ((zero, e), (e, -e)):
        p, stats = direction(ee, v, zero)
        assert torch.equal(p, ee + v) and stats["accepted"] == 0
    value, stats = direction(e, -10 * e, zero)
    assert stats["veto"] and torch.equal(value, -9 * e)
    v = torch.tensor([-0.5, 1.0], dtype=e.dtype)
    p, stats = direction(e, v, zero)
    g = e + v
    assert stats["accepted"] and torch.isclose(p.norm(), g.norm())
    assert p.dot(e) > 0 and p.dot(g) > 0
    r = -(g + p) / 2
    assert (g + r).dot(p + r) < 0
    q, stats = direction(e, v, r)
    assert stats["veto"] and torch.equal(q, g)


def test_block_integrity_and_exact_finite_inventory():
    a = json.loads((ROOT / "reports/gcap-opt-r2-a/manifest.json").read_text())
    b = json.loads((ROOT / "reports/gcap-opt-r2-b/manifest.json").read_text())
    rows = inventory("A", a) + inventory("B", b)
    assert len(rows) == 32 and sum(r["model"] != "BANK" for r in rows) == 30
    assert len({r["id"] for r in rows}) == 32
    cfg = {"batch_size": 32, "cue_counts": {"train": 32}}
    with pytest.raises(RuntimeError, match="multiset"):
        stream_plan(431, 1056, 50, cfg, lambda arr, slots: np.zeros_like(arr))


def test_mask_level_error_exchange_and_crossings(tmp_path):
    # All toy associations receive 64 explicit cue IDs. Swap two kinds of error on target zero.
    ids = np.repeat(np.arange(32), 64)
    base = {
        "root": 651,
        "ids": ids,
        "masks": np.tile(np.arange(64), 32),
        "validation_ids": np.repeat(np.arange(32), 32),
        "validation_masks": np.tile(np.arange(32), 32),
        "validation_correct": np.ones(1024, dtype=bool),
    }
    for arm in ("anchor", "candidate"):
        d = tmp_path / arm
        d.mkdir()
        erased = np.zeros(2048, dtype=int)
        visible = np.zeros_like(erased)
        if arm == "anchor":
            erased[:7] = 1
        else:
            erased[1:7] = 1
            visible[7] = 1
        np.savez(d / "aligned.npz", **base, erased=erased, visible=visible)
    result = compare(tmp_path / "anchor", tmp_path / "candidate")
    r = result["per_association"][0]
    assert r["joint_wrong"] == 6 and r["expected_joint_wrong"] == 49 / 64
    assert r["repairs"] == r["losses"] == 1 and r["net"] == 0 and r["missing_only_net"] == 1
    assert r["visible_only_losses"] == 1 and not r["anchor_qualifies_worst"]
    assert result["hard"]["ids"] == list(range(8))
