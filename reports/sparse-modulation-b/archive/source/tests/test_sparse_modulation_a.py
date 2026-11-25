"""Constructed and fixture-root checks, without training or creating an optimizer."""

import torch

from soam.capacity.models import fingerprint
from soam.sparse_modulation.track_a import Addressed, Compact, rank_routes


def test_rank_without_replacement_extremes_and_stable_order():
    values, cost = rank_routes(
        torch.tensor([[1000.0, 1000.0, -1000.0], [0.0, 0.0, 0.0]], dtype=torch.float64)
    )
    assert values[0].tolist() == [63, 62, 0]
    assert values[1].tolist() == [32, 31, 33]
    assert (cost >= 0).all() and len(set(values[1].tolist())) == 3


def test_inactive_parameter_gradient_and_readout_bypass_diagnostics():
    model = Addressed("modulated", 25112591, 24, {"projection_seed": 25112599})
    x = torch.tensor([[1.0, -1.0, 0.0, 1.0] * 4], dtype=torch.float64)
    start = fingerprint(model)
    y, d = model(x, diagnostics=True)
    route = d["routes"][0]
    assert d["content_active"].shape == (1, 12)
    assert (d["content_active"] + d["controller_active"] == 20).all()
    y.sum().backward()  # isolated gradient only, with no optimizer or parameter step
    active = torch.zeros(64, dtype=torch.bool)
    active[route] = True
    assert model.hh.grad[~(active[:, None] & active[None, :])].count_nonzero() == 0
    assert model.dh.grad[:, ~active].count_nonzero() == 0
    without_h, clamp = model(x, diagnostics=True, intervention="content_clamp")
    assert clamp["content_nonzero"].count_nonzero() == 0 and not torch.equal(without_h, y)
    assert torch.equal(model(x, route_override=route[None, :])[0], y)
    assert fingerprint(model) == start
    assert model.resources()["trainable_parameters"] == 6920
    assert model.resources()["persistent_bytes"] == 65600


def test_compact_control_width_and_frozen_address_parameter_copy():
    config = {"projection_seed": 25112599}
    x = torch.ones(1, 16, dtype=torch.float64)
    for name, steps in (("RNN20", 12), ("FF20", 1)):
        _, d = Compact(name, 25112591, 8, config)(x, diagnostics=True)
        assert (d["content_active"] == 20).all() and d["content_active"].shape == (1, steps)
    frozen = Addressed("frozen_address", 25112591, 8, config)
    assert (
        torch.equal(frozen.fixed_encoder, frozen.encoder)
        and frozen.encoder.data_ptr() != frozen.fixed_encoder.data_ptr()
    )
    _, receipt = Addressed("controller_only", 25112591, 8, config)(x, diagnostics=True)
    assert receipt["routes"] is None and receipt["content_active"].count_nonzero() == 0
