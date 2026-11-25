"""Frozen GCAP-D1 candidates; no parameter writes in inference."""

import hashlib
import math

import torch
from torch import nn

from .data import DTYPE, projections, seed


def fingerprint(model):
    digest = hashlib.sha256()
    for key, value in sorted(model.state_dict().items()):
        digest.update(key.encode())
        digest.update(value.detach().cpu().numpy().tobytes())
    return digest.hexdigest()


class Memory(nn.Module):
    def __init__(self, name, n, root, config):
        super().__init__()
        self.name, self.n, self.config = name, n, config
        self.d = config["dimension"]
        self.width = 2 * n if name == "RNN2" else n
        ph, pg = projections(n, config)
        self.register_buffer("ph", ph)
        self.register_buffer("pg", pg)
        family = "paired" if name in ("GATE", "MOD", "FLAT") else name
        gen = torch.Generator().manual_seed(seed(root, n, family, "initialization"))

        def weight(*shape, scale):
            return nn.Parameter(scale * torch.randn(shape, generator=gen, dtype=DTYPE))

        if name in ("GATE", "MOD", "FLAT"):
            self.register_buffer("indices", torch.triu_indices(n, n, offset=1))
            self.w = weight(n * (n - 1) // 2, scale=0.5 / math.sqrt(n))
            self.v = weight(n * (n - 1) // 2, scale=0.5 / math.sqrt(n))
            self.b = nn.Parameter(torch.zeros(n, dtype=DTYPE))
            self.beta = nn.Parameter(torch.full((n,), -1.0, dtype=DTYPE))
        elif name in ("RNN", "RNN2"):
            self.w = weight(self.width, self.width, scale=0.5 / math.sqrt(self.width))
            self.b = nn.Parameter(torch.zeros(self.width, dtype=DTYPE))
        elif name == "FF":
            budget = (2 * n) ** 2 + (self.d + 1) * 2 * n + self.d
            width = 1
            while (2 * n + self.d + 2) * (width + 1) + (width + 1) ** 2 + self.d <= budget:
                width += 1
            self.width = width
            self.w1 = weight(width, 2 * n, scale=0.5 / math.sqrt(2 * n))
            self.w2 = weight(width, width, scale=0.5 / math.sqrt(width))
            self.b1 = nn.Parameter(torch.zeros(width, dtype=DTYPE))
            self.b2 = nn.Parameter(torch.zeros(width, dtype=DTYPE))
        else:
            raise ValueError(name)
        self.readout = weight(self.d, self.width, scale=1 / math.sqrt(self.width))
        self.output_bias = nn.Parameter(torch.zeros(self.d, dtype=DTYPE))

    def matrices(self):
        matrices = []
        for entries in (self.w, self.v):
            matrix = entries.new_zeros((self.n, self.n))
            matrix[self.indices[0], self.indices[1]] = entries
            matrices.append(matrix + matrix.T)
        return matrices

    def energy(self, h, g, s, r, w, v):
        a = h * g
        phi = 0.5 * (torch.xlogy(1 + h, 1 + h) + torch.xlogy(1 - h, 1 - h))
        psi = self.config["temperature"] * (torch.xlogy(g, g) + torch.xlogy(1 - g, 1 - g))
        return (
            phi
            + psi
            - 0.5 * a * (a @ w.T)
            - a * (s + self.b)
            - 0.5 * g * (g @ v.T)
            - (r + self.beta) * g
        ).sum(-1)

    def forward(self, x, *, initial=None, steps=None, intervention=None, diagnostics=False):
        kmax = self.config["settling_steps"] if steps is None else steps
        s = self.config["input_gain"] * (x / math.sqrt(self.d)) @ self.ph.T
        r = self.config["input_gain"] * (x / math.sqrt(self.d)) @ self.pg.T
        trace, energy_evaluations = [], 0
        if self.name == "FF":
            h = torch.tanh(torch.cat((s, r), dim=-1) @ self.w1.T + self.b1)
            h = torch.tanh(h @ self.w2.T + self.b2)
            return self.read(h), None, {"energy": [], "energy_evaluations": 0}
        h = x.new_zeros((len(x), self.width)) if initial is None else initial[0]
        if self.name in ("RNN", "RNN2"):
            drive = torch.cat((s, r), dim=-1) if self.name == "RNN2" else math.sqrt(2) * s
            for _ in range(kmax):
                h = h + self.config["step"] * (torch.tanh(h @ self.w.T + drive + self.b) - h)
            return self.read(h), (h, None), {"energy": [], "energy_evaluations": 0}
        g = x.new_full((len(x), self.n), 0.5) if initial is None else initial[1]
        w, v = self.matrices()
        if self.name == "FLAT":
            g = torch.sigmoid(
                (r @ v.T / self.config["input_gain"] + r + self.beta) / self.config["temperature"]
            )
        if intervention == "all_open":
            g = torch.ones_like(g)
        certified = self.name == "GATE" and intervention is None
        if diagnostics and certified:
            trace.append(self.energy(h, g, s, r, w, v).detach())
            energy_evaluations += len(x)
        for _ in range(kmax):
            q = (g * h) @ w.T + s + self.b
            u = g * q
            gate_drive = g @ v.T + r + self.beta
            if self.name == "GATE" and intervention != "no_content":
                gate_drive = gate_drive + h * q
            fh = torch.tanh(u) - h
            fg = torch.sigmoid(gate_drive / self.config["temperature"]) - g
            if self.name == "FLAT" or intervention == "all_open":
                fg = torch.zeros_like(g)
            alpha = h.new_full((len(x), 1), self.config["step"])
            if certified:
                # Step selection is read-only and detached; gradients follow the accepted path.
                with torch.no_grad():
                    old = self.energy(h, g, s, r, w, v)
                    slope = (
                        (torch.atanh(h) - u) * fh
                        + (self.config["temperature"] * torch.logit(g) - gate_drive) * fg
                    ).sum(-1)
                    if not torch.isfinite(slope).all():
                        raise RuntimeError("Nonfinite energy slope")
                    pending = torch.ones(len(x), dtype=torch.bool)
                    energy_evaluations += len(x)
                    for j in range(self.config["backtrack_halvings"] + 1):
                        trial = self.energy(h + alpha * fh, g + alpha * fg, s, r, w, v)
                        energy_evaluations += len(x)
                        good = (
                            trial
                            <= old
                            + self.config["armijo"] * alpha[:, 0] * slope
                            + self.config["energy_tolerance"]
                        )
                        pending = pending & ~good
                        if not pending.any():
                            break
                        if j == self.config["backtrack_halvings"]:
                            raise RuntimeError("Backtracking exhausted")
                        alpha[pending] *= 0.5
            h, g = h + alpha * fh, g + alpha * fg
            if diagnostics and certified:
                trace.append(self.energy(h, g, s, r, w, v).detach())
                energy_evaluations += len(x)
        return self.read(h), (h, g), {"energy": trace, "energy_evaluations": energy_evaluations}

    def read(self, h):
        return h @ self.readout.T + self.output_bias

    def resources(self):
        params = sum(p.numel() for p in self.parameters())
        persistent = sum(t.numel() * t.element_size() for t in self.state_dict().values())
        state_scalars = (
            0 if self.name == "FF" else (2 * self.n if self.name in ("GATE", "MOD") else self.width)
        )
        if self.name in ("GATE", "MOD", "FLAT"):
            workspace = 8 * (2 * self.n**2 + 48 * self.n + 8 * self.d)
            macs = (
                self.config["settling_steps"] * (2 * self.n**2)
                + 2 * self.n * self.d
                + self.n * self.d
            )
        elif self.name == "FF":
            workspace = 8 * (8 * self.width + 4 * self.n + 8 * self.d)
            macs = (
                2 * self.n * self.d + 2 * self.n * self.width + self.width**2 + self.width * self.d
            )
        else:
            workspace = 8 * (12 * self.width + 8 * self.d)
            macs = (
                2 * self.n * self.d
                + self.config["settling_steps"] * self.width**2
                + self.width * self.d
            )
        return {
            "trainable_parameters": params,
            "persistent_bytes": persistent,
            "retained_state_scalars": state_scalars,
            "state_bytes": 8 * state_scalars,
            "single_query_workspace_upper_bytes": workspace,
            "deployment_bytes": persistent + 8 * state_scalars + workspace,
            "adam_moments_and_gradient_bytes": 24 * params,
            "base_forward_macs_per_query": macs,
            "mac_note": "Add 2*N^2 MACs per GATE energy evaluation; excludes scalar/nonlinear operations and backward work.",
        }


def bank_recall(x, bank):
    distances = ((x[:, None, :] - bank[None, :, :]) ** 2 * (x[:, None, :] != 0)).sum(-1)
    best = distances.argmin(-1)
    if (distances == distances.min(-1, keepdim=True).values).sum(-1).max() != 1:
        raise RuntimeError("Ambiguous BANK recall")
    return bank[best]
