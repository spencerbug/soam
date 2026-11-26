"""Prepare and launch only the fixed shared, retain and restart jobs for SOAM-130."""

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

HOME_DIR = Path(__file__).resolve().parent
REPO = HOME_DIR.parents[1]
PYTHON = REPO / ".venv/bin/python"
JOBS = {
    "PB1-S-F": ("b", 5, 20, 40, 4),
    "PB1-A-F": ("a", 0, 30, 60, 4),
    "PB1-B-F": ("b", 0, 30, 60, 4),
    "PB1-S-D": ("b", 20, 45, 90, 6),
    "PB1-A-D": ("a", 0, 140, 280, 14),
    "PB1-B-D": ("b", 0, 140, 280, 14),
}


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def git(tree, *args):
    return subprocess.check_output(["git", "-C", tree, *args], text=True).strip()


def prepare(job, module, commit):
    letter, builds, cpu, wall, mib = JOBS[job]
    tree = Path("/private/tmp") / f"soam-passive-branch-{letter}"
    if git(tree, "rev-parse", "HEAD") != commit:
        raise ValueError("Source changed since review")
    shared = HOME_DIR / "shared"
    roots = ["PB1-fixture"] if job.endswith("-F") else [f"PB1-bank{n:02}" for n in range(1, 5)]
    materialize = "-S-" in job
    out = (
        HOME_DIR / "shared-jobs" / job
        if materialize
        else (tree / "reports" / f"passive-branch-{letter}" / "raw" / job)
    )
    names = {
        "soam/__init__.py",
        *[str(p.relative_to(tree)) for p in (tree / "soam").glob("passive_branch*.py")],
        "soam/cue_assist_common.py",
        "soam/cue_assist_lookup.py",
        "docs/PASSIVE_BRANCH_COMPLETION.md",
        "pyproject.toml",
        "uv.lock",
        "scripts/gcap_opt_job.py",
        module.replace(".", "/") + ".py",
    }
    if sha(tree / "docs/PASSIVE_BRANCH_COMPLETION.md") != sha(REPO / "docs/PASSIVE_BRANCH_COMPLETION.md"):
        raise ValueError("Frozen scientific protocol differs in worktree")
    git(tree, "ls-files", "--error-unmatch", "--", *sorted(names))
    git(tree, "diff", "--exit-code", "HEAD", "--", *sorted(names))
    data = {
        "campaign": "SOAM-130",
        "numerical_release": True,
        "job_id": job,
        "phase": "fixture" if job.endswith("-F") else "science",
        "roots": roots,
        "module": module,
        "shared_dir": str(shared),
        "output_dir": str(out),
        "source_commit": commit,
        "source_hashes": {n: sha(tree / n) for n in sorted(names)},
        "protocol_sha256": sha(REPO / "docs/PASSIVE_BRANCH_COMPLETION.md"),
        "expected_worktree": str(tree),
        "expected_python": str(PYTHON),
        "caps": {
            "builds": builds,
            "cpu_seconds": cpu,
            "wall_seconds": wall,
            "rss_bytes": 2**30,
            "artifact_bytes": mib * 2**20,
        },
        "shared_receipts": {}
        if materialize
        else {r: sha(shared / r / "receipt.json") for r in roots},
    }
    dest = HOME_DIR / "releases" / f"{job}.json"
    dest.parent.mkdir(exist_ok=True)
    with dest.open("x") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print("Reserved", job, commit[:10], builds, "builds")


def launch(jobs):
    if len(set(jobs)) != len(jobs) or (
        len(jobs) > 1 and set(jobs) not in ({"PB1-A-F", "PB1-B-F"}, {"PB1-A-D", "PB1-B-D"})
    ):
        raise ValueError("Only the predeclared pairs may overlap")
    commands = []
    for job in jobs:
        path = HOME_DIR / "releases" / f"{job}.json"
        r = json.loads(path.read_text())
        tree = Path(r["expected_worktree"])
        receipt = HOME_DIR / "jobs" / f"{job}.json"
        if (
            receipt.exists()
            or Path(r["output_dir"]).exists()
            or git(tree, "rev-parse", "HEAD") != r["source_commit"]
        ):
            raise ValueError("Already launched or changed source")
        c = r["caps"]
        cmd = [
            str(PYTHON),
            str(REPO / "scripts/gcap_opt_job.py"),
            "--id",
            job,
            "--cwd",
            str(tree),
            "--receipt",
            str(receipt),
            "--fit-reservation",
            str(c["builds"]),
            "--cpu",
            str(c["cpu_seconds"]),
            "--wall",
            str(c["wall_seconds"]),
            "--memory",
            str(c["rss_bytes"]),
            "--",
            str(PYTHON),
            "-m",
            r["module"],
            "--release",
            str(path),
        ]
        env = dict(os.environ, PYTHONPATH=str(tree), PYTHONDONTWRITEBYTECODE="1")
        commands.append((cmd, env))
    children = [subprocess.Popen(cmd, env=env, cwd=REPO) for cmd, env in commands]
    statuses = [p.wait() for p in children]
    if any(statuses):
        raise SystemExit(f"Review both receipts: {statuses}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    p = subs.add_parser("prepare")
    p.add_argument("job", choices=JOBS)
    p.add_argument("module")
    p.add_argument("commit")
    p = subs.add_parser("launch")
    p.add_argument("jobs", nargs="+", choices=JOBS)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.job, args.module, args.commit)
    else:
        launch(args.jobs)
