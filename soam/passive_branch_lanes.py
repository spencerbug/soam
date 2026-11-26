"""PB1 symmetric sensory memory, shared retained/restart kernel and provenance of actual reads."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, sort_keys=True, indent=1, allow_nan=False) + "\n")
    temp.replace(path)


def symbols(x):
    return (x.argmax(axis=-1) + 1).astype(np.uint8) * x.any(axis=-1)


def sensory(x, observed):
    require(
        x.shape == (16, 4)
        and x.dtype == np.float64
        and np.all((x == 0) | (x == 1))
        and np.all(x.sum(1) <= 1)
        and x.sum() == observed,
        "Invalid ordinary sensory input",
    )


def fit_cue(clean):
    require(
        clean.shape == (16, 16, 4)
        and clean.dtype == np.float64
        and np.all((clean == 0) | (clean == 1))
        and np.all(clean.sum(2) == 1),
        "Clean sensory acquisition",
    )
    s = clean.reshape(16, 64)
    require(np.unique(s, axis=0).shape[0] == 16, "Duplicate acquired cue")
    centered = s - 0.25
    w = (centered.T @ centered) / 16
    for g in range(16):
        block = slice(4 * g, 4 * g + 4)
        w[block, block] = 0
    require(np.array_equal(w, w.T), "Cue weight symmetry")
    w.flags.writeable = False
    return w


def lanes(w, obs, late, prior):
    require(w.dtype == np.float64 and w.shape == (64, 64), "Invalid acquired cue matrix")
    free = np.flatnonzero(~obs.any(axis=1))
    known = obs.any(axis=1)
    fields = np.zeros((16, 4), dtype=np.float64)
    for g in free:
        fields[g] = w[4 * g : 4 * g + 4] @ obs.reshape(64)
    order = np.argsort(-fields[free], axis=1, kind="stable")
    ordered = np.take_along_axis(fields[free], order, axis=1)
    pivot_pos = int(np.argmin(ordered[:, 0] - ordered[:, 1]))
    pivot = int(free[pivot_pos])
    seeds = order[pivot_pos, :2].astype(np.uint8)
    if prior is not None:
        require(
            prior.shape == (2, 16, 4)
            and prior.dtype == np.float64
            and np.all((prior == 0) | (prior == 1))
            and np.all(prior.sum(axis=2) <= 1),
            "Invalid warm state",
        )
    init = np.repeat(obs[None], 2, axis=0) if prior is None else prior.copy()
    init[:, known] = obs[known]
    terminal = init.copy()
    states = np.empty((2, 3, 16), dtype=np.uint8)
    visit = np.full((2, 2, 16), -1, dtype=np.int8)
    field_trace = np.zeros((2, 2, 16, 4), dtype=np.float64)
    energy = np.empty((2, 3), dtype=np.float64)
    for lane in range(2):
        s = terminal[lane]
        s[pivot] = 0
        s[pivot, seeds[lane]] = 1
        v = s.reshape(64)
        states[lane, 0] = symbols(s)
        energy[lane, 0] = -0.5 * (v @ w @ v)
        itinerary = free if lane == 0 else free[::-1]
        for t in range(2):
            running = energy[lane, t]
            for g in itinerary:
                f = w[4 * g : 4 * g + 4] @ v
                field_trace[lane, t, g] = f
                top = f.max()
                best = np.flatnonzero(f == top)
                old = f @ s[g]
                visit[lane, t, g] = 0
                if len(best) == 1 and top > 0 and top > old:
                    vspot = int(best[0])
                    s[g] = 0
                    s[g, vspot] = 1
                    running -= top - old
                    visit[lane, t, g] = vspot + 1
            states[lane, t + 1] = symbols(s)
            energy[lane, t + 1] = -0.5 * (v @ w @ v)
            require(
                running == energy[lane, t + 1]
                and running <= energy[lane, t]
                and np.array_equal(s[known], obs[known]),
                "Cue clamp or energy discrepancy",
            )
    scores = np.zeros(2)
    support = np.zeros((2, 2, 4))
    if late is not None:
        ids = np.flatnonzero(late.any(axis=1))
        for i in range(2):
            withheld = terminal[i].copy()
            withheld[ids] = 0
            for j, g in enumerate(ids):
                f = w[4 * g : 4 * g + 4] @ withheld.reshape(64)
                support[i, j] = f
                c = int(late[g].argmax())
                scores[i] += f[c] - np.max(f[np.arange(4) != c])
    weights = np.full(2, 0.5)
    if scores[0] != scores[1]:
        weights[:] = 0.0
        weights[scores.argmax()] = 1.0
    return {
        "states": states,
        "terminal": terminal,
        "visit": visit,
        "energy": energy,
        "pivot": np.int64(pivot),
        "categories": seeds,
        "seed_fields": fields,
        "scores": scores,
        "weights": weights,
        "support_fields": support,
        "preseed": symbols(init),
        "visit_fields": field_trace,
    }


def first(W, x):
    """No context, identity, feature, future observation or order index enters these lanes."""
    sensory(x, 10)
    return lanes(W, x, None, None)


def second(W, x, h, prior=None):
    """Cold has only observed x/h; warm adds the two G1 sensory states."""
    sensory(x, 10)
    sensory(h, 2)
    require(not np.any(h.any(1) & x.any(1)), "Overlapping passive glimpses")
    return lanes(W, x + h, h, prior)


def dag(policy):
    """A factorized graph: template indices plus explicit bank/row/context selectors."""
    nodes = {}

    def node(name, parents, reference):
        require(all(p in nodes for p in parents), "Nontopological provenance edge")
        nodes[name] = {"id": len(nodes), "parents": list(parents), "value": reference}

    for name, path in (
        ("W", "parameters.npz/W"),
        ("D", "parameters.npz/D"),
        ("R", "parameters.npz/R[c]"),
        ("context", "observed c in {0,1}"),
        ("x", "observations.npz/x[p]"),
        ("h", "observations.npz/h[q]"),
    ):
        node(name, [], path)
    for g in ("G1", "G2"):
        file = "shared prefix.npz [p]" if g == "G1" else "terminal.npz [q]"
        obs = g + ".observed"
        node(obs, ["x"] if g == "G1" else ["x", "h"], "x" if g == "G1" else "disjoint x+h")
        node(g + ".pivot", [obs, "W"], file + " pivot,categories,seed_fields")
        for l in (0, 1):
            a = f"{g}.{l}."
            carry = [f"G1.{l}.sweep2"] if g == "G2" and policy == "retain" else []
            node(a + "clamp", [obs, *carry], file + f" preseed[{l}] (0=unknown,1..4=symbol)")
            node(a + "seed", [a + "clamp", g + ".pivot"], file + f" states[{l},0],energy[{l},0]")
            for t in (1, 2):
                before = a + ("seed" if t == 1 else "sweep1")
                node(
                    a + f"sweep{t}",
                    [before, obs, "W"],
                    file
                    + f" states[{l},{t}],energy[{l},{t}],visit[{l},{t - 1}],visit_fields[{l},{t - 1}]; order asc/desc on free groups",
                )
            node(
                a + "support",
                [a + "sweep2", "W", "h"] if g == "G2" else [],
                file + f" support_fields[{l}],scores[{l}] (G1 fixed zero)",
            )
            node(a + "drive", [a + "sweep2", "D", "context"], file + f" drive[{l},c]")
            node(a + "f0", [], file + f" feature_states[{l},c,0]")
            for t in (1, 2, 3, 4):
                node(
                    a + f"f{t}",
                    [a + f"f{t - 1}", a + "drive", "R", "context"],
                    file + f" feature_fields[{l},c,{t - 1}],feature_states[{l},c,{t}]",
                )
        node(
            g + ".weights",
            [g + ".0.support", g + ".1.support"],
            file + " weights (includes rejected candidate)",
        )
        node(
            g + ".cue_mix", [g + ".weights", g + ".0.sweep2", g + ".1.sweep2"], file + " mixed_cue"
        )
        node(
            g + ".feature_mix",
            [g + ".weights", g + ".0.f4", g + ".1.f4"],
            file + " mixed_features[c]",
        )
        node(g + ".decision", [g + ".feature_mix"], "sign(>=0), accept min absolute component >=.5")
    node("truth", [], "evaluator.npz/payloads[member[q],c], visible only to scorer")
    node(
        "G1.error",
        ["G1.decision", "truth"],
        "first-errors.json lookup bank/p/c; truth uses prefix member",
    )
    node("error", ["G2.decision", "truth"], "errors.json lookup bank/q/c")
    return nodes


def identical_pairs(collection, index, take, label):
    """A contiguous byte comparison also detects different signed-zero encodings."""
    for k, v in collection.items():
        a = np.ascontiguousarray(v[take])
        b = np.ascontiguousarray(v[index[take]])
        require(
            a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes(),
            f"{label} trace collision: {k}",
        )


def stack_rows(rows):
    return {k: np.stack([r[k] for r in rows]) for k in rows[0]}


def decode_bank(shared, dest, root, phase, receipt_sha, policy, count, guard):
    from soam.passive_branch_common import feature_read, load_fields

    def load(request):
        return load_fields(shared, root, phase, receipt_sha, request)

    par = load({"parameters.npz": ["W", "D", "R"]})
    ob = load({"observations.npz": ["x", "h", "prefix_idx"]})
    w, d, r = (par[k] for k in ("W", "D", "R"))
    x, h, idx = (ob[k] for k in ("x", "h", "prefix_idx"))
    require(
        w.shape == (64, 64)
        and d.shape == (64, 32)
        and r.shape == (2, 16, 16)
        and x.shape == (128, 16, 4)
        and h.shape == (256, 16, 4)
        and idx.shape == (256,)
        and np.all((idx >= 0) & (idx < 128)),
        "Policy inputs",
    )
    hashes = {k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in par.items()}
    prefix = load({"prefix.npz": ["terminal"]})["terminal"] if policy == "retain" else None
    rows = []
    for q in range(256):
        if q % 8 == 0:
            guard()
        require(count[0] < 256, "G2 episode cap")
        count[:4] += (
            1,
            4,
            16,
            4,
        )  # attempted G2, pivot fields, four-category updates, support fields
        trace = second(w, x[idx[q]], h[q], None if prefix is None else prefix[idx[q]])
        outputs = []
        for z in trace["terminal"]:
            require(count[4] < 512, "Final feature-call cap")
            count[4:] += (1, 8)
            outputs.append(feature_read(d, r, z))
        for k in ("drive", "feature_states", "feature_fields"):
            trace[k] = np.stack([f[k] for f in outputs])
        weight = trace["weights"]
        trace["mixed_cue"] = np.einsum("l,lgs->gs", weight, trace["terminal"])
        trace["mixed_features"] = np.einsum("l,lcb->cb", weight, trace["feature_states"][:, :, -1])
        rows.append(trace)
    require(count.tolist() == [256, 1024, 4096, 1024, 512, 4096], "Incomplete operation counts")
    final = stack_rows(rows)
    require(all(np.isfinite(v).all() for v in final.values()), "Nonfinite read")
    np.savez_compressed(dest / "terminal.npz", **final)
    guard()
    seal = digest(dest / "terminal.npz")
    save(
        dest / "seal.json",
        {
            "terminal_sha256": seal,
            "shared_receipt_sha256": receipt_sha,
            "root": root,
            "policy": policy,
            "source_parameters": hashes,
            "inference_used_G1_terminals": policy == "retain",
            "inference_used_evaluator": False,
            "counts": count.tolist(),
        },
    )
    # Both policies may now inspect the full earlier ledger for error provenance.
    prefix_keys = list(final)
    # Early source generated by the same cue and feature kernels.
    prior = load({"prefix.npz": prefix_keys})
    e = load({"evaluator.npz": ["clean", "payloads", "member", "stratum", "mask", "twin_partner"]})
    members, st, masks, twins = (e[n] for n in ("member", "stratum", "mask", "twin_partner"))
    require(
        members.shape == st.shape == masks.shape == (256,)
        and np.all(st == np.tile(np.repeat([0, 1], 8), 16)),
        "Stratum ordering",
    )
    require(
        np.array_equal(members, np.repeat(np.arange(16), 16))
        and np.array_equal(masks, np.tile(np.arange(8), 32)),
        "Member/mask order differs",
    )
    mate = twins[members] * 16 + st * 8 + masks
    pmate = twins[np.arange(128) // 8] * 8 + np.arange(128) % 8
    identical_pairs({"x": x, **prior}, pmate, np.ones(128, dtype=bool), "G1")
    identical_pairs({"x": x[idx], "h": h, **final}, mate, st == 1, "G2")
    clean = e["clean"][members]
    target = e["payloads"][members] > 0
    zhit = (final["terminal"] == clean[:, None]).all(axis=(2, 3))
    oldzhit = (prior["terminal"][idx] == clean[:, None]).all(axis=(2, 3))
    sign = final["mixed_features"] >= 0
    right = (sign == target).all(-1)
    accept = np.abs(final["mixed_features"]).min(-1) >= 0.5
    amb = st == 1
    require(
        right[amb].sum() <= 128 and 2 * (accept[amb] & ~right[amb]).sum() >= accept[amb].sum(),
        "Ambiguity bound",
    )
    feature = final["feature_states"]
    lanehit = (feature[:, :, :, -1] >= 0) == target[:, None]
    early = feature[:, :, :, 1] >= 0
    last = feature[:, :, :, -1] >= 0
    # Earlier evidence predicts actual arriving symbols before any union clamp.
    hmask = h.any(-1)
    hsym = symbols(h)
    prior_sym = symbols(prior["terminal"][idx])
    refree = ~(x[idx] + h).any(-1)
    refree[np.arange(256), final["pivot"]] = False
    support_trace = {}
    rows_errors = []
    for i in range(256):
        oldmatch = np.sum((prior_sym[i] == hsym[i, None]) & hmask[i, None], axis=-1)
        chosen = final["weights"][i]
        for c in range(2):
            if not (accept[i, c] and not right[i, c]):
                continue
            actual = lanehit[i, :, c].all(-1)
            rows_errors.append(
                {
                    "id": f"{root}:q{i}:c{c}:error",
                    "q": i,
                    "prefix": int(idx[i]),
                    "context": c,
                    "member": int(members[i]),
                    "stratum": int(st[i]),
                    "mask": int(masks[i]),
                    "prior_exact_lanes": oldzhit[i].tolist(),
                    "prior_G2_symbol_matches": oldmatch.tolist(),
                    "prior_values_on_three_free": prior_sym[i][:, refree[i]].tolist(),
                    "terminal_exact_cue_lanes": zhit[i].tolist(),
                    "feature_correct_lanes": actual.tolist(),
                    "scores": final["scores"][i].tolist(),
                    "weights": chosen.tolist(),
                    "correct_lane_excluded": bool(np.any(actual & (chosen == 0))),
                    "tie_merge_lost_correct_lane": bool(np.any(actual) and chosen[0] == 0.5),
                    "stage2_flipped_correct_to_wrong": np.sum(
                        (early[i, :, c] == target[i, c]) & (last[i, :, c] != target[i, c]), axis=1
                    ).tolist(),
                    "wrong_output_bits": np.flatnonzero(sign[i, c] != target[i, c]).tolist(),
                }
            )
    for s, label in ((0, "resolved"), (1, "ambiguous")):
        take = st == s
        scores = right[take]
        ac = accept[take]
        mis = sign[take] != target[take]
        weighted_first = np.einsum("ql,qlcb->qcb", final["weights"], feature[:, :, :, 1]) >= 0
        early_hit = (weighted_first[take] == target[take]).all(-1)
        selected = final["weights"][take]
        support_trace[label] = {
            "rows": int(scores.size),
            "exact": int(scores.sum()),
            "wrong_bits": int(mis.sum()),
            "accepted": int(ac.sum()),
            "accepted_wrong": int((ac & ~scores).sum()),
            "per_member_exact": scores.reshape(16, 8, 2).sum((1, 2)).tolist(),
            "per_member_context_exact": scores.reshape(16, 8, 2).sum(1).tolist(),
            "per_bit_errors": mis.sum((0, 1)).tolist(),
            "G1_any_exact_cue": int(oldzhit[take].any(axis=1).sum()),
            "G2_any_exact_cue": int(zhit[take].any(axis=1).sum()),
            "G1_duplicate_lanes": int((prior_sym[take, 0] == prior_sym[take, 1]).all(-1).sum()),
            "G2_duplicate_lanes": int(
                (final["states"][take, 0, -1] == final["states"][take, 1, -1]).all(-1).sum()
            ),
            "G1_exact_features": int(
                ((prior["mixed_features"][idx[take]] >= 0) == target[take]).all(-1).sum()
            ),
            "G1_accepted_wrong": int(
                (
                    (np.abs(prior["mixed_features"][idx[take]]).min(-1) >= 0.5)
                    & ~((prior["mixed_features"][idx[take]] >= 0) == target[take]).all(-1)
                ).sum()
            ),
            "fusion_ties": int((selected[:, 0] == 0.5).sum()),
            "lane0_selected": int((selected[:, 0] == 1).sum()),
            "lane1_selected": int((selected[:, 1] == 1).sum()),
            "mixed_exact_cues": int((final["mixed_cue"][take] == clean[take]).all((1, 2)).sum()),
            "stage2_first_exact": int(early_hit.sum()),
            "stage2_repairs": int((scores & ~early_hit).sum()),
            "stage2_losses": int((~scores & early_hit).sum()),
            "feature_state_changed_bits": int((weighted_first[take] != sign[take]).sum()),
        }
    # The two final strata share each first observation physically. Enumerate each prefix only once.
    first_errors = []
    for p in range(128):
        m = p // 8
        for c in (0, 1):
            f = prior["mixed_features"][p, c]
            target_bits = e["payloads"][m, c] > 0
            bad = np.flatnonzero((f >= 0) != target_bits)
            if len(bad) and np.abs(f).min() >= 0.5:
                first_errors.append(
                    {
                        "id": f"{root}:p{p}:c{c}:G1.error",
                        "prefix": p,
                        "context": c,
                        "member": m,
                        "mask": p % 8,
                        "wrong_output_bits": bad.tolist(),
                        "exact_cue_lanes": (prior["terminal"][p] == e["clean"][m])
                        .all((1, 2))
                        .tolist(),
                        "correct_feature_lanes": (
                            (prior["feature_states"][p, :, c, -1] >= 0) == target_bits
                        )
                        .all(-1)
                        .tolist(),
                    }
                )
    save(dest / "first-errors.json", first_errors)
    save(dest / "errors.json", rows_errors)
    require(
        len(rows_errors) == int((accept & ~right).sum()) and digest(dest / "terminal.npz") == seal,
        "Error index or seal",
    )
    require(
        all(hashlib.sha256(v.tobytes()).hexdigest() == hashes[k] for k, v in par.items()),
        "Parameter mutation",
    )
    return {
        "root": root,
        "policy": policy,
        "metrics": support_trace,
        "confident_error_count": len(rows_errors),
        "first_confident_error_count": len(first_errors),
        "counts": count.tolist(),
        "W_bytes": w.nbytes,
        "D_bytes": d.nbytes,
        "R_bytes": r.nbytes,
        "prefix_receipt_sha256": receipt_sha,
        "terminal_sha256": seal,
    }


def run_policy(release_path, policy):
    """One explicitly released read-only PB1 policy job; both policies use this exact body."""
    import os
    import resource
    import subprocess
    import sys
    import time

    import torch

    from soam import passive_branch_common as common
    from soam.cue_assist_common import THREADS

    cpu, wall = time.process_time(), time.monotonic()
    release = json.loads(Path(release_path).read_text())
    track, module = {
        "retain": ("A", "soam.passive_branch_lanes"),
        "restart": ("B", "soam.passive_branch_restart"),
    }[policy]
    phase = release["phase"]
    roots = {"fixture": ["PB1-fixture"], "science": common.BANKS}[phase]
    job_id = f"PB1-{track}-" + ("F" if phase == "fixture" else "D")
    cap = release["caps"]
    require(
        release["campaign"] == "SOAM-130"
        and release["numerical_release"] is True
        and release["job_id"] == job_id
        and release["module"] == module
        and release["roots"] == roots
        and set(release["shared_receipts"]) == set(roots)
        and cap["builds"] == 0,
        "Unregistered policy job",
    )
    cwd = Path.cwd().resolve()
    need_paths = {
        "soam/__init__.py",
        "soam/passive_branch_lanes.py",
        "soam/passive_branch_common.py",
        "soam/cue_assist_common.py",
        "soam/cue_assist_lookup.py",
        "docs/PASSIVE_BRANCH_COMPLETION.md",
        module.replace(".", "/") + ".py",
    }
    roster = release["source_hashes"]
    require(
        need_paths <= set(roster)
        and str(cwd) == release["expected_worktree"]
        and os.environ.get("PYTHONPATH") == str(cwd)
        and sys.executable == release["expected_python"]
        and all(os.environ.get(k) == "1" for k in THREADS),
        "Source/runtime custody",
    )
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    require(
        head == release["source_commit"]
        and Path(__file__).resolve() == cwd / "soam/passive_branch_lanes.py"
        and roster["docs/PASSIVE_BRANCH_COMPLETION.md"] == release["protocol_sha256"],
        "Revision custody",
    )
    for name, value in roster.items():
        source = (cwd / name).resolve()
        require(source.is_relative_to(cwd) and digest(source) == value, "Source changed: " + name)
    for name, mod in list(sys.modules.items()):
        if name == "soam" or name.startswith("soam."):
            require(
                Path(mod.__file__).resolve().relative_to(cwd).as_posix() in roster,
                "Unsealed import " + name,
            )
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *roster], check=True)
    shared = Path(release["shared_dir"])
    dest = Path(release["output_dir"])
    require(
        shared.is_absolute()
        and shared.resolve() == shared
        and dest.resolve() == dest
        and dest == cwd / "reports" / f"passive-branch-{track.lower()}" / "raw" / job_id,
        "Unexpected paths",
    )
    for root in roots:
        require(
            digest(shared / root / "receipt.json") == release["shared_receipts"][root],
            "Shared bank changed",
        )
    dest.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    receipt = {
        "job_id": job_id,
        "policy": policy,
        "status": "started",
        "builds": 0,
        "roots": roots,
        "phase": phase,
        "source_commit": head,
        "source_hashes": roster,
        "source_fingerprint": hashlib.sha256(
            json.dumps(roster, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        "shared_receipts": release["shared_receipts"],
        "release_sha256": digest(release_path),
        "software": {
            "python": sys.version,
            "numpy": np.__version__,
            "torch": str(torch.__version__),
            "threads": {k: os.environ[k] for k in THREADS},
            "dtype": "float64",
        },
        "caps": cap,
        "worktree": str(cwd),
        "argv": sys.argv,
        "banks": {},
        "attempted_roots": [],
    }

    def guard():
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
        size = sum(f.stat().st_size for f in dest.rglob("*") if f.is_file())
        require(
            time.process_time() - cpu <= cap["cpu_seconds"]
            and time.monotonic() - wall <= cap["wall_seconds"]
            and rss <= cap["rss_bytes"]
            and size + 65536 <= cap["artifact_bytes"],
            "Job crossed resource bound",
        )

    def persist():
        receipt.update(cpu_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - wall)
        save(dest / "job.json", receipt)

    persist()
    try:
        save(dest / "dag.json", dag(policy))
        for root in roots:
            guard()
            out = dest / root
            out.mkdir()
            receipt["attempted_roots"].append(root)
            persist()
            count = np.lib.format.open_memmap(
                out / "counts.npy", mode="w+", dtype=np.int64, shape=(6,)
            )
            count[:] = 0
            result = decode_bank(
                shared / root,
                out,
                root,
                phase,
                release["shared_receipts"][root],
                policy,
                count,
                guard,
            )
            count.flush()
            save(out / "result.json", result)
            receipt["banks"][root] = {
                "result_sha256": digest(out / "result.json"),
                "counts": result["counts"],
                "terminal_sha256": result["terminal_sha256"],
            }
            persist()
        guard()
        receipt["artifacts"] = {
            p.relative_to(dest).as_posix(): {"sha256": digest(p), "bytes": p.stat().st_size}
            for p in sorted(dest.rglob("*"))
            if p.is_file() and p != dest / "job.json"
        }
        receipt["status"] = "complete"
        persist()
        guard()
    except BaseException as exc:
        receipt.update(status="stopped", error=repr(exc))
        persist()
        raise


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    run_policy(parser.parse_args().release, policy="retain")


if __name__ == "__main__":
    main()
