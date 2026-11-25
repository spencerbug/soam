"""Bounded, no-fit synthetic and fixture-only checks for active-matched capacity."""

import json

import numpy as np
import torch

from soam.capacity.data import corpus, patterns
from soam.sparse_modulation.common import (
    MANIFEST,
    ROOT,
    fixed_map,
    inventory,
    route_jaccard,
    score_arrays,
)


def test_frozen_ids_and_charge_totals():
    frozen = json.loads((ROOT / "reports/sparse-modulation-a/trial-inventory.json").read_text())
    for tr, n, basename in (("A", 24, "manifest.json"), ("B", 26, "manifest-v1.json")):
        manifest = json.loads(
            (ROOT / f"reports/sparse-modulation-{tr.lower()}/{basename}").read_text()
        )
        rows = inventory(tr, manifest)
        assert rows == frozen[tr]
        assert len({r["id"] for r in rows}) == len(rows)
        assert sum(r["kind"] != "bank" for r in rows) == n
        assert sum(r["kind"] == "compiler" for r in rows) == (10 if tr == "B" else 0)
        for row in rows:
            if row["allocation_id"]:
                alloc = next(r for r in rows if r["id"] == row["allocation_id"])
                assert (
                    alloc["kind"] == "compiler"
                    and alloc["root"] == row["root"]
                    and alloc["load"] == row["load"]
                )


def test_maps_bank_prefix_and_mask_splits_on_a_fixture_only():
    cfg = json.loads(MANIFEST.read_text())
    cfg.update(projection_seed=25112599, loads=[8, 24])
    p = fixed_map("P64", cfg)
    assert torch.equal(p, fixed_map("P64", cfg))
    assert torch.allclose(p.T @ p, torch.eye(16, dtype=torch.float64), atol=1e-12)
    bank = patterns(25112591, cfg)
    sets = {s: corpus(bank[:8], 25112591, s, cfg) for s in ("train", "validation", "screen")}
    for j in range(8):
        t, v, s = [set(d["mask_ids"][d["identity"] == j].tolist()) for d in sets.values()]
        assert not (t & v or t & s or v & s)
    big = corpus(bank, 25112591, "screen", cfg)
    assert torch.equal(big["x"][:512], sets["screen"]["x"])


def test_scoring_ties_zero_sign_mask_errors_and_worst():
    cfg = json.loads(MANIFEST.read_text())
    bank = torch.tensor([[1.0, 1.0], [-1.0, -1.0]], dtype=torch.float64)
    ids = torch.arange(2).repeat_interleave(64)
    target = bank[ids]
    pred = target.clone()
    pred[0] = 0  # sign +1 yields exact target, but equal nearest distances fails identity
    pred[64:71, 0] = 1.0
    x = target.clone()
    x[:, 0] = 0
    s = score_arrays(pred.numpy(), {"y": target, "x": x, "identity": ids}, bank, cfg)
    assert s["exact_hits"] == 121 and s["exact_hits_per_target"] == [64, 57]
    assert s["identity_hits"] == 120 and s["erased_errors"] == 7 and s["visible_errors"] == 0
    assert not s["qualifies"]


def test_known_jaccard_without_target_imbalance():
    routes = np.array([[0, 1], [0, 1], [2, 3], [2, 3]])
    out = route_jaccard(routes, np.array([0, 0, 1, 1]))
    assert out == {"same": 1.0, "different": 0.0, "excess": 1.0}
