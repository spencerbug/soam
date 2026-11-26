"""WR1 algebra and scientific invariants, without fitting an acquired store."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from writer import GRID, constraints, finalize, project, unpack


def frozen_module():
    spec = importlib.util.spec_from_file_location(
        "wr1_test_stability", HERE.parent / "cue-basin-a/stability.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_symmetric_constraint_equals_independent_local_field():
    # Deterministic arithmetic fixture, not a generated acquisition bank or fit.
    codes = (np.arange(16)[:, None] + np.arange(16)[None, :]) % 4
    clean = np.eye(4)[codes]
    matrix, norms, row, col, labels = constraints(clean)
    weight = (torch.arange(1920, dtype=torch.float64) % 11 - 5) / 32
    full = unpack(weight, row, col)
    assert np.array_equal(full, full.T)
    for index in (0, 1, 7, 63, 255, 511, 777, 1023):
        member, group, target, competitor = labels[index]
        outside = clean[member].copy()
        outside[group] = 0
        field = full[4 * group : 4 * group + 4] @ outside.ravel()
        direct = field[target - 1] - (field[competitor - 1] if competitor else 0)
        assert float(matrix[index] @ weight) == direct
        assert float(norms[index]) == (30 if competitor else 15)
    weight = torch.zeros(1920, dtype=torch.float64)
    original = weight.clone()
    assert project(weight, matrix[0], norms[0])
    assert torch.isclose(
        matrix[0] @ weight, torch.tensor(1.0, dtype=torch.float64), atol=1e-12, rtol=0
    )
    assert not torch.equal(original, weight)


def test_quantization_preserves_structure_and_bounded_margin_error():
    codes = (np.arange(16)[:, None] + np.arange(16)[None, :]) % 4
    clean = np.eye(4)[codes]
    matrix, _, row, col, _ = constraints(clean)
    raw = unpack((torch.arange(1920, dtype=torch.float64) % 13 - 6) / 19, row, col)
    baseline = raw * 0.7
    result, metadata = finalize(raw, baseline)
    assert not result.flags.writeable
    assert np.max(abs(result / GRID - np.rint(result / GRID))) == 0
    difference = (
        result[row.numpy(), col.numpy()] - raw[row.numpy(), col.numpy()] * metadata["scale"]
    )
    assert float(abs(matrix @ torch.from_numpy(difference)).max()) <= 15 * GRID
    assert abs(np.linalg.norm(result) - np.linalg.norm(baseline)) <= np.sqrt(3840) * GRID / 2


def test_frozen_update_matches_categorical_reference_and_ties():
    frozen = frozen_module()

    def reference(fields, old):
        choices = [i + 1 for i, value in enumerate(fields) if value == max(fields)]
        current = fields[old - 1] if old else 0
        return choices[0] if len(choices) == 1 and max(fields) > max(0, current) else old

    for fields in ([1, 1, -1, -2], [-1, -2, -3, -4], [1, 2, 3, 4], [0, 0, 0, 0]):
        for old in range(5):
            assert frozen.step(np.array(fields, dtype=float), old) == reference(fields, old)
    assert frozen.step(np.array([1.0, 1.0, -1.0, -2.0]), 1) == 1
    assert frozen.step(np.array([1.0, 1.0, -1.0, -2.0]), 0) == 0


def test_clamp_free_state_and_no_write_boundaries():
    frozen = frozen_module()
    weight = np.zeros((64, 64))
    weight[0, 4] = weight[4, 0] = 1
    state = np.zeros((16, 4))
    state[1, 0] = 1
    original = state.copy()
    weight.flags.writeable = False
    state.flags.writeable = False
    trace = frozen.trajectory(weight, state, [0])
    assert trace["terminal"][:2] == [1, 1]
    assert np.array_equal(state, original)
    assert weight[0, 4] == weight[4, 0] == 1
