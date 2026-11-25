"""Auditor's independent geometry, scoring and fixed-checkpoint replay. No fits."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import torch


ROOT = Path("runs/associative-information")
REPORTS = Path("reports")
HERE = REPORTS / "associative-information-campaign"
FILES = {}
MANIFESTS = {
    "A": "associative-information-a/archive-manifest.json",
    "B": "associative-information-b/analysis/raw-manifest.json",
    "R2-A": "associative-information-r2-a/raw-manifest.json",
    "R2-B": "associative-information-r2-b/raw-manifest.json",
}


def checked(track, path, manifests):
    p = ROOT / track / path
    key = str(p)
    if key not in FILES:
        FILES[key] = sha256(p.read_bytes()).hexdigest()
        assert FILES[key] == manifests[track][path]["sha256"], key
    return p


def read(track, path, fields, manifests):
    with np.load(checked(track, path, manifests), allow_pickle=False) as z:
        return [z[name] for name in fields.split()]


def stats(pred, truth, ids, nkeys):
    wrong = pred != truth
    exact = ~wrong.any(axis=1)
    bykey = np.bincount(ids, weights=exact, minlength=nkeys).astype(int)
    return dict(exact=int(exact.sum()), errors=int(wrong.sum()), worst=int(bykey.min()),
                bykey=bykey.tolist())


def ordinary(i, manifests):
    orig = f"AI1-A-C{i:02}-M32-SDM/"
    addrs, counters = read("A", orig + "state.npz", "addresses counters", manifests)
    x, ties, truth, ids, old = read("A", orig + "screen.npz", "x tie_coins payload id raw_votes", manifests)
    new, hard = read("R2-A", f"AI2-A-WEIGHT/{251125100+i}.npz", "votes signs", manifests)
    signs = []
    ev = []
    for start in range(0, 2048, 64):
        sl = slice(start, start + 64)
        visible = np.packbits(x[sl] != 0, axis=1, bitorder="little")
        pos = np.packbits(x[sl] > 0, axis=1, bitorder="little")
        differing = (pos[:, None, :] ^ addrs) & visible[:, None, :]
        distance = np.bitwise_count(differing).sum(axis=-1)
        w = np.array([15, 11, 5, 1, 0], np.float64)[np.minimum(distance, 4)]
        votes = np.stack([v @ counters.astype(np.float64) for v in ((w > 0).astype(np.float64), w, w*w)])
        assert np.array_equal(votes[1], old[sl])
        assert np.array_equal(votes[[0, 2]], new[:, sl])
        pred = np.where(votes == 0, ties[sl], np.sign(votes))
        assert np.array_equal(pred[[0, 2]], hard[:, sl])
        signs.append(pred)
        ev.append(np.where(((votes != 0) & (pred != truth[sl])).any(-1), 0.,
                           np.exp2(-(votes == 0).sum(-1).astype(np.float64))))
    scores = dict(zip(("flat", "linear", "square"),
                      (stats(p, truth, ids, 32) for p in np.concatenate(signs, axis=1)), strict=True))
    expectation = np.concatenate(ev, axis=1).mean(axis=1)
    flat, linear, square = scores.values()
    key_net = np.subtract(square["bykey"], linear["bykey"])
    return dict(scores=scores, tie_averaged_exact=expectation.tolist(), worst_key_change=int(key_net.min()),
                dual_margin=bool(square["exact"]-max(flat["exact"],linear["exact"]) >= 41),
                nonmargin_guards=bool(square["exact"] > linear["exact"] and expectation[2] > expectation[1]
                                      and square["errors"] <= linear["errors"] and key_net.min() >= -2))


def mixed_logits(w, support, controller_key, content_key):
    mu = w["encoder"] @ (w["q"] @ (controller_key / 4)) + w["encoder_bias"]
    stimulus = w["p"][support] @ content_key + w["hb"][support]
    c, h = np.tanh(mu), np.zeros(10)
    for _ in range(12):
        hc = w["hh"][np.ix_(support,support)] @ h + w["hc"][support] @ c + stimulus
        cc = w["cc"] @ c + w["ch"][:,support] @ h + 4 * mu + w["cb"]
        h, c = (h + np.tanh(hc / (1 + np.exp(-c)))) / 2, (c + np.tanh(cc)) / 2
    return w["dc"] @ c + w["dh"][:, support] @ h + w["output_bias"]


def neural(i, manifests):
    prefix = f"AI1-A-C{i:02}-M16-TABLE/"
    x, truth, ids, masks = read("A", prefix+"screen.npz", "x payload id mask_id", manifests)
    olddir = f"AI1-B-C{i:02}-M16-MOD-CUE/"
    ordinary_logits, oldids, oldmasks = read("B", olddir+"screen.npz", "logits identity mask_ids", manifests)
    path = f"AI2-B-CROSSOVER/{251125100+i}.npz"
    rid, rm, e, cp, hp, cm, hm, g = read("R2-B", path, "identity mask_ids E C+ H+ C- H- G", manifests)
    assert np.array_equal(ids, rid) and np.array_equal(ids, oldids)
    assert np.array_equal(masks, rm) and np.array_equal(masks, oldmasks)
    scores = {}
    for name, value in zip(("O","E","C+","H+","C-","H-","G"),
                           (ordinary_logits,e,cp,hp,cm,hm,g[ids]), strict=True):
        assert np.isfinite(value).all()
        scores[name] = stats(np.where(value >= 0, 1, -1), truth, ids, 16)
    o, erased, controller, content, opposite, _, clean = scores.values()
    key_change = min(min(np.subtract(controller["bykey"], base["bykey"])) for base in (o, erased))
    mechanism = (controller["exact"] - erased["exact"] >= (41,37,51,28)[i-1]
                 and controller["errors"] <= min(erased["errors"], content["errors"])
                 and controller["exact"] - max(content["exact"], opposite["exact"]) >= 21
                 and controller["worst"] >= erased["worst"] and key_change >= -2)
    result = dict(scores=scores, mechanism=bool(mechanism), most_adverse_per_key_net=int(key_change),
                  privileged_usable=bool(clean["exact"] == 1024 and controller["exact"] >= 973
                                         and controller["errors"] <= 163 and controller["worst"] >= 58))
    if i == 3:
        key, = read("A", prefix+"clean.npz", "x", manifests)
        routes, = read("B", olddir+"clean.npz", "routes", manifests)
        state = torch.load(checked("B", olddir+"selected.pt", manifests), map_location="cpu", weights_only=True)
        w = {k:t.numpy() for k,t in state.items()}
        ordinals = np.flatnonzero(ids == 10)
        assert len(ordinals) == 64
        eps = 0.0
        for n in ordinals:
            k = key[10].astype(np.float64)
            obs = x[n].astype(np.float64)
            opposite_key = np.where(obs == 0, -k, obs)
            for xc, xh, archived in ((k,obs,cp),(obs,k,hp),(opposite_key,obs,cm),(obs,opposite_key,hm)):
                actual = mixed_logits(w, routes[10].astype(int), xc, xh)
                error = float(np.abs(actual - archived[n]).max())
                assert error <= 1e-10 and np.array_equal(actual >= 0, archived[n] >= 0)
                eps = max(eps, error)
        result["independent_replay"] = dict(root=251125103, key=10, physical_calls=256, max_abs_logit_error=eps)
    return result


def main():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    result_path = HERE / "judge-final-audit-result.json"
    if result_path.exists():
        raise FileExistsError(result_path)
    manifests = {k:json.loads((REPORTS / p).read_text())["files"] for k,p in MANIFESTS.items()}
    output = dict(a=[ordinary(i, manifests) for i in range(1,5)], b=[neural(i, manifests) for i in range(1,5)],
                  sha256_of_inputs=FILES, source_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    with result_path.open("x") as f:
        json.dump(output, f, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
