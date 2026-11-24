"""Redistribute each fixed 50-update training block across target-balanced minibatches."""

import argparse
from pathlib import Path

import numpy as np


def balance_block(indices: np.ndarray, slots: int) -> np.ndarray:
    """Reorder positions only; every target/clean/mask count in this block is preserved."""
    if indices.shape != (50, 32) or indices.dtype != np.int64:
        raise ValueError("Expected an int64 block of 50 batches of 32 training-record indices")
    if slots <= 0 or (indices < 0).any():
        raise ValueError("Training slot count must be positive and record indices nonnegative")
    source = indices.ravel()
    identities = source // slots
    _, first_position, inverse = np.unique(identities, return_index=True, return_inverse=True)
    # Stable grouping by a target's first appearance retains its source order within the group.
    positions = np.argsort(first_position[inverse], kind="stable")
    # Consecutive grouped positions go to destinations 0..49, giving each target floor/ceil
    # of its block count in every destination. Restore original position order per minibatch.
    destinations = positions.reshape(indices.shape[1], indices.shape[0]).T
    return source[np.sort(destinations, axis=1)]


def main():
    from .opt_r2_common import run_track

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[2] / "reports/gcap-opt-r2-b/manifest.json"
    run_track("B", args.phase, args.output, manifest, order_block=balance_block)


if __name__ == "__main__":
    main()
