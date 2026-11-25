"""Cue-addressed modulated recurrence and the shared compact controls."""

import argparse
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .common import ROOT, fixed_map, run, seed


def rank_routes(logits):
    """Decode unused-index ranks with work proportional to slots, never reservoir size."""
    if not torch.isfinite(logits).all():
        raise FloatingPointError("Nonfinite address preactivation")
    values = torch.sigmoid(logits.detach()).numpy()
    k = values.shape[1]
    ranks = np.minimum((values * (64 - np.arange(k))).astype(np.int64), 63 - np.arange(k))
    out = np.empty_like(ranks)
    comparisons = np.zeros(len(values), dtype=np.int64)
    for i, row in enumerate(ranks):
        prior = []
        for j, rank in enumerate(row):
            index = int(rank)
            for address in prior:
                comparisons[i] += 1
                if address > index:
                    break
                index += 1
            out[i, j] = index
            # Use a simple counted insertion, independent of OS sort implementation.
            position = len(prior)
            while position:
                comparisons[i] += 1
                if prior[position - 1] < index:
                    break
                position -= 1
            prior.insert(position, index)
    return torch.from_numpy(out), torch.from_numpy(comparisons)


def gather_mv(matrices, vector):
    return torch.bmm(matrices, vector.unsqueeze(-1)).squeeze(-1)


def param(root, load, family, name, shape, scale, uniform=False):
    gen = torch.Generator().manual_seed(seed(root, load, family, name, "initialization"))
    if uniform:
        tensor = torch.empty(shape, dtype=torch.float64).uniform_(-scale, scale, generator=gen)
    else:
        tensor = torch.randn(shape, generator=gen, dtype=torch.float64) * scale
    return nn.Parameter(tensor)


def zero(n):
    return nn.Parameter(torch.zeros(n, dtype=torch.float64))


def activity(h, c):
    return (h != 0).sum(-1), (c != 0).sum(-1)


def activity_receipt(base, trace, content, controller):
    h, c = zip(*trace, strict=True)
    h, c = torch.stack(h, 1), torch.stack(c, 1)
    base.update(
        content_nonzero=h,
        controller_nonzero=c,
        content_active=torch.full_like(h, content),
        controller_active=torch.full_like(c, controller),
    )


class Addressed(nn.Module):
    def __init__(self, name, root, load, config):
        super().__init__()
        self.name = name
        self.has_content = name != "controller_only"
        self.register_buffer("q", fixed_map("Q16", config))

        def w(key, shape, sd):
            return param(root, load, "A-paired", key, shape, sd)

        self.encoder = w("E", (10, 16), 0.25)
        self.encoder_bias = param(root, load, "A-paired", "address_bias", (10,), 1.25, uniform=True)
        self.cc = w("Wcc", (10, 10), 0.5 / math.sqrt(20))
        self.cb = zero(10)
        self.dc = w("Dc", (16, 10), 1 / math.sqrt(20))
        self.output_bias = zero(16)
        if self.has_content:
            self.register_buffer("p", fixed_map("P64", config))
            self.ch = w("Wch", (10, 64), 0.5 / math.sqrt(20))
            self.hc = w("Whc", (64, 10), 0.5 / math.sqrt(20))
            self.hh = w("Whh", (64, 64), 0.5 / math.sqrt(20))
            self.hb = zero(64)
            self.dh = w("Dh", (16, 64), 1 / math.sqrt(20))
        if self.name == "frozen_address":
            self.register_buffer("fixed_encoder", self.encoder.detach().clone())
            self.register_buffer("fixed_bias", self.encoder_bias.detach().clone())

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
        z = (x / 4) @ self.q.T
        mu = z @ self.encoder.T + self.encoder_bias
        c = torch.tanh(mu)
        trace = []
        data = {"routes": None}
        if self.has_content:
            address_mu = (
                z @ self.fixed_encoder.T + self.fixed_bias if self.name == "frozen_address" else mu
            )
            routing = address_mu.detach()
            if training_draws is not None:
                flag, slot, noise = training_draws
                rows = torch.arange(len(x))
                chosen = address_mu[rows, slot]
                sampled = chosen.detach() + 0.35 * noise
                routing = routing.clone()
                routing[rows, slot] = torch.where(flag, sampled, chosen.detach())
                if self.name != "frozen_address":
                    data["policy_logp"] = -0.5 * ((sampled - chosen) / 0.35).square() * flag
                mean_routes, mean_cost = rank_routes(address_mu)
                data["mean_routes"] = mean_routes
                data["diagnostic_rank_comparisons"] = mean_cost
            if route_override is None:
                routes, cost = rank_routes(routing)
            else:
                routes = route_override
                cost = torch.zeros(len(x), dtype=torch.long)
            if routes.shape != (len(x), 10):
                raise ValueError("Expected ten addresses per query")
            data.update(routes=routes, rank_comparisons=cost)
            h = x.new_zeros((len(x), 10))
            hh = self.hh[routes[:, :, None], routes[:, None, :]]
            hc = self.hc[routes]
            ch = self.ch.T[routes].transpose(1, 2)
            drive = gather_mv(self.p[routes], x) + self.hb[routes]
        else:
            h = x.new_zeros((len(x), 0))
        for _ in range(steps):
            qc = c @ self.cc.T + 4 * mu + self.cb
            if self.has_content:
                qc = qc + gather_mv(ch, h)
                qh = gather_mv(hh, h) + gather_mv(hc, c) + drive
                if self.name != "ordinary_sparse":
                    qh = qh * torch.sigmoid(c)
                h = 0.5 * h + 0.5 * torch.tanh(qh)
                if intervention == "content_clamp":
                    h = torch.zeros_like(h)
            c = 0.5 * c + 0.5 * torch.tanh(qc)
            if diagnostics:
                trace.append(activity(h, c))
        logits = c @ self.dc.T + self.output_bias
        if self.has_content and intervention != "readout_suppression":
            logits = logits + gather_mv(self.dh.T[routes].transpose(1, 2), h)
        if diagnostics:
            activity_receipt(data, trace, 10 if self.has_content else 0, 10)
        return logits, data

    def resources(self):
        sparse = self.has_content
        # Peak inference buffers include gathered matrices, vectors, ten integer IDs/ranks,
        # inactive metadata and short-lived elementwise intermediates, without autograd.
        workspace = 8 * (1600 if sparse else 180)
        # Fixed Q projection, address mean, selected P rows, four 10x10 blocks,
        # and the 16-bit readout. The frozen policy evaluates its extra affine map.
        mac = 256 + 160 + 12 * 100 + 160
        if sparse:
            mac += 160 + 12 * 300 + 160
        if self.name == "frozen_address":
            mac += 160
        return accounting(
            self, 74 if sparse else 10, 10 if sparse else 0, 10, workspace, mac, 10 if sparse else 0
        )


def accounting(model, total, content, controller, workspace, mac, addresses):
    trainable = sum(p.numel() for p in model.parameters())
    persistent = sum(v.numel() * v.element_size() for v in model.state_dict().values())
    state = 8 * (content + controller + addresses)
    return {
        "total_memory_neurons": total,
        "content_active": content,
        "controller_active": controller,
        "output_coordinates": 16,
        "trainable_parameters": trainable,
        "persistent_bytes": persistent,
        "retained_state_scalars": content + controller,
        "route_index_bytes": 8 * addresses,
        "state_bytes": state,
        "single_query_workspace_upper_bytes": workspace,
        "deployment_bytes": persistent + state + workspace,
        "base_forward_macs_per_query": mac,
        "adam_and_gradient_bytes": 24 * trainable,
    }


class Compact(nn.Module):
    def __init__(self, name, root, load, config):
        super().__init__()
        self.name = name
        self.register_buffer("q", fixed_map("R20" if name == "RNN20" else "Q16", config))
        d = 20 if name == "RNN20" else 16
        self.w = param(
            root, load, name, "W", (20, d), (0.5 if name == "RNN20" else 1) / math.sqrt(d)
        )
        self.b = zero(20)
        self.out = param(root, load, name, "D", (16, 20), 1 / math.sqrt(20))
        self.yb = zero(16)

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
        drive = x @ self.q.T
        trace = []
        if self.name == "RNN20":
            h = x.new_zeros((len(x), 20))
            for _ in range(steps):
                h = 0.5 * h + 0.5 * torch.tanh(h @ self.w.T + drive + self.b)
                if diagnostics:
                    trace.append((h != 0).sum(-1))
        else:
            h = torch.tanh(drive @ self.w.T + self.b)
            if diagnostics:
                trace.append((h != 0).sum(-1))
        data = {"routes": None}
        if diagnostics:
            counts = torch.stack(trace, 1)
            data.update(
                content_active=torch.full_like(counts, 20),
                content_nonzero=counts,
                controller_nonzero=torch.zeros_like(counts),
                controller_active=torch.zeros_like(counts),
            )
        return h @ self.out.T + self.yb, data

    def resources(self):
        if self.name == "RNN20":
            return accounting(self, 20, 20, 0, 8 * 200, 320 + 12 * 400 + 320, 0)
        r = accounting(self, 20, 20, 0, 8 * 120, 256 + 320 + 320, 0)
        r.update(
            retained_state_scalars=0,
            state_bytes=0,
            deployment_bytes=r["persistent_bytes"] + 8 * 120,
        )
        return r


def build_model(name, root, load, config, allocation_dir):
    if name in ("RNN20", "FF20"):
        return Compact(name, root, load, config)
    if name not in ("modulated", "frozen_address", "ordinary_sparse", "controller_only"):
        raise ValueError(name)
    return Addressed(name, root, load, config)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(
        "A",
        args.phase,
        args.output,
        ROOT / "reports/sparse-modulation-a/manifest.json",
        build_model,
    )


if __name__ == "__main__":
    main()
