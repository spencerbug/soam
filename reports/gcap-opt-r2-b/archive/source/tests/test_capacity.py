"""Scientific invariants for the bounded GCAP-D1 development screen."""

import json
from pathlib import Path

import pytest
import torch

from soam.capacity.data import corpus, patterns, projections
from soam.capacity.engine import plateau, qualifies, score
from soam.capacity.models import Memory, bank_recall, fingerprint
from soam.capacity.runner import inventory

CONFIG = json.loads(
    (Path(__file__).parents[1] / "docs/protocols/gated_capacity_dev_v1.json").read_text()
)
ROOT = CONFIG["fixture_root"]


def test_patterns_cues_and_projection_preserve_information_boundary():
    bank = patterns(ROOT, CONFIG)
    assert torch.equal(bank, patterns(ROOT, CONFIG))
    distances = (bank[:, None] != bank[None, :]).sum(-1)
    assert distances[~torch.eye(len(bank), dtype=torch.bool)].min() >= CONFIG["minimum_hamming"]
    sets = {
        split: corpus(bank[:8], ROOT, split, CONFIG) for split in ("train", "validation", "screen")
    }
    for j in range(8):
        masks = [
            set(data["mask_ids"][data["identity"] == j].tolist()) - {-1} for data in sets.values()
        ]
        assert not (masks[0] & masks[1] or masks[0] & masks[2] or masks[1] & masks[2])
    for split, data in sets.items():
        assert torch.equal(data["y"], bank[data["identity"]])
        assert torch.all(((data["x"] == 0).sum(-1) == 4) | (data["mask_ids"] == -1))
        assert torch.equal(bank_recall(data["x"], bank[:8]), data["y"])
        assert torch.equal(data["x"], corpus(bank[:8], ROOT, split, CONFIG)["x"])
    ph, pg = projections(16, CONFIG)
    assert torch.allclose(ph.T @ ph + pg.T @ pg, torch.eye(16, dtype=torch.float64), atol=1e-12)


@pytest.mark.parametrize("name", CONFIG["models"])
def test_readonly_reproducible_finite_inference_and_accounting(name):
    model = Memory(name, 16, ROOT, CONFIG)
    before = fingerprint(model)
    x = corpus(patterns(ROOT, CONFIG)[:8], ROOT, "validation", CONFIG)["x"][:4]
    y, state, diagnostics = model(x, diagnostics=True)
    assert torch.isfinite(y).all()
    assert torch.equal(y, model(x)[0])
    assert fingerprint(model) == before
    y.square().mean().backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
    assert fingerprint(model) == before
    if state is not None:
        assert state[0].abs().max() <= 1
    if diagnostics["energy"]:
        energy = torch.stack(diagnostics["energy"])
        assert (energy[1:] - energy[:-1]).max() <= 1e-12
    for n in CONFIG["sizes"]:
        assert (
            Memory(name, n, ROOT, CONFIG).resources()["deployment_bytes"]
            <= CONFIG["deployment_bytes"][str(n)]
        )


def test_joint_gradient_and_content_independent_control():
    model = Memory("GATE", 16, ROOT, CONFIG)
    generator = torch.Generator().manual_seed(124)
    h = (torch.rand((2, 16), generator=generator, dtype=torch.float64) - 0.5).requires_grad_()
    g = (0.6 * torch.rand((2, 16), generator=generator, dtype=torch.float64) + 0.2).requires_grad_()
    s, r = [torch.randn((2, 16), generator=generator, dtype=torch.float64) for _ in range(2)]
    w, v = model.matrices()
    dh, dg = torch.autograd.grad(model.energy(h, g, s, r, w, v).sum(), (h, g))
    q = (g * h) @ w.T + s + model.b
    assert torch.allclose(dh, torch.atanh(h) - g * q, atol=1e-12)
    assert torch.allclose(dg, 0.7 * torch.logit(g) - (g @ v.T + r + model.beta + h * q), atol=1e-12)
    x = patterns(ROOT, CONFIG)[:2]
    mod = Memory("MOD", 16, ROOT, CONFIG)
    h0, g0 = torch.zeros_like(h), torch.full_like(g, 0.5)
    a = mod(x, initial=(h0, g0))[1][1]
    b = mod(x, initial=(h0 + 0.5, g0))[1][1]
    assert torch.equal(a, b)
    a = model(x, initial=(h0, g0))[1][1]
    b = model(x, initial=(h0 + 0.5, g0))[1][1]
    assert not torch.equal(a, b)


def test_full_target_scoring_rejects_hidden_bit_errors():
    bank = patterns(ROOT, CONFIG)[:8]
    ids = torch.arange(8)
    correct = score(bank, bank, bank, ids)
    assert qualifies(correct, CONFIG)
    wrong = bank.clone()
    wrong[:, 0] *= -1
    result = score(wrong, bank, bank, ids)
    assert result["identity_accuracy"] == 1
    assert result["exact_recall"] == 0
    assert not qualifies(result, CONFIG)


def test_plateau_inventory_and_parameter_match():
    history = [{"update": k, "loss": 0.2, "exact_recall": 0.5} for k in (100, 150, 200)]
    assert plateau(history, CONFIG)
    history[-1]["loss"] = 0.15
    assert not plateau(history, CONFIG)
    rows = inventory(CONFIG)
    assert len({r["id"] for r in rows}) == 57
    assert sum(r["model"] != "BANK" and r["phase"] == "screen" for r in rows) == 48
    assert CONFIG["maximum_optimizer_updates"] == 49 * 1200 + 6 * 12
    gate = Memory("GATE", 16, ROOT, CONFIG).resources()
    rnn = Memory("RNN", 16, ROOT, CONFIG).resources()
    rnn2 = Memory("RNN2", 16, ROOT, CONFIG).resources()
    assert gate["trainable_parameters"] == rnn["trainable_parameters"]
    assert gate["retained_state_scalars"] == rnn2["retained_state_scalars"]
