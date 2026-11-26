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


def test_transition_matches_pb1_visits_from_identical_seeded_states():
    from soam.passive_branch_lanes import lanes
    from stability import trajectory

    w = np.zeros((64, 64), dtype=np.float64)
    for i, j, value in [(0, 8, 1), (1, 8, 1), (4, 8, 2), (0, 5, 3), (1, 4, 4)]:
        w[i, j] = w[j, i] = value
    obs = np.zeros((16, 4), dtype=np.float64)
    obs[2:, 0] = 1
    obs.flags.writeable = w.flags.writeable = False
    archived_rule = lanes(w, obs, None, None)
    for lane, order in enumerate(([0, 1], [1, 0])):
        codes = archived_rule["states"][lane, 0]
        initial = (codes[:, None] == np.arange(1, 5)).astype(np.float64)
        actual = trajectory(w, initial, order)
        for sweep, group, old, new, fields in actual["visits"]:
            np.testing.assert_array_equal(fields, archived_rule["visit_fields"][lane, sweep, group])
            assert archived_rule["visit"][lane, sweep, group] == (new if old != new else 0)
        assert actual["last_sweep_unchanged"] == (archived_rule["visit"][lane, 1, order] == 0).all()
        assert actual["energy_change_from_field_gains"] == archived_rule["energy"][lane, -1] - archived_rule["energy"][lane, 0]
        assert actual["terminal"] == archived_rule["states"][lane, -1].tolist()
