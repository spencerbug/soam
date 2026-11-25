"""Count opportunities under the independent B matcher using sealed initial arrays only."""
from pathlib import Path
import hashlib
import json

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def match(target, code, table, n, g):
    pairs = []
    for bit_h in range(4):
        h = code ^ (1 << bit_h)
        for bit_l in range(4):
            l = code ^ (1 << bit_l)
            if h == l or min(g[h], g[l]) == 0 or 4 * max(g[h], g[l]) > 5 * min(g[h], g[l]):
                continue
            if n[target, h] < n[target, code] + 2 or n[target, h] < n[target, l] + 2:
                continue
            ri, rh, rl = (set(table[i]) for i in (code, h, l))
            if rh == rl or rh == ri or rl == ri or len(ri & rh) != len(ri & rl):
                continue
            pairs.append((int(n[target, l] - n[target, h]), int(abs(g[h] - g[l])), h, l))
    return None if not pairs else min(pairs)[2:]


def count(root, archive):
    trial = archive / f"SM1-B-B-competitive-{root}-M24"
    compiler = archive / f"SM1-B-compile-competitive-{root}-M24"
    table = np.load(compiler / "table.npy")
    lookup = {row.tobytes(): i for i, row in enumerate(table.astype(np.uint8))}
    assert len(lookup) == 16
    with np.load(trial / "training.npz") as train:
        rows = train["rows"].ravel()
        routes = train["logical_routes"].reshape(-1, 16)
    keys, first = np.unique(rows, return_index=True)
    assert np.array_equal(keys, np.arange(24 * 33))
    rowroutes = routes[first]
    assert np.array_equal(routes, rowroutes[rows])
    train_codes = np.array([lookup[route.tobytes()] for route in rowroutes])
    n = np.zeros((24, 16), dtype=np.int64)
    corrupted = keys % 33 != 32
    np.add.at(n, (keys[corrupted] // 33, train_codes[corrupted]), 1)
    assert (n.sum(axis=1) == 32).all()
    g = n.sum(axis=0)
    with np.load(trial / "ordinary.npz") as old:
        codes, ids = old["codes"], old["target_id"]
        exact = (old["erased_wrong"] + old["visible_wrong"]) == 0
        assert np.array_equal(table[codes], old["routes"])
    assert np.array_equal(ids, np.repeat(np.arange(24), 64))
    eligible_pairs = {(t,c) for t in range(24) for c in range(16)
                      if match(t, c, table, n, g) is not None}
    eligible = np.array([(t,c) in eligible_pairs for t,c in zip(ids, codes)])
    hard = np.argsort(exact.reshape(24, 64).sum(axis=1), kind="stable")[:8]
    hard_flag = np.isin(ids, hard)
    ecount, etargets = int(eligible.sum()), int(len(np.unique(ids[eligible])))
    ewrong = int((eligible & ~exact).sum())
    ehardwrong = int((eligible & hard_flag & ~exact).sum())
    return {
        "root": root, "matched_target_code_pairs_across_all_codes": len(eligible_pairs),
        "potentially_eligible_targets": sorted({t for t,c in eligible_pairs}),
        "observed_matched_pairs": len(set(zip(ids[eligible].tolist(), codes[eligible].tolist()))),
        "old_eligible_cues": ecount, "old_eligible_targets": etargets,
        "old_eligible_hard_cues": int((eligible & hard_flag).sum()),
        "old_eligible_ordinary_wrong": ewrong, "old_eligible_hard_ordinary_wrong": ehardwrong,
        "hard_target_ids": hard.tolist(),
        "counts_by_target": [{"target": t, "eligible": int((eligible & (ids == t)).sum()),
                              "eligible_wrong": int((eligible & ~exact & (ids == t)).sum())}
                             for t in range(24)],
        "old_primary_feasibility": ecount >= 64 and etargets >= 8 and ewrong >= 31 and ehardwrong >= 11,
    }


def main():
    directory = Path(__file__).resolve().parent
    expected = json.loads((directory / "feasibility-inputs.json").read_text())
    for path, sha in expected.items():
        assert digest(Path(path)) == sha
    archive = Path("reports/sparse-modulation-b/archive")
    results = [count(r, archive) for r in (25112501, 25112502)]
    (directory / "feasibility-results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
