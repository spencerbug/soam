"""Prepare one of the six fixed SOAM-127 numerical releases. Launch separately."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PYTHON = REPO / ".venv/bin/python"
JOBS = {
    "SC1-S-F": ("S", "fixture", 15, 30, 2),
    "SC1-A-F": ("A", "fixture", 30, 60, 4),
    "SC1-B-F": ("B", "fixture", 30, 60, 4),
    "SC1-S-D": ("S", "science", 30, 60, 4),
    "SC1-A-D": ("A", "science", 100, 200, 12),
    "SC1-B-D": ("B", "science", 100, 200, 12),
}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def git(tree, *arguments):
    return subprocess.check_output(["git", "-C", tree, *arguments], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=JOBS)
    parser.add_argument("reviewed_commit")
    args = parser.parse_args()
    track, phase, cpu, wall, mib = JOBS[args.job]
    key = "a" if track == "A" else "b"
    tree = Path("/private/tmp") / f"soam-cue-assist-{key}"
    commit = git(tree, "rev-parse", "HEAD")
    if commit != args.reviewed_commit:
        raise ValueError("Research branch no longer at reviewed commit")
    roots = ["fixture00"] if phase == "fixture" else [f"bank{i:02}" for i in range(1, 5)]
    shared = HERE / "shared"
    names = [
        "docs/SYMMETRIC_CUE_ASSIST.md",
        "scripts/gcap_opt_job.py",
        "pyproject.toml",
        "uv.lock",
        "soam/__init__.py",
        "soam/cue_assist_common.py",
        f"reports/cue-assist-{key}/proposal.md",
    ]
    if key == "a":
        names.extend(
            [
                "reports/cue-assist-a/execution.md",
                "reports/cue-assist-a/reconciliation.md",
                "soam/cue_assist_hopfield.py",
            ]
        )
    else:
        names.append("reports/cue-assist-b/reviewed-design.md")
        if track == "B":
            names.extend(["soam/cue_assist_lookup.py", "reports/cue-assist-b/execution.md"])
    git(tree, "ls-files", "--error-unmatch", "--", *names)
    git(tree, "diff", "--exit-code", "HEAD", "--", *names)
    source = {name: digest(tree / name) for name in names}
    for name in ("docs/SYMMETRIC_CUE_ASSIST.md", "scripts/gcap_opt_job.py"):
        if source[name] != digest(REPO / name):
            raise ValueError(f"Shared contract or supervisor mismatch: {name}")
    fingerprint = hashlib.sha256(
        json.dumps(source, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    n = len(roots)
    output = (
        HERE / "shared-jobs" / args.job
        if track == "S"
        else (tree / "reports" / f"cue-assist-{key}" / "raw" / args.job)
    )
    if output.exists() or (HERE / "jobs" / f"{args.job}.json").exists():
        raise ValueError("Existing job output or receipt")
    r = {
        "campaign": "SOAM-127",
        "job_id": args.job,
        "phase": phase,
        "roots": roots,
        "generating_commit": commit,
        "source_hashes": source,
        "source_fingerprint": fingerprint,
        "shared_dir": str(shared),
        "output_dir": str(output),
    }
    if track != "S":
        r["shared_receipts"] = {root: digest(shared / root / "receipt.json") for root in roots}
    if track == "A":
        r.update(
            approved=True,
            track=track,
            build_cap=n,
            worktree=str(tree),
            python=str(PYTHON),
            cpu_seconds=cpu,
            wall_seconds=wall,
            memory_bytes=2**30,
            artifact_bytes=mib * 2**20,
        )
    else:
        r.update(
            numerical_release=True,
            kind="shared" if track == "S" else "lookup",
            expected_worktree=str(tree),
            expected_python=str(PYTHON),
            caps={
                "builds": n,
                "receiver_calls": n * (16 if track == "S" else 1536),
                "lookup_scans": n * (0 if track == "S" else 768),
                "cpu_seconds": cpu,
                "wall_seconds": wall,
                "rss_bytes": 2**30,
                "artifact_bytes": mib * 2**20,
            },
        )
    dest = HERE / "releases" / f"{args.job}.json"
    dest.parent.mkdir(exist_ok=True)
    with dest.open("x") as out:
        json.dump(r, out, indent=2)
        out.write("\n")
    print(
        f"Reserved {args.job} at {commit[:12]} for {n} builds, {cpu} CPU seconds and {wall} wall seconds."
    )


if __name__ == "__main__":
    main()
