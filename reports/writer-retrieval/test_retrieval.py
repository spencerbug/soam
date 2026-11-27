"""Zero-fit WR2 wrapper and independent-field invariants."""

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run


def test_feature_routing_after_each_lane_nonlinearity():
    d = np.zeros((64, 32))
    d[0, 0] = 1
    r = np.zeros((2, 16, 16))
    z = np.zeros((2, 16, 4))
    z[0, 0, 0] = 1
    d.flags.writeable = r.flags.writeable = z.flags.writeable = False
    trace = run.complete_features({"terminal": z, "weights": np.array([0.5, 0.5])}, d, r)
    assert trace["mixed_features"][0, 0] == 0.5 * np.tanh(2)
    assert trace["mixed_features"][0, 0] != np.tanh(1)
    assert np.array_equal(z[0, 0], [1, 0, 0, 0])


def test_independent_categorical_replay_and_no_write():
    spec = importlib.util.spec_from_file_location("wr2_independent", HERE / "verify.py")
    independent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(independent)
    w = np.zeros((64, 64))
    w[0, 8] = w[8, 0] = 1
    w[1, 8] = w[8, 1] = 1
    obs = np.zeros((16, 4))
    obs[2:, 0] = 1
    original = obs.copy()
    w.flags.writeable = obs.flags.writeable = False
    expected = independent.lanes(w, obs)
    from soam.passive_branch_lanes import lanes

    actual = lanes(w, obs, None, None)
    assert all(np.array_equal(value, actual[key]) for key, value in expected.items())
    assert np.array_equal(obs, original)
