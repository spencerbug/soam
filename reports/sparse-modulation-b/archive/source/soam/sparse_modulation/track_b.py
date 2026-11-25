"""Sparse recurrence on competitively allocated content coordinates."""

import argparse
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .compiler_b import CODES, RESERVOIR, WIDTH, b_maps, code_ids, load_table, prepare_allocation

NAMES = ("B-competitive", "B-local", "B-permuted", "B-route-ff")


class SparseB(nn.Module):
    def __init__(self, name, root, load, config, table):
        super().__init__()
        from .common import seed

        if name not in NAMES:
            raise ValueError(name)
        self.name = name
        self.is_feedforward = name == "B-route-ff"
        p, f, q = b_maps(config)
        self.register_buffer("f", f)
        if self.is_feedforward:
            self.register_buffer("q", q)
        else:
            self.register_buffer("p", p)
        if name == "B-permuted":
            perm = np.random.default_rng(
                seed(root, load, "B", "assignment-permutation")
            ).permutation(RESERVOIR)
            table = torch.from_numpy(np.sort(perm[table.numpy()], axis=1))
        self.register_buffer("table", table.clone())
        family = "B-feedforward" if self.is_feedforward else "B-recurrent"

        def weight(key, shape, sd):
            gen = torch.Generator().manual_seed(seed(root, load, family, key, "initialization"))
            return nn.Parameter(torch.randn(shape, dtype=torch.float64, generator=gen) * sd)

        if self.is_feedforward:
            self.e = weight("e", (RESERVOIR, 16), 1 / math.sqrt(16))
        else:
            self.w = weight("w", (RESERVOIR, RESERVOIR), 0.5 / math.sqrt(WIDTH))
            self.u = weight("u", (4, RESERVOIR), 0.5 / math.sqrt(WIDTH))
            self.bu = nn.Parameter(torch.zeros(4, dtype=torch.float64))
        self.v = weight("v", (RESERVOIR, 4), 0.5 / math.sqrt(4))
        self.bh = nn.Parameter(torch.zeros(RESERVOIR, dtype=torch.float64))
        self.o = weight("o", (16, RESERVOIR), 1 / math.sqrt(WIDTH))
        self.by = nn.Parameter(torch.zeros(16, dtype=torch.float64))

    def forward(
        self,
        x,
        *,
        diagnostics=False,
        intervention=None,
        route_override=None,
        training_draws=None,
        steps=12,
    ):
        if intervention not in (None, "code_only", "controller_input_only", "code_shift"):
            raise ValueError(f"Unknown B intervention: {intervention}")
        if steps < 1:
            raise ValueError("B requires at least one update")
        # Gain 4 cancels the 1/sqrt(16) input normalization for this frozen task.
        z = x @ self.f.T
        code = code_ids(z)
        lookup = (code + 1) % CODES if intervention == "code_shift" else code
        routes = self.table[lookup] if route_override is None else route_override
        if route_override is not None:
            if routes.shape != (len(x), WIDTH) or routes.dtype != torch.int64:
                raise ValueError("Incorrect route override")
            if (
                routes.min() < 0
                or routes.max() >= RESERVOIR
                or torch.any(torch.diff(torch.sort(routes).values, dim=1) == 0)
            ):
                raise ValueError("Invalid or duplicated content index")
        if intervention == "code_only":
            z = torch.where(z >= 0, 1.0, -1.0).to(x.dtype)
        controller = torch.tanh(z)
        no_content = intervention in ("code_only", "controller_input_only")
        v = self.v[routes]
        readout = self.o.T[routes].transpose(1, 2)
        bias = self.bh[routes]
        nz_h, nz_u = [], []
        if self.is_feedforward:
            drive = (
                x.new_zeros((len(x), WIDTH))
                if no_content
                else (self.e[routes] @ (x @ self.q.T).unsqueeze(2)).squeeze(2)
            )
            h = torch.tanh(drive + (v @ controller.unsqueeze(2)).squeeze(2) + bias)
            if diagnostics:
                nz_h.append((h != 0).sum(1))
                nz_u.append((controller != 0).sum(1))
        else:
            h = x.new_zeros((len(x), WIDTH))
            drive = h if no_content else (self.p[routes] @ x.unsqueeze(2)).squeeze(2)
            w = self.w[routes.unsqueeze(2), routes.unsqueeze(1)]
            u = self.u.T[routes].transpose(1, 2)
            for _ in range(steps):
                next_u = 0.5 * controller + 0.5 * torch.tanh(
                    z + (u @ h.unsqueeze(2)).squeeze(2) + self.bu
                )
                next_h = 0.5 * h + 0.5 * torch.tanh(
                    drive
                    + (w @ h.unsqueeze(2)).squeeze(2)
                    + (v @ controller.unsqueeze(2)).squeeze(2)
                    + bias
                )
                h, controller = next_h, next_u
                if diagnostics:
                    nz_h.append((h != 0).sum(1))
                    nz_u.append((controller != 0).sum(1))
        logits = (readout @ h.unsqueeze(2)).squeeze(2) + self.by
        extra = {"routes": routes, "codes": code}
        if diagnostics:
            content_nonzero, controller_nonzero = torch.stack(nz_h, dim=1), torch.stack(nz_u, dim=1)
            extra.update(
                content_active=torch.full_like(content_nonzero, WIDTH),
                controller_active=torch.full_like(controller_nonzero, 4),
                content_nonzero=content_nonzero,
                controller_nonzero=controller_nonzero,
            )
        return logits, extra

    def resources(self):
        params = sum(p.numel() for p in self.parameters())
        tensor_bytes = {name: t.numel() * t.element_size() for name, t in self.state_dict().items()}
        persistent = sum(tensor_bytes.values())
        # Logical fixed-query scope. The active route and address code are counted separately;
        # the gathered matrices dominate workspace. Runtime/autograd/system overhead is in RSS.
        transient_index_bytes = 8 * (WIDTH + 1)
        state_scalars = 0 if self.is_feedforward else WIDTH + 4
        state_bytes = state_scalars * 8
        # Upper allowance for simultaneous gathered operators, address/indices, temporary
        # activations and the decoder. No full-size W expansion in the single-query forward.
        gathered = (
            WIDTH * 16 + WIDTH * 4 + WIDTH * 16 + WIDTH
            if self.is_feedforward
            else WIDTH * 16 + WIDTH * WIDTH + 2 * WIDTH * 4 + WIDTH * 16 + WIDTH
        )
        workspace = 8 * (gathered + 32 * (WIDTH + 4) + 4 * 16) + transient_index_bytes
        base = (
            4 * 16 + 16 * 16 + WIDTH * 16 + WIDTH * 4 + 16 * WIDTH
            if self.is_feedforward
            else 4 * 16 + WIDTH * 16 + 12 * (WIDTH * WIDTH + 2 * WIDTH * 4) + 16 * WIDTH
        )
        return {
            "trainable_parameters": params,
            "persistent_bytes": persistent,
            "persistent_tensor_bytes": tensor_bytes,
            "retained_state_scalars": state_scalars,
            "state_bytes": state_bytes,
            "single_query_workspace_upper_bytes": workspace,
            "deployment_bytes": persistent + state_bytes + workspace,
            "base_forward_macs_per_query": base,
            "adam_moments_and_gradient_bytes": 24 * params,
            "active_content_budget": 16,
            "active_controller_budget": 4,
            "reservoir_content_size": 64,
            "physical_content_plus_controller_neurons": 68,
            "output_coordinates": 16,
            "fixed_code_neurons": 4,
            "routing_table_bytes": tensor_bytes["table"],
            "transient_code_and_selected_ids_bytes": transient_index_bytes,
            "single_query_gathered_operator_elements": gathered,
            "controller_to_content_mac_per_step": WIDTH * 4,
            "content_to_controller_mac_per_step": 0 if self.is_feedforward else WIDTH * 4,
            "content_recurrence_mac_per_step": 0 if self.is_feedforward else WIDTH * WIDTH,
            "projection_note": "Base MAC estimate excludes nonlinear, scalar and gather costs; store/optimizer/compiler overhead included separately.",
        }


def build_model(name, root, load, config, allocation_dir):
    p, f, _ = b_maps(config)
    method = "local" if name == "B-local" else "competitive"
    table = load_table(allocation_dir, root, load, method, config, p, f)
    return SparseB(name, root, load, config, table)


def main():
    from .common import run

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[2] / "reports/sparse-modulation-b/manifest-v1.json"
    run("B", args.phase, args.output, manifest, build_model, prepare_allocation)


if __name__ == "__main__":
    main()
