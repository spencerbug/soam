"""Norm-matched unilateral missing-bit conflict projection for GCAP round two."""

import argparse
from pathlib import Path

import torch

from .opt_r2_common import run_track


def direction(erased, visible, regularizer):
    data = visible + erased
    e2 = erased.dot(erased)
    dot = visible.dot(erased)
    stats = {
        "erased_norm": float(e2.sqrt()),
        "visible_norm": float(visible.norm()),
        "dot": float(dot),
        "conflict": int(dot < 0),
        "veto": 0,
        "degenerate": 0,
        "accepted": 0,
        "data_norm": float(data.norm()),
        "rotation_cosine": 1.0,
    }
    if dot < 0:
        proposal = data - (dot / e2) * erased
        if proposal.norm() == 0 or data.norm() == 0:
            stats["degenerate"] = 1
        else:
            proposal = proposal * (data.norm() / proposal.norm())
            cosine = torch.dot(data, proposal) / (data.norm() * proposal.norm())
            if data.dot(proposal) > 0 and (data + regularizer).dot(proposal + regularizer) > 0:
                # Numerical equality at zero angular change does not satisfy the mechanism floor.
                if (proposal - data).norm() > 1e-12 * data.norm():
                    stats["accepted"] = 1
                    stats["rotation_cosine"] = float(cosine.clamp(-1, 1))
                    return proposal, stats
                stats["degenerate"] = 1
            else:
                stats["veto"] = 1
    return data, stats


def gradient_policy(element_losses, missing, params, penalty):
    # Both sums use every logit in the denominator, including clean examples.
    def grad(part, retain):
        values = torch.autograd.grad(part, params, retain_graph=retain)
        return torch.cat([v.detach().reshape(-1) for v in values])

    count = element_losses.numel()
    e = grad((element_losses * missing).sum() / count, True)
    v = grad((element_losses * ~missing).sum() / count, False)
    before = torch.cat([p.detach().reshape(-1) for p in params])
    r = (2 * penalty / before.numel()) * before
    p, stats = direction(e, v, r)
    g, reg = e + v, p + r
    if not torch.isfinite(reg).all():
        raise FloatingPointError("Nonfinite projected gradient")
    for param, value in zip(params, reg.split([p.numel() for p in params]), strict=True):
        param.grad = value.view_as(param).clone()

    def after_step():
        # Descent displacement is old minus new. No sign guarantee follows through Adam.
        displacement = before - torch.cat([p.detach().reshape(-1) for p in params])
        for key, original in (("data", g), ("regularized", g + r), ("erased", e)):
            stats[f"actual_{key}_dot"] = float(displacement.dot(original))
        stats["actual_step_norm"] = float(displacement.norm())
        return stats

    return after_step


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[2] / "reports/gcap-opt-r2-a/manifest.json"
    run_track("A", args.phase, args.output, manifest, gradient_policy=gradient_policy)


if __name__ == "__main__":
    main()
