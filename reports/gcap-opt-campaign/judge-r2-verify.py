"""Round-two independent, read-only replay. Run from main with the pinned A source."""
import hashlib
import json
import os
import resource
import signal
from itertools import combinations
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CPU, (110, 115))
signal.alarm(220)
import numpy as np
import torch
from soam.capacity.models import Memory, fingerprint

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
torch.set_default_dtype(torch.float64)
assert all(os.environ[k] == "1" for k in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
    "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
))
base = Path(__file__).resolve().parents[3]
repo = {t: base / f"soam-gcap-opt-{t.lower()}" for t in ("A", "B")}
dest = {t: p / f"reports/gcap-opt-r2-{t.lower()}" for t, p in repo.items()}
archive = {t: p / "archive" for t, p in dest.items()}


def load(p):
    return json.loads(p.read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rng(*parts):
    key = "/".join(map(str, ("gcap-dev-v1", *parts))).encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % 2**63)


def make_queries(root):
    gen = rng(root, "patterns")
    bank = []
    while len(bank) < 32:
        candidate = gen.integers(2, size=16) * 2 - 1
        if all(np.sum(p != candidate) >= 6 for p in bank):
            bank.append(candidate)
    bank = np.array(bank, dtype=np.float64)
    coords = np.array(list(combinations(range(16), 4)))
    queries = {s: [] for s in ("train", "validation", "screen")}
    pools, practice = [], []
    for j, pattern in enumerate(bank):
        order = rng(root, j, "mask_partition").permutation(1820)
        pools.append(order[:600])
        for split, pool, n in (("train", order[:600], 32),
                               ("validation", order[600:1200], 32),
                               ("screen", order[1200:], 64)):
            chosen = rng(root, j, split, "masks").choice(pool, n, replace=False)
            if split == "train":
                practice.append(chosen)
            cues = np.tile(pattern, (n, 1))
            cues[np.arange(n)[:, None], coords[chosen]] = 0
            queries[split].append(cues)
    return bank, {k: np.vstack(v) for k, v in queries.items()}, np.array(pools), np.array(practice)


@torch.inference_mode()
def predict(model, cues):
    logits = torch.cat([model(x)[0] for x in torch.from_numpy(cues).split(128)])
    return (2 * torch.sigmoid(logits) - 1).numpy()


def mask_ids(cues):
    lookup = {bits: i for i, bits in enumerate(combinations(range(16), 4))}
    return np.array([lookup[tuple(np.flatnonzero(x == 0))] for x in cues])


def balanced_source(source):
    result = []
    for block in source.reshape(24, 1600):
        positions = {}
        for i, slot in enumerate(block):
            positions.setdefault(slot // 33, []).append(i)
        dealt = [[] for _ in range(50)]
        i = 0
        for group in positions.values():
            for pos in group:
                dealt[i % 50].append(pos)
                i += 1
        rows = np.array([block[sorted(row)] for row in dealt])
        assert np.array_equal(np.sort(block), np.sort(rows.ravel()))
        counts = np.stack([np.bincount(row // 33, minlength=32) for row in rows])
        assert (np.ptp(counts, axis=0) <= 1).all()
        result.extend(rows)
    return np.array(result)


def paired_summary(a, b, ids):
    aw = a["wrong"][ids]
    bw = b["wrong"][ids]
    repairs = aw & ~bw
    losses = bw & ~aw
    am = a["missing_only"][ids]
    bm = b["missing_only"][ids]
    return dict(ids=ids.tolist(), anchor_wrong=int(aw.sum()), available_ids=int(aw.any(axis=1).sum()),
                missing_only_opportunities=int(am.sum()), repairs=int(repairs.sum()),
                losses=int(losses.sum()), positive=int((repairs.sum(1) > losses.sum(1)).sum()),
                net=int(repairs.sum() - losses.sum()), jointly_wrong=int((aw & bw).sum()),
                expected_jointly_wrong=float(np.sum(aw.sum(1) * bw.sum(1) / 64)),
                missing_only_repairs=int((repairs & am).sum()), missing_only_losses=int((losses & bm).sum()),
                crosses_up=int(((aw.sum(1) > 6) & (bw.sum(1) <= 6)).sum()),
                crosses_down=int(((aw.sum(1) <= 6) & (bw.sum(1) > 6)).sum()))


sources = {t: load(archive[t] / "source.json") for t in repo}
ledgers = {t: load(archive[t] / "ledger.json") for t in repo}
roster = sources["A"]["hashes"]
finger = sha(json.dumps(roster, sort_keys=True).encode())
assert finger == "d45fe8ce40d51fcff2118088dee645360927888717ac8fc6d0780cb36befb7b8"
config = ledgers["A"]["config"]
assert [k for k in config if config[k] != ledgers["B"]["config"][k]] == ["fixture_root"]
assert set(config) == set(ledgers["B"]["config"])
for t in repo:
    assert roster == sources[t]["hashes"] and sources[t]["fingerprint"] == finger
    for rel, expected in roster.items():
        assert sha((repo[t] / rel).read_bytes()) == expected
        assert sha((archive[t] / "source" / rel).read_bytes()) == expected
    index = load(dest[t] / ("archive-sha256.json" if t == "A" else "artifact_sha256.json"))
    for rel, expected in index.items():
        basepath = archive[t] if t == "A" else repo[t]
        assert sha((basepath / rel).read_bytes()) == expected, rel
    assert ledgers[t]["repeat_exact"]
    assert {r["id"] for r in ledgers[t]["inventory"]} == set(ledgers[t]["trials"])
    assert all(r["status"] == "complete" for r in ledgers[t]["trials"].values())

records = []
checks = {}
for root in (24112403, 24112404):
    bank, queries, _, _ = make_queries(root)
    screen, dev = queries["screen"], queries["validation"]
    screen_ids = np.repeat(np.arange(32), 64)
    dev_ids = np.repeat(np.arange(32), 32)
    smasks, dmasks = mask_ids(screen), mask_ids(dev)
    tmask = mask_ids(queries["train"])
    for i in range(32):
        s, d, tr = set(smasks.reshape(32,64)[i]), set(dmasks.reshape(32,32)[i]), set(tmask.reshape(32,32)[i])
        assert len(s) == 64 and len(d) == len(tr) == 32 and not (s & d or s & tr or tr & d)
    source = rng(root, 32, 32, "presentations").integers(0, 1056, size=(1200, 32))
    broad = balanced_source(source)
    checks[root] = {"arms": {}}
    gate = {}
    for arm, track in (("anchor", "A"), ("projection", "A"), ("balanced", "B"), ("bank", "A")):
        families = ("BANK",) if arm == "bank" else ("GATE",) if arm == "anchor" else config["models"]
        for family in families:
            name = f"R2-A-BANK-{root}" if family == "BANK" else f"R2-{track}-{family}-{arm}-{root}"
            trial = archive[track] / name
            rec = load(trial / "result.json")
            assert rec["source_commit"] == sources[track]["commit"] and rec["source_fingerprint"] == finger
            assert rec["screen_cues_sha256"] == sha(screen.tobytes()) and rec["bank_sha256"] == sha(bank.tobytes())
            assert rec["no_write_verified"]
            val_correct = np.ones(1024, dtype=bool)
            if family != "BANK":
                fit = rec["fit"]
                with np.load(trial / "presentation-slots.npz") as slots:
                    assert np.array_equal(slots["source"], source)
                    assert np.array_equal(slots["delivered"], broad if arm == "balanced" else source)
                assert len(fit["validation_history"]) == 25 and fit["updates"] == 1200
                hist = fit["validation_history"]
                assert [h["update"] for h in hist] == list(range(0,1201,50))
                best = min(hist, key=lambda h:h["loss"])
                assert best["update"] == fit["selected_update"] and best["loss"] == fit["best_loss"]
                model = Memory(family, 32, root, config)
                assert fingerprint(model) == fit["initial_parameter_hash"]
                model.load_state_dict(torch.load(trial / "selected.pt", map_location="cpu", weights_only=True))
                prediction = predict(model, screen)
                val_correct = ((predict(model, dev) >= 0) == (bank[dev_ids] > 0)).all(-1)
                assert val_correct.mean() == best["exact_recall"]
                assert fingerprint(model) == rec["parameter_hash"] == fit["selected_parameter_hash"]
            else:
                match = ((screen[:,None,:] == 0) | (screen[:,None,:] == bank)).all(-1)
                assert (match.sum(1) == 1).all()
                prediction = bank[match.argmax(1)]
            with np.load(trial / "predictions.npz") as p:
                assert np.array_equal(p["prediction"], prediction)
            errors = (prediction >= 0) != (bank[screen_ids] > 0)
            erased = (errors & (screen == 0)).sum(-1)
            visible = (errors & (screen != 0)).sum(-1)
            with np.load(trial / "aligned.npz") as raw:
                for k, v in (("ids",screen_ids),("masks",smasks),("validation_ids",dev_ids),
                             ("validation_masks",dmasks),("validation_correct",val_correct),
                             ("erased",erased),("visible",visible)):
                    assert np.array_equal(raw[k], v), (name,k)
            wrong = errors.any(axis=1).reshape(32,64)
            dist = ((prediction[:,None,:] - bank)**2).sum(-1)
            nearest = dist == dist.min(1,keepdims=True)
            identity = nearest[np.arange(2048),screen_ids] & (nearest.sum(1)==1)
            exact = int((~wrong).sum())
            worst = int((~wrong).sum(1).min())
            qualified = bool(exact/2048 >= .95 and identity.mean() >= .95 and errors.mean() <= .01 and worst >= 58)
            met = rec["metrics"]
            assert (exact/2048,worst/64,identity.mean(),errors.mean(),qualified) == (
                met["exact_recall"], met["worst_association_recall"], met["identity_accuracy"],
                met["bit_error"], met["qualifies"])
            records.append(dict(root=root,arm=arm,model=family,qualifies=qualified,correct=exact,worst=worst,
                                correct_identity=int(identity.sum()),erased=int(erased.sum()),visible=int(visible.sum())))
            if family == "GATE":
                ranking = np.lexsort((np.arange(32), val_correct.reshape(32,32).sum(1)))
                gate[arm] = dict(wrong=wrong, missing_only=((erased>0) & (visible==0)).reshape(32,64), rank=ranking)
                if arm == "projection":
                    with np.load(trial / "gradient-traces.npz") as g:
                        action = g["accepted"].astype(bool)
                        conflict = g["dot"] < 0
                        assert len(conflict) == 1200 and np.array_equal(conflict,g["conflict"])
                        assert np.array_equal(action,conflict & ~(g["veto"].astype(bool) | g["degenerate"].astype(bool)))
                        angles = np.degrees(np.arccos(g["rotation_cosine"][action]))
                        checks[root]["projection_trace"] = dict(
                            conflicts=int(conflict.sum()), accepted=int(action.sum()), median_angle_deg=float(np.median(angles)),
                            post_adam_nonpositive_regularized=int((g["actual_regularized_dot"] <= 0).sum()))
            assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss < 1024**3
    for arm in ("projection","balanced"):
        a,b = gate["anchor"],gate[arm]
        hard = a["rank"][:8]
        all_ids = np.arange(32)
        groups = {"full":all_ids, "hard":hard, "complement":np.setdiff1d(all_ids,hard), "mirror":b["rank"][:8]}
        checks[root]["arms"][arm] = {k:paired_summary(a,b,inds) for k,inds in groups.items()}
    checks[root]["multiset_and_diversity"] = {}
    for label, schedule in (("anchor",source),("balanced",broad)):
        counts = np.stack([np.bincount(row // 33,minlength=32) for row in schedule])
        longest = max(np.diff(np.r_[-1, np.flatnonzero(column), 1200]).max()-1 for column in counts.T)
        checks[root]["multiset_and_diversity"][label] = dict(mean_distinct=float((counts>0).sum(1).mean()),
                                                              longest_omission=int(longest))
print(json.dumps(dict(fits=0,source_fingerprint=finger,versions=[str(torch.__version__),np.__version__],
                      sources={t:s["commit"] for t,s in sources.items()},records=records,checks=checks),indent=2))
