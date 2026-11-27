"""Independent categorical cue/feature reconstruction of eight WR2 paths."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def lanes(w, obs, late=None, prior=None):
    free = np.flatnonzero(~obs.any(1))

    def field(s, g):
        value = np.zeros(4)
        for j in range(16):
            if s[j].any():
                value += w[4 * g : 4 * g + 4, 4 * j + int(s[j].argmax())]
        return value

    f = np.stack([field(obs, g) for g in free])
    ranks = np.argsort(-f, axis=1, kind="stable")
    gaps = [f[i, order[0]] - f[i, order[1]] for i, order in enumerate(ranks)]
    pos = int(np.argmin(gaps))
    pivot = int(free[pos])
    terminals, histories, visits = [], [], []
    for lane in range(2):
        state = obs.copy() if prior is None else prior[lane].copy()
        state[obs.any(1)] = obs[obs.any(1)]
        state[pivot] = 0
        state[pivot, ranks[pos, lane]] = 1
        history = [((state.argmax(1) + 1) * state.any(1)).tolist()]
        fields = np.zeros((2, 16, 4))
        for sweep in range(2):
            for g in free if lane == 0 else free[::-1]:
                value = field(state, g)
                fields[sweep, g] = value
                maximum = max(value)
                choices = [c for c in range(4) if value[c] == maximum]
                old = value[state[g].argmax()] if state[g].any() else 0
                if len(choices) == 1 and maximum > 0 and maximum > old:
                    state[g] = 0
                    state[g, choices[0]] = 1
            history.append(((state.argmax(1) + 1) * state.any(1)).tolist())
        terminals.append(state)
        histories.append(history)
        visits.append(fields)
    scores = np.zeros(2)
    if late is not None:
        for lane, state in enumerate(terminals):
            held = state.copy()
            held[late.any(1)] = 0
            for g in np.flatnonzero(late.any(1)):
                value = field(held, g)
                true = int(late[g].argmax())
                scores[lane] += value[true] - max(v for c, v in enumerate(value) if c != true)
    weights = np.full(2, 0.5)
    if scores[0] != scores[1]:
        weights[:] = 0
        weights[int(scores.argmax())] = 1
    return {
        "terminal": np.stack(terminals),
        "states": np.array(histories),
        "visit_fields": np.array(visits),
        "scores": scores,
        "weights": weights,
    }


def features(trace, d, r):
    states = np.zeros((2, 2, 5, 16))
    for lane, z in enumerate(trace["terminal"]):
        drive = (z.ravel() @ d).reshape(2, 16)
        for context in range(2):
            for t in range(4):
                states[lane, context, t + 1] = np.tanh(
                    2 * (drive[context] + 0.5 * (r[context] @ states[lane, context, t]))
                )
    return states, np.einsum("l,lcb->cb", trace["weights"], states[:, :, -1])


def main():
    for filename in ("result.json", "errors.json", "dag.json"):
        assert (HERE / "raw/WR2-D1" / filename).read_bytes() == (
            HERE / "raw/WR2-V" / filename
        ).read_bytes()
    for path in (HERE / "raw/WR2-D1").glob("*.npz"):
        with np.load(path) as a, np.load(HERE / "raw/WR2-V" / path.name) as b:
            assert set(a.files) == set(b.files)
            assert all(np.array_equal(a[k], b[k]) for k in a.files)
    checked = []
    for bank in range(1, 5):
        parent = REPO / f"reports/passive-branch-campaign/shared/PB1-bank{bank:02}"
        with np.load(parent / "parameters.npz") as p:
            d, r = p["D"], p["R"]
        with np.load(parent / "observations.npz") as p:
            x, h, idx = p["x"], p["h"], p["prefix_idx"]
        with np.load(REPO / f"reports/writer-repair/raw/WR1-D{bank}/weights.npz") as p:
            w = p["W"]
        job = HERE / f"raw/WR2-D{bank}"
        errors = json.loads((job / "errors.json").read_text())
        for policy in ("retain", "restart"):
            candidates = [e for e in errors["corrective-" + policy] if e["stratum"] == 0]
            q = candidates[0]["q"] if candidates else 0
            prefix = lanes(w, x[idx[q]])
            final = lanes(
                w, x[idx[q]] + h[q], h[q], prefix["terminal"] if policy == "retain" else None
            )
            for phase, trace, index in (("prefix", prefix, int(idx[q])), (policy, final, q)):
                states, mixed = features(trace, d, r)
                with np.load(job / f"corrective-{phase}.npz") as archived:
                    assert all(
                        np.array_equal(value, archived[key][index]) for key, value in trace.items()
                    )
                    assert np.allclose(
                        states, archived["feature_states"][index], atol=1e-12, rtol=0
                    )
                    assert np.allclose(mixed, archived["mixed_features"][index], atol=1e-12, rtol=0)
            checked.append({"bank": bank, "policy": policy, "q": q, "prefix": int(idx[q])})
    with (HERE / "verification.json").open("x") as handle:
        json.dump(
            {
                "exact_repeat": True,
                "cases": checked,
                "cue_fields": 432,
                "feature_updates": 256,
                "feature_tolerance": 1e-12,
                "cue_comparison": "exact",
            },
            handle,
            indent=2,
        )
        handle.write("\n")
    print("Exact repeat and eight independently reconstructed paths passed")


if __name__ == "__main__":
    main()
