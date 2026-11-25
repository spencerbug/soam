"""First-round independent, read-only audit of sealed output rows. No model imports."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


ROOT = Path("runs/associative-information")
DEST = Path("reports/associative-information-campaign/judge-audit-result.json")


def archive(path, *names):
    with np.load(path, allow_pickle=False) as src:
        return [src[name] for name in names]


def bits(packed):
    return np.unpackbits(packed, axis=-1, bitorder="little")


def score(predicted, truth, ids, m):
    errors = predicted != truth
    hits_by_key = np.bincount(ids[~errors.any(axis=1)], minlength=m)
    return dict(hits=int(hits_by_key.sum()), errors=int(errors.sum()),
                worst=int(hits_by_key.min()), per_key=hits_by_key.tolist())


def vote_score(path, m):
    votes, ties, truth, ids, saved = archive(
        path, "raw_votes", "tie_coins", "payload", "id", "prediction")
    pred = np.where(votes == 0, ties, np.sign(votes))
    assert np.array_equal(saved, pred)
    return score(pred, truth, ids, m)


def native():
    result = []
    for bank in (1, 2):
        exact = [vote_score(ROOT / "A" / f"AI1-A-N{bank:02}-R{r}" / "native.npz", 101)["hits"]
                 for r in (43, 49, 55)]
        result.append(dict(radii_43_49_55=exact, pass_gate=bool(
            exact[1] >= 51 and exact[1] - max(exact[0], exact[2]) >= 11)))
    return result


def sdm32(bank):
    d = ROOT / "A" / f"AI1-A-C{bank:02}-M32-SDM"
    clean = vote_score(d / "clean.npz", 32)
    screen = vote_score(d / "screen.npz", 32)
    writes, = archive(d / "state.npz", "write_selectors_packed")
    planes, raw, ids = archive(d / "screen.npz", "weight_code_planes", "raw_votes", "id")
    payloads, ordinals = archive(d / "clean.npz", "payload", "id")
    assert np.array_equal(ordinals, np.arange(32))
    decoded = bits(planes)
    code = decoded[:, 0] + 2 * decoded[:, 1] + 4 * decoded[:, 2]
    weights = np.array([0, 1, 5, 11, 15], dtype=np.float64)[code]
    coefficients = weights @ bits(writes).astype(np.float64).T
    assert np.array_equal(coefficients @ payloads.astype(np.float64), raw)
    target = coefficients[np.arange(len(ids)), ids]
    return dict(clean=clean, screen=screen, zero_target=int((target == 0).sum()),
                strict_dominance=int((2 * target > coefficients.sum(axis=1)).sum()))


def float_hash(array):
    array = np.asarray(array, dtype="<f8", order="C")
    prefix = b"soam-info-array-v1\0<f8\0"
    return sha256(prefix + ",".join(map(str, array.shape)).encode() + b"\0" + array.tobytes()).hexdigest()


def m16(bank):
    a = ROOT / "A" / f"AI1-A-C{bank:02}-M16-TABLE"
    k, y = [2 * bits(v).astype(np.int8) - 1 for v in archive(a / "state.npz", "keys", "payloads")]
    truth_sets = {}
    for part in ("clean", "screen"):
        x, ident, masks, saved = archive(a / f"{part}.npz", "x", "id", "mask_id", "prediction")
        compatible = ((x[:, None] == k) | (x[:, None] == 0)).all(axis=2)
        assert np.all(compatible.sum(axis=1) == 1)
        assert np.array_equal(compatible.argmax(axis=1), ident)
        assert np.array_equal(saved, y[ident])
        truth_sets[part] = (x, ident, masks)
    b = ROOT / "B" / f"AI1-B-C{bank:02}-M16-MOD-CUE"
    stable = b.with_name(b.name.replace("MOD-CUE", "MOD-STABLE"))
    sparse = b.with_name(b.name.replace("MOD-CUE", "SPARSE-STABLE"))
    modes = {b: ("clean", "screen", "clean_latch", "cyclic_latch"),
             stable: ("clean", "screen", "zero", "wrong_stable"), sparse: ("clean", "screen")}
    scores = {}
    donor = None
    for d, names in modes.items():
        assigned = None if d == b else np.load(d / "preassigned.npy", allow_pickle=False)
        meta = json.loads((d / "result.json").read_text())
        branch = d.name.split("M16-")[1]
        cell = {}
        for name in names:
            x, truth_ids, truth_masks = truth_sets["clean" if name in ("clean", "zero") else "screen"]
            logits, route, ids, masks = archive(d / f"{name}.npz", "logits", "routes", "identity", "mask_ids")
            assert np.array_equal(ids, truth_ids) and np.array_equal(masks, truth_masks)
            actual = np.zeros_like(x) if name == "zero" else x
            assert float_hash(actual) == meta["evaluations"][name]["actual_input_sha256"]
            if d == b and name == "clean":
                clean_route = route
            elif d == b and name in ("clean_latch", "cyclic_latch"):
                assert np.array_equal(route, clean_route[(ids + (name == "cyclic_latch")) % 16])
            if assigned is not None:
                assert np.array_equal(route, assigned[(ids + (name == "wrong_stable")) % 16])
            assert np.isfinite(logits).all()
            pred = np.where(logits >= 0, 1, -1)
            cell[name] = score(pred, y[ids], ids, 16)
            if name == "wrong_stable":
                donor = score(pred, y[(ids + 1) % 16], ids, 16)
        scores[branch] = cell
    c = scores["MOD-CUE"]
    diffs = np.array(c["clean_latch"]["per_key"]) - c["screen"]["per_key"]
    latch_pass = (c["clean"]["hits"] == 16
                  and c["clean_latch"]["hits"] - max(c["screen"]["hits"], c["cyclic_latch"]["hits"]) >= 21
                  and c["clean_latch"]["errors"] <= c["screen"]["errors"] and diffs.min() >= -2)
    return dict(scores=scores, donor=donor, worst_latch_net=int(diffs.min()), latch_pass=bool(latch_pass))


def main():
    if DEST.exists():
        raise FileExistsError(DEST)
    results = dict(native=native(), sdms_m32=[sdm32(i) for i in range(1, 5)],
                   m16=[m16(i) for i in range(1, 5)])
    with DEST.open("x") as stream:
        json.dump(results, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
