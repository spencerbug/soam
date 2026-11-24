"""One bounded GCAP-OPT job; coordinator supplies its prospective reservation.

This only supervises one process tree. It does not choose trials, retry work,
authorize fitting, or provide core isolation. Two concurrent jobs each get <=1GiB.
"""

import argparse
import json
import os
import resource
import signal
import subprocess
import time
from pathlib import Path


def process_seconds(value):
    parts = value.split(":")
    return sum(float(part) * 60**i for i, part in enumerate(reversed(parts)))


def tree(pid):
    rows = {}
    output = subprocess.check_output(
        ["ps", "-axo", "pid=,ppid=,rss=,time=,%cpu="], text=True
    )
    for line in output.splitlines():
        fields = line.split()
        if len(fields) == 5:
            number, parent, rss, cpu, percent = fields
            rows[int(number)] = (
                int(parent), int(rss) * 1024, process_seconds(cpu), float(percent)
            )
    members = {pid}
    while True:
        extra = {number for number, row in rows.items() if row[0] in members}
        if extra <= members:
            break
        members |= extra
    return {
        "pids": sorted(members),
        "rss_bytes": sum(rows[number][1] for number in members if number in rows),
        "cpu_seconds_snapshot": sum(rows[number][2] for number in members if number in rows),
        "cpu_percent_snapshot": sum(rows[number][3] for number in members if number in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--cwd", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--fit-reservation", type=int, required=True)
    parser.add_argument("--cpu", type=float, required=True)
    parser.add_argument("--wall", type=float, required=True)
    parser.add_argument("--memory", type=int, default=1073741824)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command or args.receipt.exists():
        raise SystemExit("Command required; existing receipt cannot be overwritten")
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[key] = "1"
    env["UV_CACHE_DIR"] = "/private/tmp/soam-uv-cache"
    start, cpu_start = time.monotonic(), time.process_time()
    record = {
        "id": args.id, "command": command, "cwd": str(args.cwd),
        "reservation": {"fits": args.fit_reservation, "cpu_seconds": args.cpu,
                        "wall_seconds": args.wall, "process_tree_bytes": args.memory},
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "reserved", "samples": [], "peak_sampled_tree_rss_bytes": 0,
        "sampling_limits": "RSS every 1s can miss peaks and double-count shared pages. "
                           "Includes supervisor and descendants; no core isolation. "
                           "Runner must enforce per-update numerical/artifact limits.",
    }

    def save():
        temp = args.receipt.with_suffix(".tmp")
        temp.write_text(json.dumps(record, indent=2) + "\n")
        temp.replace(args.receipt)

    save()
    with args.receipt.with_suffix(".log").open("w") as log:
        process = subprocess.Popen(
            command, cwd=args.cwd, env=env, stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        record.update(status="running", pid=process.pid, supervisor_pid=os.getpid())
        try:
            while process.poll() is None:
                sample = tree(os.getpid())
                sample["elapsed_seconds"] = time.monotonic() - start
                record["samples"].append(sample)
                record["peak_sampled_tree_rss_bytes"] = max(
                    record["peak_sampled_tree_rss_bytes"], sample["rss_bytes"]
                )
                if (sample["rss_bytes"] > args.memory
                        or sample["elapsed_seconds"] > args.wall
                        or sample["cpu_seconds_snapshot"] > args.cpu):
                    raise RuntimeError("Prospective process-tree resource reservation exhausted")
                save()
                time.sleep(1)
            record.update(status="complete" if process.returncode == 0 else "failed",
                          returncode=process.returncode)
        except BaseException as error:
            record.update(status="stopped", error=repr(error))
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            raise
        finally:
            children = resource.getrusage(resource.RUSAGE_CHILDREN)
            record["execution_wall_seconds"] = time.monotonic() - start
            record["cpu_seconds"] = (time.process_time() - cpu_start
                                     + children.ru_utime + children.ru_stime)
            record["completed_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            save()
    raise SystemExit(process.returncode)


if __name__ == "__main__":
    main()
