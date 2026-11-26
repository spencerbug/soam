"""WR1 prospective source freeze and serial, allocation-gated job launcher."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PYTHON = REPO / ".venv/bin/python"
ORDER = ["WR1-T", "WR1-F", "WR1-D1", "WR1-D2", "WR1-D3", "WR1-D4", "WR1-V", "WR1-Q", "WR1-RED"]
SOURCES = [
    "docs/WRITER_REPAIR.md",
    "reports/writer-repair/manifest.json",
    "reports/writer-repair/writer.py",
    "reports/writer-repair/run.py",
    "reports/writer-repair/test_writer.py",
    "reports/writer-repair/launch.py",
    "reports/writer-repair/verify.py",
    "reports/writer-repair/reduce.py",
    "reports/cue-basin-a/stability.py",
    "reports/cue-basin-b/probe.py",
    "reports/cue-basin-a/test_stability.py",
    "reports/passive-branch-campaign/test_custody.py",
    "soam/__init__.py",
    "soam/cue_assist_common.py",
    "soam/cue_assist_lookup.py",
    "soam/passive_branch_common.py",
    "soam/passive_branch_lanes.py",
    "scripts/gcap_opt_job.py",
    "pyproject.toml",
    "uv.lock",
    "reports/passive-branch-campaign/releases/PB1-A-F.json",
    "reports/passive-branch-campaign/releases/PB1-A-D.json",
    "reports/cue-basin-a/raw/CB1-A-F/PB1-fixture.json.gz",
    *[f"reports/cue-basin-a/raw/CB1-A-D/PB1-bank{i:02}.json.gz" for i in range(1, 5)],
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def save(path, value, exclusive=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if exclusive:
        with path.open("x") as handle:
            json.dump(value, handle, sort_keys=True, indent=2)
            handle.write("\n")
    else:
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
        temp.replace(path)


def freeze():
    subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", *SOURCES], cwd=REPO, check=True)
    subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", *SOURCES],
        cwd=REPO,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    paths = sorted((REPO / "reports/passive-branch-campaign/shared").glob("PB1-*/*"))
    assert paths and all(p.is_file() for p in paths)
    save(
        HERE / "freeze.json",
        {
            "source_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=REPO, text=True
            ).strip(),
            "source_hashes": {p: sha(REPO / p) for p in SOURCES},
            "archive_hashes": {str(p.relative_to(REPO)): sha(p) for p in paths},
            "protocol_sha256": sha(REPO / "docs/WRITER_REPAIR.md"),
        },
        exclusive=True,
    )
    print("Source and archive bytes frozen; no numerical execution.")


def launch(job, recovery_root=None):
    ledger = read(HERE / "ledger.json")
    if not ledger["approved"]:
        raise SystemExit("Fresh owner allocation is pending; numerical execution denied")
    frozen = read(HERE / "freeze.json")
    for name, expected in {**frozen["source_hashes"], **frozen["archive_hashes"]}.items():
        if sha(REPO / name) != expected:
            raise SystemExit("Frozen source/archive changed: " + name)
    jobs = ledger["jobs"]
    if any(j["id"] == job for j in jobs):
        raise SystemExit("Attempt ID already consumed")
    if any(j["status"] == "reserved" for j in jobs):
        raise SystemExit("Another reservation remains open; reconcile before proceeding")
    recovery = job in ("WR1-R1", "WR1-R2")
    if job not in ORDER and not recovery:
        raise SystemExit("Use a separately reviewed release for verification/reduction")
    if recovery:
        if not recovery_root or not ledger.get("reviewed_recovery", {}).get(job):
            raise SystemExit("Reviewed engineering recovery/root required")
        root, cpu, wall, fits = recovery_root, 90, 180, 1
    elif job == "WR1-T":
        root, cpu, wall, fits = None, 20, 40, 0
    else:
        predecessors = ORDER[: ORDER.index(job)]
        good = {j["id"] for j in jobs if j["status"] == "complete"}
        good.update(ledger.get("validated_replacements", []))
        if not set(predecessors) <= good:
            raise SystemExit("Required predecessor did not complete")
        if job in ("WR1-Q", "WR1-RED"):
            root, cpu, wall, fits = None, 20, 40, 0
        else:
            root = (
                "PB1-fixture"
                if job == "WR1-F"
                else ("PB1-bank01" if job == "WR1-V" else f"PB1-bank0{job[-1]}")
            )
            cpu, wall, fits = 60, 120, 1
    if root is not None and root not in ["PB1-fixture", *(f"PB1-bank{i:02}" for i in range(1, 5))]:
        raise SystemExit("Unregistered bank")
    cap = ledger["limits"]
    if (
        ledger["fits_reserved"] + fits > cap["fit_attempts"]
        or sum(j["cpu_cap"] for j in jobs) + cpu > cap["cpu_seconds"]
        or sum(j["wall_cap"] for j in jobs) + wall > cap["summed_wall_seconds"]
    ):
        raise SystemExit("Cumulative reservation would exceed allocation")
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    if size + 12 * 2**20 > cap["artifact_bytes"]:
        raise SystemExit("Insufficient artifact headroom")
    release_path = HERE / "releases" / (job + ".json")
    output = HERE / "raw" / job
    save(
        release_path,
        dict(
            **frozen,
            numerical_release=True,
            job_id=job,
            root=root,
            output=str(output),
            fits=fits,
            cpu_cap=cpu,
            wall_cap=wall,
        ),
        exclusive=True,
    )
    receipt = HERE / "jobs" / (job + ".json")
    if job == "WR1-T":
        command = [
            str(PYTHON),
            "-m",
            "pytest",
            "-q",
            "reports/writer-repair/test_writer.py",
            "reports/cue-basin-a/test_stability.py",
            "reports/passive-branch-campaign/test_custody.py",
        ]
    elif job in ("WR1-Q", "WR1-RED"):
        command = [str(PYTHON), str(HERE / ("verify.py" if job == "WR1-Q" else "reduce.py"))]
    else:
        command = [str(PYTHON), str(HERE / "run.py"), "--release", str(release_path)]
    entry = {
        "id": job,
        "status": "reserved",
        "fits": fits,
        "root": root,
        "cpu_cap": cpu,
        "wall_cap": wall,
    }
    jobs.append(entry)
    ledger["fits_reserved"] += fits
    save(HERE / "ledger.json", ledger)
    env = dict(
        os.environ,
        PYTHONDONTWRITEBYTECODE="1",
        CUDA_VISIBLE_DEVICES="",
        PYTORCH_ENABLE_MPS_FALLBACK="0",
    )
    args = [
        str(PYTHON),
        "scripts/gcap_opt_job.py",
        "--id",
        job,
        "--cwd",
        str(REPO),
        "--receipt",
        str(receipt),
        "--fit-reservation",
        str(fits),
        "--cpu",
        str(cpu),
        "--wall",
        str(wall),
        "--memory",
        str(2**30),
        "--",
        *command,
    ]
    (HERE / "jobs").mkdir(exist_ok=True)
    with (HERE / "jobs" / (job + ".log")).open("x") as log:
        result = subprocess.run(
            args, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT, check=False
        )
    measured = read(receipt)
    entry.update(
        status=measured["status"],
        cpu_seconds=measured["cpu_seconds"],
        wall_seconds=measured["execution_wall_seconds"],
        receipt=str(receipt.relative_to(REPO)),
    )
    ledger["phase"] = "execution" if result.returncode == 0 else "engineering review required"
    save(HERE / "ledger.json", ledger)
    print(json.dumps(entry))
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "launch"])
    parser.add_argument("job", nargs="?")
    parser.add_argument("--recovery-root")
    args = parser.parse_args()
    if args.action == "freeze":
        freeze()
    else:
        launch(args.job, args.recovery_root)
