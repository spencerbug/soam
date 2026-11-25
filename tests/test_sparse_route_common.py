"""Fixture-only checks. No optimizer, learned allocation, or scientific roots."""

import hashlib

import pytest
import torch

from soam.capacity.data import corpus
from soam.capacity.models import fingerprint
from soam.sparse_modulation.common import MANIFEST
from soam.sparse_modulation.route_diag_common import (
    ACTIVITY,
    forward_rows,
    fresh_screen,
    json_file,
    score_predictions,
    stream,
    verify_lock,
)
from soam.sparse_modulation.track_a import Compact

FIXTURE = 25112591


def test_stream_and_fixture_mask_order_are_disjoint_and_deterministic():
    bank = torch.ones((3, 16), dtype=torch.float64)
    bank[1, ::2] = -1
    bank[2, 1::2] = -1
    cfg = json_file(MANIFEST)
    data = fresh_screen(bank, FIXTURE, cfg)
    assert set(data) == {"x", "y", "identity", "mask_ids"}
    assert all(torch.equal(v, fresh_screen(bank, FIXTURE, cfg)[k]) for k, v in data.items())
    for j in range(3):
        masks = data["mask_ids"][data["identity"] == j].tolist()
        assert len(masks) == len(set(masks)) == 64
        for split in ("train", "validation", "screen"):
            past = corpus(bank, FIXTURE, split, cfg)
            assert set(masks).isdisjoint(past["mask_ids"][past["identity"] == j].tolist())
    assert torch.all((data["x"] == 0).sum(-1) == 4)
    known = hashlib.sha256(b"sm-route-diag-v1/25112577/25112591/7/fresh-screen").digest()
    assert stream(FIXTURE, 7, "fresh-screen") == int.from_bytes(known[:8], "little") % 2**63


def test_sealed_artifact_requires_exact_bytes(tmp_path):
    p = tmp_path / "mock"
    p.write_bytes(b"original")
    wanted = hashlib.sha256(b"original").hexdigest()
    verify_lock(p, wanted)
    p.write_bytes(b"altered")
    with pytest.raises(ValueError, match="mismatch"):
        verify_lock(p, wanted)


def test_historical_score_including_tie_zero_and_single_query_no_write():
    cfg = json_file(MANIFEST)
    bank = torch.tensor([[1] * 16, [-1] * 16], dtype=torch.float64)
    ids = torch.arange(2).repeat_interleave(64)
    y = bank[ids]
    x = y.clone()
    x[:, :4] = 0
    data = {"x": x, "y": y, "identity": ids}
    pred = y.numpy().copy()
    pred[0] = 0
    pred[64, 0] = 1
    pred[65, 5] = 1
    m, q = score_predictions(pred, data, bank, cfg)
    assert m["exact_hits"] == 126 and m["identity_hits"] == 127 and not q["id_correct"][0]
    assert (q["erased_wrong"].sum(), q["visible_wrong"].sum()) == (1, 1)
    model = Compact("FF20", FIXTURE, 24, {"projection_seed": 25112599})
    before = fingerprint(model)
    out, n = forward_rows(model, bank, {"x": x[:1]}, "FF20", lambda: None)
    assert (
        n == 1
        and out["activity"].reshape(-1).tolist() == [20, 0, 20, 0]
        and fingerprint(model) == before
    )


def test_missing_numerical_participation_is_rejected():
    class FalselyActive:
        def __call__(self, x, **kwargs):
            shape = (1, 1)
            e = {
                k: torch.full(shape, n, dtype=torch.long)
                for k, n in zip(ACTIVITY, (20, 0, 19, 0), strict=True)
            }
            return x, e

    x = torch.ones(1, 16, dtype=torch.float64)
    with pytest.raises(ValueError, match="count mismatch"):
        forward_rows(FalselyActive(), x, {"x": x}, "FF20", lambda: None)
