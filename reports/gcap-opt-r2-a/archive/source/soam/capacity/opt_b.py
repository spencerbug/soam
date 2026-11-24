"""GCAP-OPT training-mask coverage intervention. Evaluation uses the common scorer."""

import argparse
from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np

from .data import rng


class CoverageSampler:
    """Sample uniformly from each target's existing training-only mask partition."""

    def __init__(self, bank, root, config):
        self.targets = len(bank)
        self.train_masks = config["mask_pool_sizes"][0]
        self.fixed_masks = config["cue_counts"]["train"]
        self.slots = self.fixed_masks + 1
        dimension, erased = config["dimension"], config["erased"]
        total = comb(dimension, erased)
        if sum(config["mask_pool_sizes"]) != total or not 0 < self.fixed_masks <= self.train_masks:
            raise ValueError("Invalid training mask partition")
        self.coordinates = np.asarray(list(combinations(range(dimension), erased)), dtype=np.int64)
        self.mask_ids = np.stack(
            [
                rng(root, identity, "mask_partition").permutation(total)[: self.train_masks]
                for identity in range(self.targets)
            ]
        )
        self.generator = rng(root, "gcap-opt-b", "coverage_draws")
        self.resource_bytes = {
            "mask_coordinates": self.coordinates.nbytes,
            "training_mask_pool_ids": self.mask_ids.nbytes,
        }

    def __call__(self, update, indices, x, y):
        # Historical corpus order is 32 masked rows followed by one clean row per target.
        identities, slots = np.divmod(indices, self.slots)
        if len(indices) != len(y) or np.any(identities < 0) or np.any(identities >= self.targets):
            raise ValueError("Invalid GCAP training record index")
        masked_rows = np.flatnonzero(slots < self.fixed_masks)
        draws = self.generator.integers(self.train_masks, size=len(masked_rows))
        active_masks = self.mask_ids[identities[masked_rows], draws]
        actual_mask_ids = np.full(len(y), -1, dtype=np.int64)
        actual_mask_ids[masked_rows] = active_masks
        replacement = y.clone()
        replacement[masked_rows[:, None], self.coordinates[active_masks]] = 0
        return replacement, actual_mask_ids


def main():
    from .opt_common import run_track

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[2] / "reports/gcap-opt-b/manifest.json"
    run_track("B", args.phase, args.output, manifest, provider_factory=CoverageSampler)


if __name__ == "__main__":
    main()
