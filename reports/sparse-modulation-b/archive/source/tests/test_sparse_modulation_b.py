"""No-fit algebra/accounting tests on fixed numerical inputs. No training data compiler is called."""

import hashlib
import itertools
import json

import numpy as np
import pytest
import torch

from soam.sparse_modulation.compiler_b import (
    b_maps,
    code_ids,
    compiler_source_digest,
    load_table,
    local_table,
    quota_table,
    tensor_digest,
    verify_allocation_scope,
)
from soam.sparse_modulation.track_b import SparseB

CONFIG = {"projection_seed": 25112599}


def constructed_table():
    return torch.arange(256, dtype=torch.int64).reshape(16, 16) % 64


@pytest.mark.parametrize(
    "scores",
    [
        [[9, 8, 0, 0], [10, 1, 1, 0], [10, 0, 0, 0], [9, 0, 1, 8]],
        [[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]],
        [[5, 4, 3, 2], [2, 3, 4, 5], [1, 3, 2, 3], [5, 5, 0, 1]],
    ],
)
def test_integer_allocation_is_an_exact_deterministic_optimum(scores):
    scores = np.array(scores, dtype=np.int64)
    table, certificate = quota_table(scores, 2, 2, lambda: None)
    total = scores[np.arange(4)[:, None], table].sum()
    maximum = max(
        sum(scores[c, list(ns)].sum() for c, ns in enumerate(rows))
        for rows in itertools.product(itertools.combinations(range(4), 2), repeat=4)
        if np.array_equal(np.bincount(np.asarray(rows).ravel(), minlength=4), [2, 2, 2, 2])
    )
    assert total == maximum
    assert certificate["minimum_residual_reduced_cost"] >= 0
    assert certificate["augmentations"] == 8
    assert np.array_equal(table, quota_table(scores, 2, 2, lambda: None)[0])
    with pytest.raises(ValueError, match="Incompatible"):
        quota_table(scores, 2, 1, lambda: None)


def test_local_tie_break_does_not_impose_competitive_degree():
    scores = np.array([[3, 3, 3, 1], [3, 3, 3, 1], [3, 3, 3, 1], [3, 3, 3, 1]], dtype=np.int64)
    assert np.array_equal(local_table(scores, 2), np.tile([0, 1], (4, 1)))
    selected, _ = quota_table(scores, 2, 2, lambda: None)
    assert np.array_equal(np.bincount(selected.ravel(), minlength=4), np.full(4, 2))


def test_missing_corrupt_and_mismatched_cache_rejected_without_rebuild(tmp_path):
    p, f, _ = b_maps(CONFIG)
    with pytest.raises(FileNotFoundError):
        load_table(tmp_path, 1, 8, "competitive", CONFIG, p, f)
    t = constructed_table().numpy()
    np.save(tmp_path / "table.npy", t, allow_pickle=False)
    certificate = {
        "version": "sparse-b-compiler-v1",
        "root": 1,
        "load": 8,
        "method": "competitive",
        "projection_seed": CONFIG["projection_seed"],
        "compiler_source_sha256": compiler_source_digest(),
        "content_projection_sha256": tensor_digest(p),
        "selector_projection_sha256": tensor_digest(f),
        "table_sha256": hashlib.sha256(t.tobytes()).hexdigest(),
        "table_npy_sha256": hashlib.sha256((tmp_path / "table.npy").read_bytes()).hexdigest(),
    }
    (tmp_path / "certificate.json").write_text(json.dumps(certificate))
    assert torch.equal(load_table(tmp_path, 1, 8, "competitive", CONFIG, p, f), torch.from_numpy(t))
    with pytest.raises(ValueError, match="identity"):
        load_table(tmp_path, 2, 8, "competitive", CONFIG, p, f)
    (tmp_path / "table.npy").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="digest"):
        load_table(tmp_path, 1, 8, "competitive", CONFIG, p, f)


def test_sparse_forward_and_readout_agree_with_exact_zero_dense_reference():
    m = SparseB("B-competitive", 17, 8, CONFIG, constructed_table())
    x = torch.linspace(-0.93, 1.13, 16, dtype=torch.float64).reshape(1, 16)
    before = {k: t.clone() for k, t in m.state_dict().items()}
    actual, extra = m(x, diagnostics=True)
    z = x @ m.f.T
    assert torch.equal(code_ids(torch.tensor([[-1.0, 0.0, -1.0, 0.0]])), torch.tensor([10]))
    mask = torch.zeros((1, 64), dtype=torch.float64)
    mask.scatter_(1, m.table[code_ids(z)], 1)
    h = torch.zeros_like(mask)
    u = torch.tanh(z)
    for _ in range(12):
        new_h = mask * (0.5 * h + 0.5 * torch.tanh(x @ m.p.T + h @ m.w.T + u @ m.v.T + m.bh))
        new_u = 0.5 * u + 0.5 * torch.tanh(z + h @ m.u.T + m.bu)
        h, u = new_h, new_u
    assert torch.allclose(actual, h @ m.o.T + m.by, atol=1e-12, rtol=1e-12)
    assert (h[mask == 0] == 0).all()
    assert torch.all(extra["content_active"] == 16) and torch.all(extra["controller_active"] == 4)
    assert extra["controller_active"].shape == (1, 12)
    assert torch.all(extra["content_nonzero"] == 16) and torch.all(extra["controller_nonzero"] == 4)
    actual.sum().backward()
    inactive = mask[0] == 0
    assert (m.w.grad[inactive, :] == 0).all() and (m.w.grad[:, inactive] == 0).all()
    assert (m.o.grad[:, inactive] == 0).all()
    assert all(torch.equal(m.state_dict()[k], v) for k, v in before.items())


def test_interventions_remove_only_the_frozen_information_and_inference_is_read_only():
    m = SparseB("B-competitive", 17, 8, CONFIG, constructed_table())
    x = torch.linspace(-0.93, 1.13, 16, dtype=torch.float64).reshape(1, 16)
    before = {k: v.clone() for k, v in m.state_dict().items()}
    y, data = m(x)
    second = torch.cat((x, 0.25 * x))
    code, record = m(second, intervention="code_only")
    assert torch.equal(record["codes"][:1], record["codes"][1:])
    assert torch.equal(code[0], code[1])
    continuous, _ = m(second, intervention="controller_input_only")
    assert not torch.equal(continuous[0], continuous[1])
    rerouted, r = m(x, intervention="code_shift")
    direct, _ = m(x, route_override=m.table[(data["codes"] + 1) % 16])
    assert torch.equal(rerouted, direct) and torch.equal(r["codes"], data["codes"])
    assert torch.equal(y, m(x)[0])
    assert all(torch.equal(m.state_dict()[k], v) for k, v in before.items())


@pytest.mark.parametrize("name", ["B-competitive", "B-local", "B-permuted", "B-route-ff"])
def test_accounting_and_full_bank_data_exclusion(name):
    m = SparseB(name, 17, 8, CONFIG, constructed_table())
    r = m.resources()
    assert r["persistent_bytes"] == sum(
        v.numel() * v.element_size() for v in m.state_dict().values()
    )
    assert r["trainable_parameters"] == sum(v.numel() for v in m.parameters())
    assert (
        r["deployment_bytes"]
        == r["persistent_bytes"] + r["state_bytes"] + r["single_query_workspace_upper_bytes"]
    )
    assert (
        r["routing_table_bytes"] == 16 * 16 * 8
        and r["physical_content_plus_controller_neurons"] == 68
    )
    if name != "B-route-ff":
        assert r["trainable_parameters"] == 5716 and r["persistent_bytes"] == 56480
        assert r["base_forward_macs_per_query"] == 5184
    x = torch.linspace(-0.93, 1.13, 16, dtype=torch.float64).reshape(1, 16)
    _, extra = m(x, diagnostics=True)
    assert extra["content_active"].shape == (1, 1 if name == "B-route-ff" else 12)
    assert len(set(extra["routes"][0].tolist())) == 16
    with pytest.raises(TypeError):
        m(x, bank=x)


def test_paired_initialization_and_distinct_frozen_permutation():
    t = constructed_table()
    ms = [SparseB(name, 17, 8, CONFIG, t) for name in ("B-competitive", "B-local", "B-permuted")]
    weights = [dict(m.named_parameters()) for m in ms]
    for key in weights[0]:
        assert torch.equal(weights[0][key], weights[1][key]) and torch.equal(
            weights[0][key], weights[2][key]
        )
    assert not torch.equal(ms[0].table, ms[2].table)
    overlaps = lambda a: [[len(set(i) & set(j)) for j in a.tolist()] for i in a.tolist()]
    assert overlaps(ms[0].table) == overlaps(ms[2].table)


def test_cache_scope_binds_every_intended_input_and_compiler(tmp_path):
    x = torch.tensor([[1.0, 0.0]], dtype=torch.float64)
    target = torch.tensor([[1.0, -1.0]], dtype=torch.float64)
    train = {"x": x, "y": target, "identity": torch.tensor([0]), "mask_ids": torch.tensor([1])}
    cert = {
        "bank_sha256": tensor_digest(target),
        "training_cues_sha256": tensor_digest(x),
        "training_targets_sha256": tensor_digest(target),
        "training_mask_ids_sha256": tensor_digest(train["mask_ids"]),
        "training_identities_sha256": tensor_digest(train["identity"]),
        "compiler_source_sha256": compiler_source_digest(),
    }
    (tmp_path / "certificate.json").write_text(json.dumps(cert))
    assert verify_allocation_scope(tmp_path, target, train) == cert
    for key, value in train.items():
        mismatched = {**train, key: value + 1}
        with pytest.raises(ValueError, match="corpus/source"):
            verify_allocation_scope(tmp_path, target, mismatched)
    with pytest.raises(ValueError, match="corpus/source"):
        verify_allocation_scope(tmp_path, -target, train)
