"""Released constructed reference algebra and fixed fixture-root corpus. No acquired stores."""

import hashlib
from itertools import product

import numpy as np
import pytest
import torch

from soam.associative_information.data import array_digest, make_bank, records, score_payload, seed
from soam.associative_information.sdm import (
    caps,
    coin,
    distance,
    explicit_read,
    packed,
    qualified,
    read_votes,
    selected_rows,
    signs,
    threshold,
    tie_average,
    weights,
)

FIXTURE = 251125191


def test_digest_and_seed_canonical_bytes():
    a = np.array([[-3, 0, 5]], dtype=">i8")
    want = hashlib.sha256(
        b"soam-info-array-v1\0<i8\x001,3\0" + a.astype("<i8").tobytes()
    ).hexdigest()
    assert array_digest(a) == want and array_digest(torch.tensor([[-3, 0, 5]])) == want
    assert array_digest(a.ravel()) != want and array_digest(a.astype(float)) != want
    hashed = hashlib.sha256(b"soam-info-v1/251125191/payloads").digest()
    assert seed(FIXTURE, "payloads") == int.from_bytes(hashed[:8], "little") % 2**63


def test_fixture_bank_prefix_and_disjoint_record_sets():
    keys, payloads = make_bank(FIXTURE)
    assert keys.shape == payloads.shape == (32, 16)
    assert (torch.pdist(keys, p=0) >= 6).all()
    expected = (
        2 * np.random.default_rng(seed(FIXTURE, "payloads")).integers(0, 2, size=(32, 16)) - 1
    )
    assert np.array_equal(payloads.numpy(), expected)
    small = {
        s: records(keys[:2], payloads[:2], FIXTURE, s)
        for s in ("clean", "train", "validation", "screen")
    }
    larger = records(keys[:3], payloads[:3], FIXTURE, "screen")
    assert all(torch.equal(larger[k][:128], v) for k, v in small["screen"].items())
    for t in range(2):
        domains = []
        for split in ("train", "validation", "screen"):
            a = small[split]
            sel = a["identity"] == t
            assert torch.equal(a["y"][sel], payloads[t].expand(sel.sum(), 16))
            domains.append(set(a["mask_ids"][sel].tolist()))
        assert not (domains[0] & domains[1] or domains[0] & domains[2] or domains[1] & domains[2])
    assert torch.equal(small["clean"]["x"], keys[:2])
    assert (small["screen"]["x"].eq(0).sum(1) == 4).all()


def test_packed_radius_boundary_and_positive_negative_counter_votes():
    x = np.ones(16)
    locations = np.ones((3, 16))
    locations[1, :3] = -1
    locations[2, :4] = -1
    a = packed(locations)
    assert np.array_equal(signs(a, 16), locations)
    assert distance(a, packed(x), packed(x != 0)).tolist() == [0, 3, 4]
    w = weights(a, x, 3)
    counters = np.array([[1.0, -1.0], [2.0, -3.0], [10.0, 10.0]])
    assert w.tolist() == [1, 1, 0] and read_votes(counters, w).tolist() == [3.0, -4.0]


def test_erasure_weighted_sums_equal_sixteen_literal_completions_on_fixed_counters():
    x = np.ones(16)
    x[[0, 2, 8, 12]] = 0
    loc = np.tile(np.ones(16), (5, 1))
    for k in range(5):
        loc[k, [1, 3, 4, 5][:k]] = -1
    c = np.array([[-2, 1], [1, -2], [3, 3], [4, -1], [3, -2]], dtype=np.float64)
    a = packed(loc)
    w = weights(a, x, 3)
    assert w.tolist() == [15, 11, 5, 1, 0]
    raw = np.zeros(2)
    for bits in product((-1.0, 1.0), repeat=4):
        full = x.copy()
        full[x == 0] = bits
        raw += c[(loc != full).sum(1) <= 3].sum(0)
    assert np.array_equal(read_votes(c, w), raw)
    assert np.array_equal(read_votes(c, np.zeros(5, dtype=np.uint8)), [0.0, 0.0])


def test_paired_fair_ties_expected_exact_word_and_native_reuse():
    v = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, -1.0]])
    y = np.ones_like(v)
    y[0, 1] = -1
    h, e = tie_average(v, y)
    assert h.tolist() == [0.25, 0.0] and e.tolist() == [1.0, 1.5]
    c = coin(FIXTURE, 0, -1, 3, True)
    assert np.array_equal(c, coin(FIXTURE, 0, -1, 3, True))
    assert np.array_equal(threshold(v[0], c), [c[0], -1.0, c[2]])


def test_direct_record_scan_unique_and_ambiguous_without_building_a_store():
    # Explicit literal installed pair bytes. This test never acquires a key/payload.
    k = np.array([[255, 255], [0, 0]], dtype=np.uint8)
    v = np.array([[85, 170], [170, 85]], dtype=np.uint8)
    x = np.ones(16)
    x[:4] = 0
    assert np.array_equal(explicit_read(k, v, x), signs(v[0], 16))
    with pytest.raises(RuntimeError, match="found 2"):
        explicit_read(k, v, np.zeros(16))
    with pytest.raises(RuntimeError, match="found 0"):
        explicit_read(k, v, np.array([1, -1] * 8))


def test_payload_collisions_and_integer_margins():
    ids = np.array([0, 0, 1, 1])
    truth = np.ones((4, 16))
    pred = truth.copy()
    pred[0, 0] = -1
    stats = score_payload(pred, truth, ids)
    assert stats["per_key_exact_hits"] == [1, 2] and stats["bit_errors"] == 1
    clean = {"exact_hits": 16, "queries": 16}
    screen = {
        "exact_hits": 973,
        "queries": 1024,
        "bit_errors": 163,
        "per_key_exact_hits": [58] * 16,
    }
    assert qualified(clean, screen)
    for k, v in (
        ("exact_hits", 972),
        ("bit_errors", 164),
        ("per_key_exact_hits", [57] + [64] * 15),
    ):
        assert not qualified(clean, {**screen, k: v})


def test_exclusive_finite_trial_inventory_without_any_acquisition():
    rows = [r for phase in ("fixture", "native", "bridge") for r in selected_rows(phase)]
    assert len({r["id"] for r in rows}) == 32
    values = [caps(r) for r in rows]
    assert sum(x["ordinary_outputs"] for x in values) == 31822
    assert sum(x["pair_writes"] for x in values) == 1102
    assert sum(x["cyclic_scored"] for x in values) == 29120
    assert sum(x["native_audits"] for x in values) == 7
