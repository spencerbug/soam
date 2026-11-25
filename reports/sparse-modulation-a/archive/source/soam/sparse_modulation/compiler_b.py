"""Training-only allocation for the sparse B models. No fitting on model construction."""

import hashlib
import heapq
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

CODES, RESERVOIR, WIDTH, DEGREE = 16, 64, 16, 4
METHODS = ("competitive", "local")


def tensor_digest(tensor):
    return hashlib.sha256(tensor.detach().contiguous().cpu().numpy().tobytes()).hexdigest()


def code_ids(z):
    positive = z >= 0
    return (
        positive[:, 0].long()
        + 2 * positive[:, 1].long()
        + 4 * positive[:, 2].long()
        + 8 * positive[:, 3].long()
    )


@dataclass
class Edge:
    target: int
    reverse: int
    capacity: int
    cost: int


def quota_table(scores, width, degree, check):
    """Solve fixed integer row/column cardinalities by successive shortest augmenting paths."""
    codes, neurons = scores.shape
    if scores.dtype != np.int64 or not (0 < width <= neurons and 0 < degree <= codes):
        raise ValueError("Invalid integer scores or membership degrees")
    if codes * width != neurons * degree:
        raise ValueError("Incompatible row and column totals")

    first_code, first_neuron = 1, codes + 1
    source, sink = 0, first_neuron + neurons
    graph = [[] for _ in range(sink + 1)]

    def add(start, end, capacity, cost):
        index = len(graph[start])
        graph[start].append(Edge(end, len(graph[end]), capacity, cost))
        graph[end].append(Edge(start, index, 0, -cost))
        return index

    for c in range(codes):
        add(source, first_code + c, width, 0)
    highest = int(scores.max())
    edges = []
    for c in range(codes):
        edges.append(
            [
                add(first_code + c, first_neuron + n, 1, highest - int(scores[c, n]))
                for n in range(neurons)
            ]
        )
    for n in range(neurons):
        add(first_neuron + n, sink, degree, 0)

    potentials = [0] * len(graph)
    relaxations = 0
    for _ in range(codes * width):
        check()
        distances, prev = [None] * len(graph), [None] * len(graph)
        distances[source] = 0
        frontier = [(0, source)]
        while frontier:
            distance, u = heapq.heappop(frontier)
            if distance != distances[u]:
                continue
            for at, edge in enumerate(graph[u]):
                if not edge.capacity:
                    continue
                relaxations += 1
                v = edge.target
                reduced = edge.cost + potentials[u] - potentials[v]
                if reduced < 0:
                    raise RuntimeError("Negative residual reduced cost before augmentation")
                candidate = distance + reduced
                if distances[v] is None or candidate < distances[v]:
                    distances[v], prev[v] = candidate, (u, at)
                    heapq.heappush(frontier, (candidate, v))
        if prev[sink] is None:
            raise RuntimeError("Membership allocation is infeasible")
        for u, d in enumerate(distances):
            if d is not None:
                potentials[u] += d
        v = sink
        while v != source:
            u, at = prev[v]
            edge = graph[u][at]
            edge.capacity -= 1
            graph[v][edge.reverse].capacity += 1
            v = u

    table = np.array(
        [
            [n for n, at in enumerate(row) if graph[first_code + c][at].capacity == 0]
            for c, row in enumerate(edges)
        ],
        dtype=np.int64,
    )
    if table.shape != (codes, width) or not np.all(
        np.bincount(table.ravel(), minlength=neurons) == degree
    ):
        raise RuntimeError("Incorrect allocation row/column cardinalities")
    minimum_reduced = min(
        e.cost + potentials[u] - potentials[e.target]
        for u, row in enumerate(graph)
        for e in row
        if e.capacity
    )
    if minimum_reduced < 0:
        raise RuntimeError("Allocation optimality certificate failed")
    return table, {
        "augmentations": codes * width,
        "residual_edge_visits": relaxations,
        "minimum_residual_reduced_cost": minimum_reduced,
        "node_potentials": potentials,
        "graph_nodes": len(graph),
        "directed_forward_and_reverse_edges": sum(map(len, graph)),
    }


def local_table(scores, width=WIDTH):
    # Stable sort retains the ascending neuron index on ties; representation is sorted by ID.
    return np.sort(np.argsort(-scores, axis=1, kind="stable")[:, :width], axis=1)


def b_maps(config):
    from .common import fixed_map

    return (
        fixed_map("P64", config),
        fixed_map("B-F16", config)[:4].clone(),
        fixed_map("Q16", config),
    )


@torch.no_grad()
def prepare_allocation(job, bank, train, config, dest, check):
    """One enumerated fit from the fixed training split. Persist a verified table and its receipt."""
    method, root, load = job["method"], job["root"], job["load"]
    if method not in METHODS or len(bank) != load:
        raise ValueError("Unknown compiler job")
    dest = Path(dest)
    # The common runner creates each unique inventoried trial directory and preserves failures.
    if any((dest / f).exists() for f in ("table.npy", "scores.npz", "certificate.json")):
        raise FileExistsError("Refusing to replace an existing allocation")
    p, f, _ = b_maps(config)
    x, y, ids = train["x"], train["y"], train["identity"]
    if x.shape != (33 * load, 16) or not torch.equal(y, bank[ids]):
        raise ValueError("Wrong B compiler training inventory")
    if not torch.equal(torch.bincount(ids, minlength=load), torch.full((load,), 33)):
        raise ValueError("Compiler requires exactly 33 records per target")
    check()
    codes = code_ids(x @ f.T)
    p_unit = p / torch.linalg.vector_norm(p, dim=1, keepdim=True)
    clean_drive = (y @ p_unit.T).square()
    distortion = ((y - x) @ p_unit.T).square()
    scores = []
    counts = torch.bincount(codes, minlength=CODES)
    pooled = clean_drive.mean(0) / (0.01 + distortion.mean(0))
    for c in range(CODES):
        chosen = codes == c
        scores.append(
            clean_drive[chosen].mean(0) / (0.01 + distortion[chosen].mean(0))
            if counts[c]
            else pooled
        )
    by_code = torch.stack(scores)
    if not torch.isfinite(by_code).all() or by_code.min() < 0 or by_code.max() > 1600 + 1e-9:
        raise RuntimeError("Invalid feature suitability")
    integer_scores = torch.round(1_000_000 * by_code).to(torch.int64).numpy()
    if method == "competitive":
        table, solver = quota_table(integer_scores, WIDTH, DEGREE, check)
    else:
        table, solver = local_table(integer_scores), {"sort_rows": CODES}
    check()
    np.save(dest / "table.npy", table, allow_pickle=False)
    np.savez_compressed(
        dest / "scores.npz",
        scores=by_code.numpy(),
        quantized=integer_scores,
        training_codes=codes.numpy(),
        code_counts=counts.numpy(),
    )
    certificate = {
        "version": "sparse-b-compiler-v1",
        "method": method,
        "root": root,
        "load": load,
        "projection_seed": config["projection_seed"],
        "content_projection_sha256": tensor_digest(p),
        "selector_projection_sha256": tensor_digest(f),
        "bank_sha256": tensor_digest(bank),
        "training_cues_sha256": tensor_digest(x),
        "training_targets_sha256": tensor_digest(y),
        "training_mask_ids_sha256": tensor_digest(train["mask_ids"]),
        "training_identities_sha256": tensor_digest(ids),
        "compiler_source_sha256": compiler_source_digest(),
        "table_sha256": hashlib.sha256(table.tobytes()).hexdigest(),
        "table_npy_sha256": hashlib.sha256((dest / "table.npy").read_bytes()).hexdigest(),
        "scores_npz_sha256": hashlib.sha256((dest / "scores.npz").read_bytes()).hexdigest(),
        "quantized_score_sha256": hashlib.sha256(integer_scores.tobytes()).hexdigest(),
        "quantized_objective": int(integer_scores[np.arange(CODES)[:, None], table].sum()),
        "code_counts": counts.tolist(),
        "column_counts": np.bincount(table.ravel(), minlength=RESERVOIR).tolist(),
        "row_suitability_tie_counts": [
            int(RESERVOIR - len(np.unique(row))) for row in integer_scores
        ],
        "compiler_records": len(x),
        "distinct_complete_targets": load,
        "clean_records": int((train["mask_ids"] == -1).sum()),
        "precomputed_score_bytes": by_code.numel() * 8 + integer_scores.nbytes,
        "offline_dense_drive_tensor_bytes": (clean_drive.numel() + distortion.numel()) * 8,
        "raw_projection_macs": len(x) * (2 * RESERVOIR * 16 + 4 * 16),
        "table_bytes": table.nbytes,
        "solver": solver,
    }
    (dest / "certificate.json").write_text(
        json.dumps(certificate, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    return certificate


def compiler_source_digest():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def verify_allocation_scope(directory, bank, train):
    """Compare the cached compiler's actual observed tensors to the current fit's input split."""
    certificate = json.loads((Path(directory) / "certificate.json").read_text())
    required = {
        "bank_sha256": tensor_digest(bank),
        "training_cues_sha256": tensor_digest(train["x"]),
        "training_targets_sha256": tensor_digest(train["y"]),
        "training_mask_ids_sha256": tensor_digest(train["mask_ids"]),
        "training_identities_sha256": tensor_digest(train["identity"]),
        "compiler_source_sha256": compiler_source_digest(),
    }
    if any(certificate.get(k) != v for k, v in required.items()):
        raise ValueError("Compiler corpus/source receipt differs from intended fit")
    return required


def load_table(directory, root, load, method, config, p, f):
    if directory is None:
        raise ValueError("A frozen compiler cache is required")
    directory = Path(directory)
    cert = json.loads((directory / "certificate.json").read_text())
    expected = {
        "version": "sparse-b-compiler-v1",
        "method": method,
        "root": root,
        "load": load,
        "projection_seed": config["projection_seed"],
        "compiler_source_sha256": compiler_source_digest(),
        "content_projection_sha256": tensor_digest(p),
        "selector_projection_sha256": tensor_digest(f),
    }
    if any(cert.get(k) != v for k, v in expected.items()):
        raise ValueError("Allocation identity does not match the requested model")
    path = directory / "table.npy"
    if hashlib.sha256(path.read_bytes()).hexdigest() != cert["table_npy_sha256"]:
        raise ValueError("Allocation file digest mismatch")
    table = np.load(path, allow_pickle=False)
    if (
        table.dtype != np.int64
        or table.shape != (CODES, WIDTH)
        or not np.all(np.diff(table, axis=1) > 0)
    ):
        raise ValueError("Invalid stored membership table")
    if (
        table.min() < 0
        or table.max() >= RESERVOIR
        or hashlib.sha256(table.tobytes()).hexdigest() != cert["table_sha256"]
    ):
        raise ValueError("Invalid membership IDs/digest")
    if method == "competitive" and not np.all(
        np.bincount(table.ravel(), minlength=RESERVOIR) == DEGREE
    ):
        raise ValueError("Competitive allocation violates its column quota")
    return torch.from_numpy(table.copy())
