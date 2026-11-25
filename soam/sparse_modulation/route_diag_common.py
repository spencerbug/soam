"""Frozen-corpus construction and sealed single-query scoring for SOAM-120."""

import hashlib
import json
import subprocess
from itertools import combinations

import numpy as np
import torch

from soam.capacity.data import rng
from soam.capacity.engine import tensor_hash
from soam.capacity.models import bank_recall, fingerprint
from soam.capacity.runner import digest

from .common import ROOT, score_arrays
from .track_a import build_model

R1 = ROOT / "reports/sparse-modulation-a"
R2 = ROOT / "reports/sparse-modulation-r2-a"
R1_LOCK = "793b540c05547c8d17efd7b1b2e5d17cdbfd5ebeabb530bb035af49c18f1f11e"
R1_SOURCE = "dc659e6916287b00ad8101994b0305b36ea604625f35b2f4324f74311e57f317"
ACTIVITY = ("content_active", "controller_active", "content_nonzero", "controller_nonzero")
MODELS = ("modulated", "ordinary_sparse", "RNN20", "FF20", "BANK")


def stream(*parts):
    key = "/".join(map(str, ("sm-route-diag-v1", 25112577, *parts))).encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % (2**63)


def json_file(p):
    return json.loads(p.read_text())


def verify_lock(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Source/artifact digest mismatch: {path}")


def verify_source():
    r2paths = json_file(R2 / "source-roster.json")
    paths = sorted(set(r2paths + ["reports/sparse-modulation-r2-a/source-roster.json"]))
    for args in (["ls-files", "--error-unmatch", "--"], ["diff", "--exit-code", "HEAD", "--"]):
        subprocess.run(["git", *args, *paths], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    verify_lock(R1 / "submission-lock.json", R1_LOCK)
    meta = json_file(R1 / "submission-lock.json")
    recorded = R1 / "archive/source.json"
    verify_lock(recorded, meta["files"]["archive/source.json"]["sha256"])
    old = json_file(recorded)
    for name, sha in old["hashes"].items():
        verify_lock(ROOT / name, sha)
    hashed = hashlib.sha256(json.dumps(old["hashes"], sort_keys=True).encode()).hexdigest()
    if hashed != R1_SOURCE or old["fingerprint"] != R1_SOURCE:
        raise ValueError("Wrong training source")
    hashes = {s: digest(ROOT / s) for s in paths}
    return {
        "training_commit": old["commit"],
        "training_source": hashed,
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "paths": hashes,
        "source_fingerprint": hashlib.sha256(
            json.dumps(hashes, sort_keys=True).encode()
        ).hexdigest(),
    }


def locked_file(path):
    verify_lock(R1 / "submission-lock.json", R1_LOCK)
    m = json_file(R1 / "submission-lock.json")["files"]
    verify_lock(path, m[str(path.relative_to(R1))]["sha256"])
    return path


def fresh_screen(bank, root, cfg):
    masks = list(combinations(range(cfg["dimension"]), cfg["erased"]))
    if tuple(cfg["mask_pool_sizes"]) != (600, 600, 620) or len(masks) != 1820:
        raise ValueError("Unexpected corruption configuration")
    chosen = []
    for t in range(len(bank)):
        full = rng(root, t, "mask_partition").permutation(len(masks))
        pool = full[1200:]
        prior = rng(root, t, "screen", "masks").choice(pool, 64, replace=False)
        allowed = pool[~np.isin(pool, prior)]
        if len(allowed) != 556 or np.intersect1d(allowed, full[:1200]).size:
            raise ValueError("Partition mismatch")
        chosen.extend(
            np.random.default_rng(stream(root, t, "fresh-screen"))
            .choice(allowed, 64, replace=False)
            .tolist()
        )
    ids = torch.arange(len(bank)).repeat_interleave(64)
    y = bank[ids]
    x = y.clone()
    x[torch.arange(len(x))[:, None], torch.as_tensor(np.array(masks)[chosen])] = 0
    return {"x": x, "y": y, "identity": ids, "mask_ids": torch.tensor(chosen)}


def load_locked(method, root, cfg, bank, data):
    if method not in MODELS:
        raise ValueError(method)
    p = R1 / "archive" / f"SM1-A-{method}-{root}-M24"
    old = json_file(locked_file(p / "result.json"))
    ev = old["evaluations"]["ordinary"]
    if ev["bank_hash"] != tensor_hash(bank) or old["cell"]["method"] != method:
        raise ValueError("Bank/model mismatch")
    with np.load(locked_file(p / "ordinary.npz"), allow_pickle=False) as past:
        old_mask = past["mask_id"].reshape(24, 64)
        new_mask = data["mask_ids"].numpy().reshape(24, 64)
        if not np.array_equal(past["target_id"], data["identity"].numpy()) or any(
            np.intersect1d(a, b).size for a, b in zip(old_mask, new_mask, strict=True)
        ):
            raise ValueError("Historical query overlap or order mismatch")
    if method == "BANK":
        return None, p, old
    model = build_model(method, root, 24, cfg, None)
    state = torch.load(locked_file(p / "selected.pt"), weights_only=True, map_location="cpu")
    model.load_state_dict(state, strict=True)
    model.eval()
    if fingerprint(model) != old["fit"]["selected_hash"] or ev["parameter_hash"] != fingerprint(
        model
    ):
        raise ValueError("Checkpoint state mismatch")
    return model, p, old


def score_predictions(prediction, data, bank, cfg):
    s = score_arrays(prediction, data, bank, cfg)
    binary = prediction >= 0
    y = data["y"].numpy()
    x = data["x"].numpy()
    ids = data["identity"].numpy()
    wrong = binary != (y > 0)
    distances = ((prediction[:, None] - bank.numpy()[None]) ** 2).sum(-1)
    minima = distances == distances.min(1, keepdims=True)
    q = {
        "exact": ~wrong.any(1),
        "id_correct": (minima.sum(1) == 1) & minima[np.arange(len(ids)), ids],
        "erased_wrong": (wrong & (x == 0)).sum(1),
        "visible_wrong": (wrong & (x != 0)).sum(1),
    }
    if int(q["exact"].sum()) != s["exact_hits"] or int(q["id_correct"].sum()) != s["identity_hits"]:
        raise ValueError("Independent score mismatch")
    return s, q


@torch.no_grad()
def forward_rows(
    model, bank, data, method, check, overrides=None, fallback=None, eligible=None, counted=None
):
    n = len(data["x"])
    out = {k: v.copy() for k, v in fallback.items()} if fallback is not None else {}
    neural = model is not None
    if fallback is None:
        out["prediction"] = np.empty((n, 16), np.float64)
        if neural:
            out["logits"] = np.empty((n, 16), np.float64)
            out["activity"] = np.empty((n, 1 if method == "FF20" else 12, 4), np.uint8)
            if method in ("ordinary_sparse", "modulated"):
                out["routes"] = np.empty((n, 10), np.uint8)
                out["rank_comparisons"] = np.empty(n, np.uint16)
    calls = 0
    for i, x in enumerate(data["x"]):
        if i % 32 == 0:
            check()
        if eligible is not None and not eligible[i]:
            continue
        if counted is not None:
            counted()
        calls += 1
        if neural:
            over = (
                None
                if overrides is None
                else torch.from_numpy(overrides[i : i + 1].astype(np.int64))
            )
            logits, e = model(x[None], diagnostics=True, route_override=over)
            if not torch.isfinite(logits).all():
                raise ValueError("Nonfinite logits")
            out["logits"][i] = logits[0].numpy()
            out["prediction"][i] = (2 * torch.sigmoid(logits) - 1)[0].numpy()
            out["activity"][i] = torch.stack([e[k][0] for k in ACTIVITY], dim=1).numpy()
            if "routes" in out:
                out["routes"][i] = e["routes"][0].numpy()
                out["rank_comparisons"][i] = int(e["rank_comparisons"][0])
        else:
            out["prediction"][i] = bank_recall(x[None], bank)[0].numpy()
    if neural:
        a = out["activity"]
        expected = (10, 10) if "routes" in out else (20, 0)
        if not np.all(a[:, :, :2] == expected) or not np.all(a[:, :, 2:] == expected):
            raise ValueError("Active or nonzero count mismatch")
        if "routes" in out and (
            np.any(out["routes"] >= 64)
            or np.any(np.diff(np.sort(out["routes"], 1).astype(int), axis=1) == 0)
        ):
            raise ValueError("Invalid addressed support")
    if overrides is not None and not np.array_equal(out["routes"], overrides):
        raise ValueError("Forward used wrong route")
    return out, calls
