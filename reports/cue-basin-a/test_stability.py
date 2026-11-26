"""Zero-fit branch cases. The fixture bank is checked by the released probe."""
import numpy as np
from stability import step


def test_field_cases():
    cases = [
        ([2, 1, 0, 0], 0, 1), ([2, 1, 0, 0], 1, 1), ([2, 1, 0, 0], 2, 1),
        ([2, 2, 0, 0], 0, 0), ([2, 2, 0, 0], 1, 1), ([2, 2, 0, 0], 3, 3),
        ([0, -1, -2, -3], 0, 0), ([-1, -2, -3, -4], 2, 2),
    ]
    for fields, old, expected in cases:
        assert step(np.array(fields, dtype=np.float64), old) == expected
