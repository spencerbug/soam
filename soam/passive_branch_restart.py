"""Cold recomputation from both observed views with two fresh ordinary cue lanes."""

import argparse
from pathlib import Path

from .passive_branch_lanes import run_policy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    run_policy(args.release, policy="restart")


if __name__ == "__main__":
    main()
