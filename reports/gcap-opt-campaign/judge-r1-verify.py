"""Round-one independent, read-only replay. Run from main with the pinned A source."""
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
dest = {t: p / f"reports/gcap-opt-{t.lower()}" for t, p in repo.items()}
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


def mask_exposure(root, pools, practice):
    slots = rng(root, 32, 32, "presentations").integers(32 * 33, size=38400)
    ids, positions = np.divmod(slots, 33)
    erased = positions < 32
    fixed = np.full(len(slots), -1)
    fixed[erased] = practice[ids[erased], positions[erased]]
    wide = np.full(len(slots), -1)
    draws = rng(root, "gcap-opt-b", "coverage_draws").integers(600, size=sum(erased))
    wide[erased] = pools[ids[erased], draws]
    outcomes = {}
    for name, masks in (("constant", fixed), ("decay", fixed), ("coverage", wide)):
        pairs = np.column_stack((ids, masks))
        outcomes[name] = (sha(pairs.astype("<i8").tobytes()), len(np.unique(pairs, axis=0)))
    return outcomes


@torch.inference_mode()
def predict(model, cues):
    logits = torch.cat([model(x)[0] for x in torch.from_numpy(cues).split(128)])
    return (2 * torch.sigmoid(logits) - 1).numpy()


ledgers = {t: load(p / "ledger.json") for t, p in archive.items()}
sources = {t: load(p / "source.json") for t, p in archive.items()}
common = sources["A"]["hashes"]
assert sources["B"]["hashes"] == common
finger = sha(json.dumps(common, sort_keys=True).encode())
assert finger == sources["B"]["fingerprint"] == sources["A"]["fingerprint"]
for t in repo:
    index = load(dest[t] / ("archive-sha256.json" if t == "A" else "artifact_sha256.json"))
    for rel, digest in index.items():
        p = (archive[t] if t == "A" else repo[t]) / rel
        assert sha(p.read_bytes()) == digest, p
    for rel, digest in common.items():
        assert sha((archive[t] / "source" / rel).read_bytes()) == digest
        assert sha((repo[t] / rel).read_bytes()) == digest
    assert set(ledgers[t]["trials"]) == {r["id"] for r in ledgers[t]["inventory"]}
    assert all(r["status"] == "complete" for r in ledgers[t]["trials"].values())
    assert ledgers[t]["repeat_exact"]
configs = [ledgers[t]["config"] for t in ("A", "B")]
assert set(configs[0]) == set(configs[1])
assert [k for k in configs[0] if configs[0][k] != configs[1][k]] == ["fixture_root"]
assert configs[0]["fixture_root"] == 24112491 and configs[1]["fixture_root"] == 24112492
results = []
for root in (24112401, 24112402):
    bank, queries, pools, practice = make_queries(root)
    reference = {}
    exposures = mask_exposure(root, pools, practice)
    for family in ("GATE", "MOD", "FLAT", "RNN", "RNN2", "FF", "BANK"):
        arms = ("bank",) if family == "BANK" else ("constant", "decay", "coverage")
        for arm in arms:
            t = "B" if arm == "coverage" else "A"
            trial = archive[t] / (f"R1-A-BANK-{root}" if family == "BANK" else f"R1-{t}-{family}-{arm}-{root}")
            rec = load(trial / "result.json")
            assert rec["bank_sha256"] == sha(bank.tobytes())
            assert rec["screen_cues_sha256"] == sha(queries["screen"].tobytes())
            assert rec["source_fingerprint"] == finger
            assert rec["source_commit"] == sources[t]["commit"]
            assert rec["no_write_verified"]
            with np.load(trial / "predictions.npz") as stored:
                prediction = stored["prediction"]
            info = {"root": root, "model": family, "arm": arm}
            if family != "BANK":
                model = Memory(family, 32, root, configs[t == "B"])
                assert fingerprint(model) == rec["fit"]["initial_parameter_hash"]
                state = torch.load(trial / "selected.pt", weights_only=True, map_location="cpu")
                model.load_state_dict(state)
                assert fingerprint(model) == rec["fit"]["selected_parameter_hash"]
                assert np.array_equal(predict(model, queries["screen"]), prediction)
                fit = rec["fit"]
                hist = fit["validation_history"]
                assert [h["update"] for h in hist] == list(range(0, 1201, 50))
                best = min(hist, key=lambda h: h["loss"])
                assert best["update"] == fit["selected_update"]
                assert (rec["exposure"]["pattern_mask"], rec["exposure"]["distinct_records_including_clean"]) == exposures[arm]
                if arm == "constant":
                    reference[family] = rec
                else:
                    ref = reference[family]
                    assert ref["exposure"]["pattern_clean"] == rec["exposure"]["pattern_clean"]
                    assert ref["fit"]["presentations_sha256"] == fit["presentations_sha256"]
                    if arm == "decay":
                        assert ref["prefix600"] == rec["prefix600"]
                        assert ref["fit"]["validation_history"][:13] == hist[:13]
                if family == "GATE":
                    info.update(selected_update=best["update"], selected_bce=best["loss"],
                                late_range=float(np.ptp([h["loss"] for h in hist[-5:]])),
                                distinct_training_records=exposures[arm][1])
                    for split in ("train", "validation"):
                        pred = predict(model, queries[split])
                        rate = np.mean(np.all((pred >= 0) == (bank.repeat(32, axis=0) > 0), axis=1))
                        assert rate == rec["diagnostics"]["practice" if split == "train" else split]["exact_recall"]
                        info[split + "_exact"] = rate
                assert fingerprint(model) == rec["parameter_hash"]
            else:
                x = queries["screen"]
                matches = np.all((x[:, None] == 0) | (x[:, None] == bank), axis=-1)
                assert np.all(matches.sum(axis=1) == 1)
                assert np.array_equal(bank[matches.argmax(axis=1)], prediction)
            identities = np.arange(32).repeat(64)
            wrong = (prediction >= 0) != (bank[identities] > 0)
            exact = ~wrong.any(axis=1)
            hard = exact.reshape(32, 64).sum(axis=1)
            distances = ((prediction[:, None, :] - bank) ** 2).sum(axis=2)
            nearest = distances == distances.min(axis=1, keepdims=True)
            correct_id = nearest[np.arange(2048), identities] & (nearest.sum(axis=1) == 1)
            qualified = bool(exact.mean() >= .95 and correct_id.mean() >= .95
                             and wrong.mean() <= .01 and hard.min() / 64 >= .90)
            metrics = rec["metrics"]
            assert (exact.mean(), correct_id.mean(), wrong.mean(), hard.min()/64, qualified) == (
                metrics["exact_recall"], metrics["identity_accuracy"], metrics["bit_error"],
                metrics["worst_association_recall"], metrics["qualifies"])
            info.update(exact=int(exact.sum()), worst=int(hard.min()),
                        worst_ids=np.where(hard == hard.min())[0].tolist(),
                        identity=int(correct_id.sum()), erased_errors=int(wrong[queries["screen"] == 0].sum()),
                        visible_errors=int(wrong[queries["screen"] != 0].sum()), qualified=qualified)
            results.append(info)
            assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss < 1024**3
print(json.dumps(dict(fits=0, torch=str(torch.__version__), numpy=np.__version__,
                      scientific_fingerprint=finger, sources={t: s["commit"] for t, s in sources.items()},
                      results=results), indent=2))
