"""All four constructed weight vectors; no acquisitions, generated examples or random draws."""

import numpy as np
import pytest

from soam.associative_information.read_weight_a import decode, qualification, shell_votes
from soam.associative_information.sdm import threshold, tie_average


def test_registered_fixed_support_checks():
    c = np.array([[1, -1]] + [[-1, 1]] * 16, dtype=np.int64)
    coins = np.array([1, -1], dtype=np.int8)
    # Each code is an index into the original archive levels [0,1,5,11,15].
    cases = [
        ([4] + [1] * 16, [[-15, 15], [-1, 1], [209, -209]]),
        ([1, 1] + [0] * 15, [[0, 0]] * 3),
        ([3, 2] + [0] * 15, [[0, 0], [6, -6], [96, -96]]),
        ([0] * 17, [[0, 0]] * 3),
    ]

    def planes(codes):
        arr = np.array(codes, dtype=np.uint8)
        return np.stack([np.packbits((arr >> k) & 1, bitorder="little") for k in range(3)])

    for codes, wanted in cases:
        _, votes = shell_votes(decode(planes(codes), 17), c)
        expected = np.asarray(wanted)
        np.testing.assert_array_equal(votes, expected)
        actual = threshold(votes, coins)
        np.testing.assert_array_equal(actual, np.where(expected == 0, coins, np.sign(expected)))
    with pytest.raises(ValueError, match="Malformed"):
        decode(planes([5] + [0] * 16), 17)
    exact, wrong = tie_average(np.array([[0, 0], [-1, 0]]), np.array([[1, 1], [1, 1]]))
    np.testing.assert_array_equal(exact, [0.25, 0])
    np.testing.assert_array_equal(wrong, [1, 1.5])
    for hits, errors, worst, okay in (
        (1946, 327, 58, True),
        (1945, 327, 58, False),
        (1946, 328, 58, False),
        (1946, 327, 57, False),
    ):
        assert qualification(32, hits, errors, worst) is okay
