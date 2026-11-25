"""Launch the two pre-reserved scored CPU jobs together using the existing supervisor."""

import json
import os
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
repo = here.parents[1]
python = str(repo / ".venv/bin/python")
commands = []
for track, module in (("A", "hopfield"), ("B", "lookup")):
    job = f"SC1-{track}-D"
    release_path = here / "releases" / f"{job}.json"
    release = json.loads(release_path.read_text())
    if release["job_id"] != job or release["phase"] != "science":
        raise ValueError("Invalid job release")
    tree = Path("/private/tmp") / ("soam-cue-assist-" + track.lower())
    head = subprocess.check_output(["git", "-C", tree, "rev-parse", "HEAD"], text=True).strip()
    if release["generating_commit"] != head:
        raise ValueError("Generating commit changed since reservation")
    receipt = here / "jobs" / f"{job}.json"
    if receipt.exists() or Path(release["output_dir"]).exists():
        raise ValueError("This trial has already started")
    command = [
        python,
        str(repo / "scripts/gcap_opt_job.py"),
        "--id",
        job,
        "--cwd",
        str(tree),
        "--receipt",
        str(receipt),
        "--fit-reservation",
        "4",
        "--cpu",
        "100",
        "--wall",
        "200",
        "--memory",
        "1073741824",
        "--",
        python,
        "-m",
        "soam.cue_assist_" + module,
        "--release",
        str(release_path),
    ]
    environment = dict(os.environ, PYTHONPATH=str(tree), PYTHONDONTWRITEBYTECODE="1")
    commands.append((command, environment))

children = [subprocess.Popen(cmd, cwd=repo, env=env) for cmd, env in commands]
statuses = [child.wait() for child in children]
if any(statuses):
    raise SystemExit(f"Inspect both job receipts, supervisor status {statuses}")
