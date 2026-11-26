"""Matched raw and conventional cue-only reads on one materialized receiver."""

import numpy as np

from .cue_assist_common import (
    STRATA,
    array_hash,
    file_info,
    launch,
    load_shared,
    need,
    paired_scores,
    read_json,
    read_receiver,
    score_arm,
    write_json,
)

ARMS = ("raw_x", "raw_union", "kv_x", "kv_union")


def build_table(clean):
    """Pack sixteen categorical symbols in one 32-bit record; no payload or membership ID."""
    need(
        clean.shape == (16, 16, 4)
        and np.all((clean == 0) | (clean == 1))
        and np.all(clean.sum(2) == 1),
        "Clean acquisition interface",
    )
    shift = 2 * np.arange(16, dtype=np.uint32)
    packed = np.bitwise_or.reduce(clean.argmax(-1).astype(np.uint32) << shift[None, :], axis=1)
    need(
        packed.shape == (16,) and packed.nbytes == 64 and np.unique(packed).size == 16,
        "Packed cue store",
    )
    packed.flags.writeable = False
    return packed


def lookup(packed, cue):
    """Scan every acquired cue, returning only its tied-mean sensory reconstruction."""
    visible = cue.sum(-1) > 0
    shift = 2 * np.arange(16, dtype=np.uint32)
    symbols = ((packed[:, None] >> shift[None, :]) & 3).astype(np.uint8)
    seen = cue.argmax(-1).astype(np.uint8)
    distances = (symbols[:, visible] != seen[visible]).sum(-1)
    entries = symbols[distances == distances.min()]
    need(distances.min() == 0, "An ordinary observation has no compatible acquired record")
    # Include every minimum-distance record; its label cannot affect decoding.
    z = np.zeros((16, 4), dtype=np.float64)
    rows = np.arange(16)
    for record in entries:
        z[rows, record] += 1
    z /= len(entries)
    z[visible] = cue[visible]
    return z, {
        "rows_scanned": len(packed),
        "visible_coordinate_tests": int(len(packed) * visible.sum()),
        "minimizers": len(entries),
        "minimizer_records": entries.size // 16,
    }


def acquired_hashes(clean, decoder, x, h, table):
    return {
        name: array_hash(v)
        for name, v in (
            ("clean_codes", clean),
            ("decoder", decoder),
            ("x", x),
            ("h", h),
            ("lookup_table", table),
        )
    }


def lookup_bank(job, root):
    from time import monotonic, process_time

    wall, start = monotonic(), process_time()
    dest = job.bank(root)
    directory = job.shared / root
    phase = job.release["phase"]
    digest = job.release["shared_receipts"][root]
    obs = load_shared(
        directory, root, phase, ("acquisition.npz", "decoder.npy", "observations.npz"), digest
    )
    need(
        set(obs) == {"clean_codes", "decoder", "x", "h"}, "Ordinary read received undeclared fields"
    )
    clean, decoder, x, h = (obs[k] for k in ("clean_codes", "decoder", "x", "h"))
    need(x.shape == h.shape == (384, 16, 4), "Episode inventory")
    need(
        all(np.all((v == 0) | (v == 1)) for v in (x, h)) and not np.any(x * h),
        "Ordinary evidence values",
    )
    u = x + h
    job.take("builds")
    table = build_table(clean)
    before = acquired_hashes(clean, decoder, x, h, table)
    np.save(dest / "lookup-table.npy", table, allow_pickle=False)
    results = {}
    matching = {}
    costs = {}
    for arm in ARMS:
        cue = u if arm.endswith("union") else x
        completed = np.empty_like(cue)
        outputs = np.empty((384, 2, 16), dtype=np.float64)
        match = np.empty(384, dtype=np.int16) if arm.startswith("kv") else None
        scans = coordinates = returned = 0
        for i, row in enumerate(cue):
            if match is not None:
                job.take("lookup_scans")
                z, ops = lookup(table, row)
                scans += ops["rows_scanned"]
                coordinates += ops["visible_coordinate_tests"]
                returned += ops["minimizer_records"]
                match[i] = ops["minimizers"]
            else:
                z = row
            completed[i] = z
            job.take("receiver_calls")
            outputs[i] = read_receiver(decoder, z)
        results[f"{arm}_completion"] = completed
        results[f"{arm}_logits"] = outputs
        if match is not None:
            matching[arm] = match
        costs[arm] = {
            "physical_receiver_reads": 384,
            "labeled_context_outputs": 768,
            "scanned_records": scans,
            "visible_coordinate_tests": coordinates,
            "selected_records": returned,
            "dense_decoder_macs_per_physical_read": 64 * 32,
        }
    need(
        acquired_hashes(clean, decoder, x, h, table) == before,
        "Ordinary inference wrote stage state",
    )
    # The first access to ground truth follows sealing, so true identities cannot choose a cue.
    np.savez_compressed(dest / "arms.npz", **results)
    sealed = file_info(dest / "arms.npz")
    write_json(
        dest / "pre-score.json",
        {
            "sha256": sealed["sha256"],
            "shared_receipt_sha256": digest,
            "ordinary_input_fields": sorted(obs),
            "stage_hashes": before,
            "operations": costs,
        },
    )
    evaluator = load_shared(directory, root, phase, ("evaluator.npz", "clean_logits.npy"), digest)
    member, stratum, mask, twins, truth, ceiling = (
        evaluator[k]
        for k in ("member", "stratum", "mask", "twin_partner", "payloads", "clean_logits")
    )
    need(
        np.array_equal(mask, np.tile(np.arange(8), 48)) and np.array_equal(ceiling >= 0, truth > 0),
        "Evaluation mask order or clean response",
    )
    metrics = {}
    for arm in ARMS:
        v = results[f"{arm}_completion"]
        logits = results[f"{arm}_logits"]
        cue = u if arm.endswith("union") else x
        metrics[arm] = score_arm(clean, truth, member, stratum, v, logits, cue, twins)
        if arm in matching:
            ambiguous = stratum == 2 if arm == "kv_union" else stratum != 0
            need(
                np.array_equal(matching[arm], 1 + ambiguous.astype(int)),
                "Compatible entries differ from design",
            )
            clear = ~ambiguous
            need(
                np.array_equal(v[clear], clean[member[clear]])
                and np.array_equal(logits[clear], ceiling[member[clear]]),
                "Lookup missed clean receiver ceiling",
            )
            target_mix = 0.5 * (
                truth[member[ambiguous]].astype(np.float64) + truth[twins[member[ambiguous]]]
            )
            need(
                np.allclose(logits[ambiguous], target_mix, rtol=0, atol=1e-10),
                "Twin linear interpolation",
            )
    pairs = {}
    for a, b in (
        ("kv_union", "raw_union"),
        ("kv_union", "kv_x"),
        ("raw_union", "raw_x"),
        ("kv_x", "raw_x"),
    ):
        pairs[a + "_vs_" + b] = paired_scores(
            results[a + "_logits"], results[b + "_logits"], truth, member, stratum
        )
    results_path = dest / "scores.json"
    write_json(
        results_path,
        {
            "root": root,
            "phase": phase,
            "metrics": metrics,
            "paired": pairs,
            "costs": costs,
            "strata_order": STRATA,
            "array_hashes": {k: array_hash(v) for k, v in results.items()},
            "cached_clean_exact_per_context": [
                int(((ceiling[:, c] >= 0) == (truth[:, c] > 0)).all(-1).sum()) for c in range(2)
            ],
            "clean_anchor_physical_rereads": 0,
            "shared_receipt_sha256": digest,
            "shared_decoder_hash": before["decoder"],
            "stage1_persistent_bytes": table.nbytes,
            "reconstruction_value": "acquired key itself",
            "served_payloads_to_lookup": 0,
            "score_access_after_sealed_outputs": True,
            "no_write_hashes_after": acquired_hashes(clean, decoder, x, h, table),
            "shared_array_hashes": read_json(directory / "receipt.json")["array_hashes"],
        },
    )
    need(file_info(dest / "arms.npz") == sealed, "Scoring mutated sealed outputs")
    job.receipt["banks"][root].update(
        status="complete",
        builds=1,
        phase=phase,
        shared_root=root,
        cpu_seconds=process_time() - start,
        wall_seconds=monotonic() - wall,
        artifacts={p.name: file_info(p) for p in sorted(dest.iterdir()) if p.is_file()},
    )
    upstream = read_json(directory / "receipt.json")
    need(
        file_info(directory / "receipt.json")["sha256"] == digest
        and all(
            file_info(directory / name) == entry for name, entry in upstream["artifacts"].items()
        ),
        "Shared acquisition changed",
    )
    job.check()
    job.persist()


if __name__ == "__main__":
    launch("lookup", lookup_bank)
