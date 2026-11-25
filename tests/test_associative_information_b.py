"""Explicit SOAM-124 constructed checks; no acquisition, fit or scientific data."""

import json
import os
import time
from pathlib import Path

import numpy as np
import pytest
import torch

from soam.associative_information.data import array_digest, score_payload
from soam.associative_information.neural_b import (
    call_limits,
    forward,
    intervention_route,
    method_seeds,
    offpath_mask,
    require_activity,
    route_for,
    stable_table,
)
from soam.associative_information.run_b import (
    Counter,
    create_attempt,
    same_repeat,
    verify_modules,
    verify_release,
)
from soam.capacity.models import fingerprint
from soam.sparse_modulation.common import THREAD_ENV
from soam.sparse_modulation.track_a import build_model


@pytest.fixture(scope="module", autouse=True)
def custody():
    if any(os.environ.get(k) != "1" for k in THREAD_ENV):
        raise RuntimeError("Constructed checks require registered single-thread environment")
    release = json.loads(Path(os.environ["AI1_B_CHECK_RELEASE"]).read_text())
    root = Path.cwd().resolve()
    verify_release(release, "check", root)
    torch.set_num_threads(1)
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)


def test_preassigned_routes_and_privilege():
    table = stable_table(7)
    assert torch.equal(stable_table(7), table)
    assert torch.all(table.sort(dim=1).values.diff(dim=1) > 0)
    ids = torch.tensor([0, 1, 15])
    assert torch.equal(route_for("mod_stable", table, ids), table[ids])
    assert route_for("mod_cue", table, ids) is None
    for mode, expected in (("screen", 15), ("wrong_stable", 0), ("zero", 15)):
        assert torch.equal(
            intervention_route("mod_stable", mode, 15, table, None), table[[expected]]
        )
    clean = table.roll(2, dims=0)
    assert torch.equal(intervention_route("mod_cue", "clean_latch", 15, table, clean), clean[[15]])
    assert torch.equal(intervention_route("mod_cue", "cyclic_latch", 15, table, clean), clean[[0]])
    assert intervention_route("sparse_cue", "screen", 15, table, None) is None


def test_observed_actual_forward():
    root = 7
    cfg = {"projection_seed": 11}
    model = build_model("modulated", root, 16, cfg, None)
    base = fingerprint(model)
    x = torch.tensor([[1.0, -1.0] * 8], dtype=torch.float64).repeat(32, 1)
    route = torch.arange(10).expand(32, -1)
    with torch.no_grad():
        raw, ex = model(x, diagnostics=True, route_override=route)
        tic = time.process_time()
        observed, extra, activity, gates = forward(model, x, route)
        print("constructed stable batch32 observed forward CPU", time.process_time() - tic)
        z = (x / 4) @ model.q.T
        first = torch.sigmoid(torch.tanh(z @ model.encoder.T + model.encoder_bias)).numpy()
        assert np.array_equal(gates[:, 0], first)
        assert torch.equal(raw, observed) and torch.equal(ex["routes"], extra["routes"])
        assert gates.shape == (32, 12, 10) and activity.shape == (32, 12, 4)
        draws = (
            torch.zeros(32, dtype=torch.bool),
            torch.zeros(32, dtype=torch.int64),
            torch.zeros(32, dtype=torch.float64),
        )
        tic = time.process_time()
        _, e, _, g = forward(model, x, draws=draws)
        print("constructed cue batch32 observed forward CPU", time.process_time() - tic)
        assert "policy_logp" in e and g.shape == (32, 12, 10)
        _, _, _, g = forward(model, x[:1])
        assert g.shape == (1, 12, 10)
    assert fingerprint(model) == base
    compact = build_model("RNN20", root, 16, cfg, None)
    with torch.no_grad():
        _, _, compact_activity, compact_gains = forward(compact, x[:1])
    assert np.all(compact_activity == np.array([20, 0, 20, 0])) and compact_gains is None


def test_participation_and_write_accounting():
    trace = np.tile([10, 10, 10, 10], (1, 12, 1))
    trace[0, 1, 2] = 9
    with pytest.raises(ValueError, match="Actual nonzero"):
        require_activity(trace, "modulated")
    require_activity(trace, "modulated", zero_control=True)
    active = torch.zeros(64, dtype=torch.bool)
    active[:10] = True
    assert int(offpath_mask(torch.empty(64, 64), active).sum()) == 4096 - 100
    assert int(offpath_mask(torch.empty(16, 64), active).sum()) == 16 * 54
    assert not offpath_mask(torch.empty(10), active).any()


def test_budget_custody_and_refusal(tmp_path):
    with pytest.raises(RuntimeError, match="outside"):
        verify_modules(Path.cwd(), {})
    row = {"id": "constructed-receipt", "root": 7}
    dest = create_attempt(tmp_path, row)
    with pytest.raises(FileExistsError):
        create_attempt(tmp_path, row)
    budget = Counter(dest, {"clean": 2}, lambda: None)
    budget.consume("clean", 1)
    budget.consume("clean", 1)
    with pytest.raises(RuntimeError, match="budget"):
        budget.consume("clean", 1)
    assert budget.finish() == {"clean": [2, 2]}
    limits = call_limits({"updates": 1200, "method": "mod_cue"})
    assert limits == {
        "train": 38400,
        "validation": 12800,
        "clean": 16,
        "screen": 1024,
        "clean_latch": 1024,
        "cyclic_latch": 1024,
    }
    assert call_limits({"updates": 50, "method": "mod_stable"})["validation"] == 1024


def test_payload_scores_and_repeat():
    y = torch.tensor([[1.0, -1.0] * 8, [1.0, -1.0] * 8], dtype=torch.float64)
    logits = torch.zeros_like(y)
    pred = torch.where(logits >= 0, 1.0, -1.0)
    scores = score_payload(pred, y, torch.tensor([0, 1]))
    assert scores["queries"] == 2 and scores["bit_errors"] == 16 and scores["exact_hits"] == 0
    signature = array_digest(y)
    results = {
        "data_hashes": {},
        "bank_hashes": {},
        "preassigned_hash": signature,
        "initial_hash": "x",
        "seeds": {},
        "fit": {"array_hashes": {}, "selected_hash": "s", "history": [], "selected_update": 0},
        "evaluations": {"clean": {"array_hashes": {"sign": signature}}},
    }
    assert same_repeat(results, results)
    assert not same_repeat(results, {**results, "preassigned_hash": "unexpected"})
    assert method_seeds(7, "RNN20")["historical_parameter_namespace"] == "sm-cap-v1"
