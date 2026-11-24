"""SOAM-109's declared untrained algebra and evaluator-counterexample audit."""

import argparse
import hashlib
import json
import platform
import resource
import subprocess
import time
from functools import partial
from pathlib import Path


def main():
    start_wall = time.monotonic()
    import torch

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    root = Path(__file__).resolve().parents[1]
    document = root / "docs/GATED_ROUTING_PROTOCOL_DESIGN.md"
    block = document.read_text().split("<!-- routing-feasibility-config:start -->")[1]
    config = json.loads(block.split("```json")[1].split("```")[0])
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    dtype = torch.float64
    generator = torch.Generator().manual_seed(config["seed"])
    n, temperature = config["dimension"], config["temperature"]
    checks, samples = {}, []
    draws = hashlib.sha256()

    def record(name, passed, **values):
        checks[name] = {"passed": bool(passed), **values}

    def energy(state, w, v, s, r, b, beta):
        h, g = state[:n], state[n:]
        a = g * h
        phi = 0.5 * ((1 + h) * torch.log1p(h) + (1 - h) * torch.log1p(-h))
        psi = temperature * (g * torch.log(g) + (1 - g) * torch.log1p(-g))
        return (
            phi.sum() + psi.sum() - 0.5 * a @ w @ a - a @ (s + b) - 0.5 * g @ v @ g - (r + beta) @ g
        )

    def drives(state, w, v, s, r, b, beta):
        h, g = state[:n], state[n:]
        q = w @ (g * h) + s + b
        return g * q, v @ g + r + beta + h * q

    def field(state, w, v, s, r, b, beta, independent=False):
        u, gate_drive = drives(state, w, v, s, r, b, beta)
        if independent:
            gate_drive = v @ state[n:] + r + beta
        return torch.cat(
            (torch.tanh(u) - state[:n], torch.sigmoid(gate_drive / temperature) - state[n:])
        )

    for index in range(config["samples"]):
        h = torch.rand(n, generator=generator, dtype=dtype) - 0.5
        g = 0.6 * torch.rand(n, generator=generator, dtype=dtype) + 0.2
        matrices = [torch.randn((n, n), generator=generator, dtype=dtype) for _ in range(2)]
        w, v = [0.1 * (a + a.T) for a in matrices]
        s, r, b, beta = [0.2 * torch.randn(n, generator=generator, dtype=dtype) for _ in range(4)]
        state = torch.cat((h, g))
        for tensor in (state, w, v, s, r, b, beta):
            draws.update(tensor.numpy().tobytes())
        objective = partial(energy, w=w, v=v, s=s, r=r, b=b, beta=beta)
        velocity = partial(field, w=w, v=v, s=s, r=r, b=b, beta=beta)
        u, gate_drive = drives(state, w, v, s, r, b, beta)
        manual = torch.cat((torch.atanh(h) - u, temperature * torch.logit(g) - gate_drive))
        automatic = torch.autograd.functional.jacobian(objective, state)
        epsilon = config["finite_difference_epsilon"]
        finite = torch.stack(
            [
                (objective(state + epsilon * axis) - objective(state - epsilon * axis))
                / (2 * epsilon)
                for axis in torch.eye(2 * n, dtype=dtype)
            ]
        )
        inward = []
        for coordinate in range(2 * n):
            for bound, direction in ((-1.0 if coordinate < n else 0.0, 1), (1.0, -1)):
                boundary = state.clone()
                boundary[coordinate] = bound
                inward.append(float(direction * velocity(boundary)[coordinate]))
        samples.append(
            {
                "index": index,
                "autograd_error": float((manual - automatic).abs().max()),
                "finite_difference_error": float((manual - finite).abs().max()),
                "energy_rate": float(manual @ velocity(state)),
                "minimum_inward_velocity": min(inward),
            }
        )
    record(
        "energy_derivatives",
        all(
            max(s["autograd_error"], s["finite_difference_error"]) < config["tolerance"]
            for s in samples
        ),
    )
    record(
        "continuous_dissipation_and_bounds",
        all(s["energy_rate"] <= 0 and s["minimum_inward_velocity"] >= 0 for s in samples),
    )

    w = torch.zeros((n, n), dtype=dtype)
    v = torch.tensor([[0, 0.8, 0], [0.8, 0, 0.8], [0, 0.8, 0]], dtype=dtype)
    s = torch.tensor([1.0, 0.0, 1.0], dtype=dtype)
    r = b = torch.zeros(n, dtype=dtype)
    beta = torch.full((n,), -2.0, dtype=dtype)
    initial = torch.cat((torch.zeros(n, dtype=dtype), torch.full((n,), 0.2, dtype=dtype)))

    def trajectory(changed=False, independent=False, factual=None):
        state = initial.clone()
        if changed:
            state[0] = 0.5
        trace = [state.clone()]
        for k in range(config["steps"]):
            state = state + config["step"] * field(state, w, v, s, r, b, beta, independent)
            if factual is not None:
                state[n + 1] = factual[k + 1][n + 1]
            trace.append(state.clone())
        return torch.stack(trace)

    factual = trajectory()
    changed = trajectory(changed=True)
    restored = trajectory(changed=True, factual=factual)
    independent = trajectory(independent=True)
    independent_changed = trajectory(changed=True, independent=True)
    difference = changed[:, n:] - factual[:, n:]
    record(
        "indirect_content_recruitment",
        difference[1, 0] > 0
        and difference[1, 1] == 0
        and difference[1, 2] == 0
        and difference[2, 1] > 0
        and difference[2, 2] == 0
        and difference[3, 2] > 0,
        gate_differences=difference.tolist(),
    )
    record(
        "intermediate_restoration",
        torch.equal(restored[:, n + 2], factual[:, n + 2]),
        maximum_recipient_difference=float((restored[:, n + 2] - factual[:, n + 2]).abs().max()),
    )
    record("content_independent_null", torch.equal(independent[:, n:], independent_changed[:, n:]))
    # W=0 makes local drive sensitivity exactly g; velocity also includes tanh gain.
    derivative = torch.autograd.functional.jacobian(
        lambda local_s: drives(changed[3], w, v, local_s, r, b, beta)[0], s
    )
    record(
        "sensory_drive_sensitivity",
        torch.allclose(derivative, torch.diag(changed[3, n:]), atol=1e-12, rtol=0),
    )

    chain_matrix = torch.tensor([[0.5, 0, 0], [0.8, 0.5, 0], [0, 0.8, 0.5]], dtype=dtype)
    chain = [torch.tensor([0.5, 0.0, 0.0], dtype=dtype)]
    chain_restored = [chain[0].clone()]
    for _ in range(config["steps"]):
        chain.append(chain_matrix @ chain[-1])
        step = chain_matrix @ chain_restored[-1]
        step[1] = 0
        chain_restored.append(step)
    chain, chain_restored = torch.stack(chain), torch.stack(chain_restored)
    record(
        "mediation_only_false_positive",
        chain[2, 2] > 0
        and torch.equal(chain_restored[:, 2], torch.zeros(config["steps"] + 1, dtype=dtype)),
        meaning="Expected counterexample: ordinary recurrence passes the mediation-only criterion.",
    )

    sources = {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__).resolve(), document)
    }
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    cpu_seconds, wall_seconds = time.process_time(), time.monotonic() - start_wall
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_bytes = int(rss if platform.system() == "Darwin" else rss * 1024)
    record(
        "resources",
        cpu_seconds <= config["cpu_seconds"]
        and wall_seconds <= config["wall_seconds"]
        and rss_bytes <= config["rss_bytes"],
    )
    failures = [name for name, value in checks.items() if not value["passed"]]
    payload = {
        "status": "fail" if failures else "pass",
        "config": config,
        "checks": checks,
        "failures": failures,
        "samples": samples,
        "trajectories": {
            "factual": factual.tolist(),
            "changed": changed.tolist(),
            "restored": restored.tolist(),
            "independent": independent.tolist(),
            "independent_changed": independent_changed.tolist(),
            "ordinary_chain": chain.tolist(),
            "ordinary_chain_restored": chain_restored.tolist(),
        },
        "provenance": {
            "source_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(),
            "working_tree_clean": not bool(
                subprocess.check_output(
                    ["git", "status", "--porcelain"], cwd=root, text=True
                ).strip()
            ),
            "source_hashes": sources,
            "config_sha256": config_hash,
            "source_fingerprint": hashlib.sha256(
                json.dumps({"sources": sources, "config": config_hash}, sort_keys=True).encode()
            ).hexdigest(),
            "draws_sha256": draws.hexdigest(),
            "python": platform.python_version(),
            "torch": torch.__version__,
            "platform": platform.platform(),
            "dtype": str(dtype),
            "device": "cpu",
            "threads": 1,
            "deterministic": True,
        },
        "resources": {
            "cpu_seconds": cpu_seconds,
            "wall_seconds": wall_seconds,
            "peak_rss_bytes": rss_bytes,
            "timing_scope": "CPU includes imports; wall starts in main before Torch import",
        },
        "exposure": {
            "algebra_samples": config["samples"],
            "supplied_gate_trajectories": 5,
            "supplied_ordinary_trajectories": 2,
            "steps_per_trajectory": config["steps"],
            "state_scalars_per_gate_fixture": 2 * n,
            "matrix_scalars_per_gate_fixture": 2 * n * n,
            "bias_drive_scalars_per_gate_fixture": 4 * n,
            "optimizer_updates": 0,
            "train_records": 0,
            "development_records": 0,
            "confirmation_records": 0,
            "learned_models": 0,
            "attempt": 1,
        },
    }
    encoded = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if len(encoded.encode()) > config["artifact_bytes"]:
        raise RuntimeError("Artifact allocation exceeded")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(encoded)
    print(
        json.dumps(
            {
                "status": payload["status"],
                "checks": len(checks),
                "failures": failures,
                **payload["resources"],
                "artifact_bytes": len(encoded.encode()),
            }
        )
    )
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
