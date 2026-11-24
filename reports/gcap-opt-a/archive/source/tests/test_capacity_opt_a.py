"""Unfitted numerical contracts for fixed learning-rate decay and shared receipts."""

import itertools
import json
import math

import numpy as np
import pytest
import torch

from soam.capacity.opt_a import TRACK_MANIFEST, decay_rate
from soam.capacity.opt_common import Exposure, content_hash, inventory


def test_fixed_schedule_and_unique_locked_inventory():
    assert all(decay_rate(i) == 0.01 for i in range(1, 601))
    tail = [decay_rate(i) for i in range(600, 1201)]
    assert all(a > b for a, b in itertools.pairwise(tail))
    assert tail[-1] == 0.001
    assert math.isclose(decay_rate(900), math.sqrt(0.01 * 0.001))
    with pytest.raises(ValueError):
        decay_rate(1201)
    rows = inventory("A", json.loads(TRACK_MANIFEST.read_text()))
    assert len({r["id"] for r in rows}) == 28
    assert sum(r["model"] != "BANK" for r in rows) == 26
    assert rows[0]["root"] not in {r["root"] for r in rows[1:]}


def test_exposure_hashes_intended_pair_and_clean_identity():
    idx = np.array([0, 2, 3, 5])
    masks = torch.tensor([4, -1, 8, -1])
    target = torch.ones(4, 3, dtype=torch.float64)
    cue = target.clone()
    cue[[0, 2], 0] = 0
    fixed = Exposure(None, 2, 3)
    fixed(1, idx, cue, target, masks)

    def altered(update, indices, x, y):
        xx = x.clone()
        xx[0] = torch.tensor([1.0, 0.0, 1.0])
        return xx, np.array([9, -1, 8, -1])

    broad = Exposure(altered, 2, 3)
    broad(1, idx, cue, target, masks)
    a, b = fixed.receipt(), broad.receipt()
    assert a["pattern_clean"] == b["pattern_clean"]
    assert a["pattern_mask"] != b["pattern_mask"] and a["cues"] != b["cues"]
    assert a["distinct_records_including_clean"] == 4 and a["clean_presentations"] == 2
    assert a["distinct_erased_masks_per_target"] == [1, 1]


def test_prefix_digest_rejects_changed_optimizer_or_tensor_dtype():
    first = {"groups": [{"lr": 0.01}], "value": torch.ones(2, dtype=torch.float64)}
    equal = {"value": first["value"].clone(), "groups": [{"lr": 0.01}]}
    assert content_hash(first) == content_hash(equal)
    equal["groups"][0]["lr"] = 0.001
    assert content_hash(first) != content_hash(equal)
    equal["groups"][0]["lr"] = 0.01
    equal["value"] = first["value"].float()
    assert content_hash(first) != content_hash(equal)
