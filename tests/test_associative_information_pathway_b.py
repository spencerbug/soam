"""Exactly four registered constructed checks; two literal models and eight one-query calls."""

import os
from pathlib import Path

import numpy as np
import pytest
import torch

from soam.associative_information import pathway_b as pb
from soam.associative_information.neural_b import ACTIVITY, CONFIG


@pytest.fixture(scope="module")
def job(request):
    runfile = Path(os.environ["SOAM_AI2_B_RELEASE"])
    r, dest = pb.gate(Path.cwd().resolve(), runfile, "AI2-B-CHECK")
    counter = pb.Counter({"diagonal": 4, "branch": 4}, 2, dest, r["caps"])
    names = [
        "test_diagonals",
        "test_branch_identity",
        "test_privilege_arithmetic",
        "test_guard_and_custody",
    ]
    try:
        pb.require([i.name for i in request.session.items] == names, "test inventory")
        pb.write(dest / "job.json", pb.metadata(r, runfile))
        yield counter
        pb.require(request.session.testsfailed == 0, "registered test failed")
        pb.check_artifacts(dest, r["caps"]["artifact_bytes"], reserve=4096)
        counter.finish()
    except BaseException as exc:
        counter.status = "stopped"
        counter.persist(repr(exc))
        raise


@torch.no_grad()
def literal(counter):
    counter.construct()
    model = pb.build_model("modulated", 7, 16, CONFIG, None)
    for value in model.state_dict().values():
        value.zero_()
    model.q.copy_(torch.eye(16, dtype=torch.float64))
    model.encoder_bias.fill_(0.125)
    model.encoder[1, 0] = 2
    model.p[0, 0] = 1
    model.hb.fill_(0.25)
    model.dc[0, 1] = 1
    model.dh[1, 0] = 1
    route = torch.arange(10).reshape(1, 10)
    k = torch.ones((1, 16), dtype=torch.float64)
    x = k.clone()
    x[:, :4] = 0
    return model.eval(), k, x, route


@torch.no_grad()
def test_diagonals(job):
    model, k, x, route = literal(job)
    job.begin("diagonal")
    before = pb.fingerprint(model)
    for i, key in enumerate((x, k)):
        job.take("diagonal", 2 * i)
        val, extra = model(key, diagnostics=True, route_override=route)
        job.take("diagonal", 2 * i + 1)
        replay, act, _, _, _ = pb.split_forward(model, key, key, route)
        pb.identical(replay, val.numpy()[0], "constructed diagonal")
        pb.identical(
            act,
            torch.stack([extra[s] for s in ACTIVITY], -1).numpy()[0].astype(np.uint8),
            "activity",
        )
        assert torch.equal(extra["routes"], route)
    assert pb.fingerprint(model) == before


def test_branch_identity(job):
    model, k, x, route = literal(job)
    job.begin("branch")
    before = pb.fingerprint(model)
    a = torch.from_numpy(pb.antithetic(x.numpy(), k.numpy()))
    values = []
    for i, (c, h) in enumerate(((k, x), (x, k), (a, x), (x, a))):
        job.take("branch", i)
        values.append(pb.split_forward(model, c, h, route)[0])
    cp, hp, cm, hm = values
    assert cp[0] > hp[0] == hm[0] > cm[0]
    assert hp[1] > cp[1] == cm[1] > hm[1]
    assert pb.fingerprint(model) == before


def test_privilege_arithmetic(job):
    k = np.ones((1, 16))
    x = k.copy()
    x[:, :4] = 0
    a = pb.antithetic(x, k)
    np.testing.assert_array_equal(k - x, x - a)
    broken = x.copy()
    broken[0, 4] = -1
    with pytest.raises(ValueError, match="mask"):
        pb.antithetic(broken, k)
    z = np.zeros((1, 10))
    assert pb.projection_stats(z, z, z)["exact_zero_either"] == 1
    assert pb.projection_stats(z, np.ones_like(z), -np.ones_like(z))["cosine_min_mean_max"][
        0
    ] == pytest.approx(-1)
    with pytest.raises(ValueError, match="arithmetic"):
        pb.projection_stats(z, np.ones_like(z), np.ones_like(z))
    with pytest.raises(ValueError):
        pb.require_activity(np.zeros((1, 12, 4), np.uint8), "modulated")
    assert pb.score(np.zeros((1, 16)), k, np.array([0]))[1].tolist() == [True]


def test_guard_and_custody(job):
    tmp_path = job.dest / "constructed-custody"
    tmp_path.mkdir()
    e = {"exact": 900, "errors": 124, "worst": 56, "per_key": [56] * 16}
    c = {"exact": 941, "errors": 91, "worst": 56, "per_key": [56] * 16}
    h = {"exact": 920, "errors": 91, "worst": 56, "per_key": [56] * 16}
    o = dict(e, per_key=[58] + [56] * 15)
    m = {"C+": c, "E": e, "H+": h, "C-": h, "O": o}
    assert all(pb.pass_guards(m, 41).values())
    assert not pb.pass_guards(m, 42)["residual_half"]
    m["O"] = dict(o, per_key=[59] + [56] * 15)
    flags = [True] * 3 + [all(pb.pass_guards(m, 41).values())]
    assert not all(flags) and not pb.pass_guards(m, 41)["key_ordinary"]
    y = np.ones((2, 16))
    ids = np.array([0, 1])
    t = pb.score(y, y, ids)
    old = pb.score(-y, y, ids)
    p = pb.paired(t, old, ids, ids == 1)
    assert p["opportunities"] == p["repaired"] == 1 and p["lost"] == 0
    proxy = pb.Counter({"x": 1}, 0, tmp_path)
    proxy.begin("x")
    proxy.take("x", 0)
    for ordinal in (0, 1):
        with pytest.raises(ValueError, match="exhausted"):
            proxy.take("x", ordinal)
    with pytest.raises(ValueError, match="changed"):
        pb.identical(np.array([-0.0]), np.array([0.0]), "changed signed zero")
    (tmp_path / "bytes").write_bytes(b"123")
    with pytest.raises(ValueError, match="artifact"):
        pb.check_artifacts(tmp_path, 2)
