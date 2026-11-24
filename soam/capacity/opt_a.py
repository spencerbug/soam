"""Fixed late Adam decay development track at N=M=32."""

import argparse
from pathlib import Path

from .opt_common import ROOT, run_track

TRACK_MANIFEST = ROOT / "reports/gcap-opt-a/manifest.json"


def decay_rate(update):
    if not 1 <= update <= 1200:
        raise ValueError("Update outside the frozen 1..1200 schedule")
    if update <= 600:
        return 0.01
    return 0.01 * 10 ** (-(update - 600) / 600)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run_track("A", args.phase, args.output, TRACK_MANIFEST, learning_rate=decay_rate)


if __name__ == "__main__":
    main()
