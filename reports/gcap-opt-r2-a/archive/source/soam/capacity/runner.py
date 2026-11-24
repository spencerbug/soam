"""Bounded GCAP-D1 fixture, development screen, exact repeat and report."""

import argparse
import hashlib
import json
import math
import platform
import resource
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import torch

from .data import patterns
from .engine import evaluate, fit
from .models import Memory

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/protocols/gated_capacity_dev_v1.json"
PROTOCOL = ROOT / "docs/GATED_CAPACITY_DEVELOPMENT_PROTOCOL.md"


def now():
    return datetime.now(UTC).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def save_tensor(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    torch.save(value, temporary)
    temporary.replace(path)


def source():
    paths = sorted(
        [
            *ROOT.glob("soam/capacity/*.py"),
            ROOT / "tests/test_capacity.py",
            ROOT / "pyproject.toml",
            ROOT / "uv.lock",
            MANIFEST,
            PROTOCOL,
        ]
    )
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in paths}
    return {
        "hashes": hashes,
        "fingerprint": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "git_status": subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True
        ).splitlines(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "dtype": "float64",
        "device": "cpu",
        "threads": 1,
        "deterministic": torch.are_deterministic_algorithms_enabled(),
    }


def inventory(config):
    rows = []
    for root in config["roots"]:
        for n in config["sizes"]:
            for load in config["loads"]:
                for name in [*config["models"], "BANK"]:
                    rows.append(
                        {
                            "id": f"screen/{root}/n{n}/m{load}/{name}",
                            "root": root,
                            "size": n,
                            "load": load,
                            "model": name,
                            "phase": "screen",
                        }
                    )
    repeat = config["repeat"]
    rows.append({**repeat, "id": "repeat/GATE", "phase": "repeat"})
    return rows


def rss_bytes():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(rss if platform.system() == "Darwin" else rss * 1024)


class Run:
    def __init__(self, output, config, phase):
        self.output, self.config, self.phase = output, config, phase
        self.start_wall, self.last_save, self.last_size = time.monotonic(), 0.0, 0.0
        self.bytes = 0
        output.mkdir(parents=True, exist_ok=True)
        self.path = output / "ledger.json"
        self.identity = source()
        self.ledger = (
            json.loads(self.path.read_text())
            if self.path.exists()
            else {
                "version": config["version"],
                "fingerprint": self.identity["fingerprint"],
                "sessions": [],
                "trials": {},
                "inventory": inventory(config),
                "preflight": None,
            }
        )
        if self.ledger["fingerprint"] != self.identity["fingerprint"]:
            raise RuntimeError("Scientific source changed: new reviewed identity required")
        if any(row["status"] == "running" for row in self.ledger["sessions"]):
            raise RuntimeError(
                "Interrupted session requires explicit resource reconciliation; no automatic retry"
            )
        if phase == "screen":
            if not self.ledger["preflight"] or not self.ledger["preflight"]["passed"]:
                raise RuntimeError("Passing fixture preflight required")
            tracked = set(
                subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
            )
            if not set(self.identity["hashes"]) <= tracked:
                raise RuntimeError("Commit scientific source before screen")
            if subprocess.run(
                ["git", "diff", "--quiet", "HEAD", "--", *self.identity["hashes"]],
                cwd=ROOT,
                check=False,
            ).returncode:
                raise RuntimeError("Scientific source is not committed")
        dump(output / f"source-{phase}.json", self.identity)
        dump(output / "config.json", config)
        snapshot = output / "source"
        if not snapshot.exists():
            for name in self.identity["hashes"]:
                target = snapshot / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
        self.session = {
            "phase": phase,
            "status": "running",
            "started_utc": now(),
            "cpu_seconds": 0.0,
            "wall_seconds": 0.0,
            "peak_rss_bytes": rss_bytes(),
        }
        self.ledger["sessions"].append(self.session)
        self.check(force=True)

    def check(self, force=False):
        cpu, wall = time.process_time(), time.monotonic() - self.start_wall
        self.session.update(cpu_seconds=cpu, wall_seconds=wall, peak_rss_bytes=rss_bytes())
        if force or wall - self.last_size >= 5:
            self.bytes = sum(p.stat().st_size for p in self.output.rglob("*") if p.is_file())
            self.last_size = wall
        total_cpu = sum(row["cpu_seconds"] for row in self.ledger["sessions"])
        total_wall = sum(row["wall_seconds"] for row in self.ledger["sessions"])
        fraction = 1.0 if self.phase == "report" else 1 - self.config["report_reserve_fraction"]
        if force or wall - self.last_save >= 2:
            dump(self.path, self.ledger)
            self.last_save = wall
        if (
            total_cpu > fraction * self.config["cpu_seconds"]
            or total_wall > fraction * self.config["wall_seconds"]
            or rss_bytes() > self.config["rss_bytes"]
            or self.bytes > self.config["artifact_bytes"]
        ):
            raise RuntimeError("Cumulative resource ceiling reached")

    def finish(self, status, error=None):
        self.session.update(
            status=status,
            error=error,
            ended_utc=now(),
            cpu_seconds=time.process_time(),
            wall_seconds=time.monotonic() - self.start_wall,
            peak_rss_bytes=rss_bytes(),
        )
        self.session["artifact_bytes"] = sum(
            p.stat().st_size for p in self.output.rglob("*") if p.is_file()
        )
        dump(self.path, self.ledger)

    def trial(self, cell, fixture=False):
        ident = cell["id"]
        if ident in self.ledger["trials"]:
            old = self.ledger["trials"][ident]
            if old["status"] != "complete":
                raise RuntimeError("No automatic scientific retry")
            for name, sha in old["artifacts"].items():
                if digest(self.output / name) != sha:
                    raise RuntimeError("Completed artifact mismatch")
            return json.loads((self.output / ident / "result.json").read_text())
        self.check()
        if source()["fingerprint"] != self.identity["fingerprint"]:
            raise RuntimeError("Source changed during run")
        dest = self.output / ident
        dest.mkdir(parents=True, exist_ok=False)
        record = {**cell, "status": "running", "started_utc": now()}
        self.ledger["trials"][ident] = record
        dump(self.path, self.ledger)
        start_cpu, start_wall = time.process_time(), time.monotonic()
        try:
            bank = patterns(cell["root"], self.config)[: cell["load"]]
            model = (
                None
                if cell["model"] == "BANK"
                else Memory(cell["model"], cell["size"], cell["root"], self.config)
            )
            fit_result = None
            if model is not None:
                accounting = model.resources()
                if (
                    accounting["deployment_bytes"]
                    > self.config["deployment_bytes"][str(cell["size"])]
                ):
                    raise RuntimeError("Deployment tensor budget exceeded")
                fit_result = fit(
                    model,
                    bank,
                    cell["root"],
                    self.config,
                    self.check,
                    lambda state: save_tensor(dest / "checkpoint.pt", state),
                    fixture=fixture,
                )
                save_tensor(dest / "selected.pt", model.state_dict())
            else:
                m, d = bank.shape
                accounting = {
                    "trainable_parameters": 0,
                    "persistent_bytes": bank.numel() * 8,
                    "deployment_bytes": 8 * (m * d + 2 * m * d + 3 * m + 4 * d),
                    "retained_state_scalars": 0,
                    "packed_bank_lower_bound_bytes": math.ceil(m * d / 8),
                }
                if (
                    accounting["deployment_bytes"]
                    > self.config["deployment_bytes"][str(cell["size"])]
                ):
                    raise RuntimeError("BANK deployment budget exceeded")
            eval_start_cpu, eval_start_wall = time.process_time(), time.monotonic()
            result, arrays = evaluate(model, bank, cell["root"], self.config, self.check)
            eval_cpu, eval_wall = (
                time.process_time() - eval_start_cpu,
                time.monotonic() - eval_start_wall,
            )
            np.savez_compressed(
                dest / "predictions.npz", **{key: value.numpy() for key, value in arrays.items()}
            )
            result.update(
                cell=cell,
                fit=fit_result,
                resources=accounting,
                source_fingerprint=self.identity["fingerprint"],
                source_commit=self.identity["commit"],
                evaluation_cpu_seconds=eval_cpu,
                evaluation_wall_seconds=eval_wall,
                cpu_seconds=time.process_time() - start_cpu,
                wall_seconds=time.monotonic() - start_wall,
                peak_rss_bytes=rss_bytes(),
            )
            dump(dest / "result.json", result)
            record.update(
                status="complete",
                ended_utc=now(),
                artifacts={
                    str(p.relative_to(self.output)): digest(p)
                    for p in dest.iterdir()
                    if p.is_file()
                },
            )
            dump(self.path, self.ledger)
            print(
                json.dumps(
                    {
                        "id": ident,
                        "exact_recall": result["metrics"]["exact_recall"],
                        "qualifies": result["metrics"]["qualifies"],
                        "updates": fit_result["updates"] if fit_result else 0,
                        "plateau": fit_result["plateau_reached"] if fit_result else None,
                        "cpu_seconds": result["cpu_seconds"],
                    }
                ),
                flush=True,
            )
            return result
        except BaseException as error:
            record.update(
                status="failed",
                error=repr(error),
                ended_utc=now(),
                cpu_seconds=time.process_time() - start_cpu,
                wall_seconds=time.monotonic() - start_wall,
            )
            dump(self.path, self.ledger)
            raise

    def fixture(self):
        timings = {}
        for name in self.config["models"]:
            cell = {
                "id": f"fixture/{name}",
                "model": name,
                "size": max(self.config["sizes"]),
                "load": max(self.config["loads"]),
                "root": self.config["fixture_root"],
                "phase": "fixture",
            }
            timings[name] = self.trial(cell, fixture=True)
        projected_cpu = projected_wall = 0.0
        for cell in self.ledger["inventory"]:
            if cell["model"] == "BANK":
                projected_cpu += 1.0
                projected_wall += 1.0
                continue
            value = timings[cell["model"]]
            fit_data = value["fit"]
            validations = 1 + math.ceil(
                self.config["maximum_updates"] / self.config["validation_every"]
            )
            cpu = (
                fit_data["training_cpu_seconds"]
                / fit_data["updates"]
                * self.config["maximum_updates"]
                + fit_data["validation_cpu_seconds"]
                / len(fit_data["validation_history"])
                * validations
                + value["evaluation_cpu_seconds"]
            )
            factor = max(1.0, value["wall_seconds"] / value["cpu_seconds"])
            projected_cpu += self.config["preflight_time_multiplier"] * cpu
            projected_wall += self.config["preflight_time_multiplier"] * cpu * factor
        self.check(force=True)
        used_cpu = sum(s["cpu_seconds"] for s in self.ledger["sessions"])
        used_wall = sum(s["wall_seconds"] for s in self.ledger["sessions"])
        passed = projected_cpu <= self.config["preflight_fraction"] * (
            self.config["cpu_seconds"] - used_cpu
        ) and projected_wall <= self.config["preflight_fraction"] * (
            self.config["wall_seconds"] - used_wall
        )
        self.ledger["preflight"] = {
            "passed": passed,
            "projected_remaining_cpu_seconds": projected_cpu,
            "projected_remaining_wall_seconds": projected_wall,
            "used_cpu_seconds": used_cpu,
            "used_wall_seconds": used_wall,
        }
        dump(self.path, self.ledger)
        print(json.dumps(self.ledger["preflight"]), flush=True)

    def screen(self):
        for cell in self.ledger["inventory"]:
            result = self.trial(cell)
            if cell["phase"] == "repeat":
                original = (
                    self.output
                    / f"screen/{cell['root']}/n{cell['size']}/m{cell['load']}/{cell['model']}"
                )
                old = json.loads((original / "result.json").read_text())
                fields = ("metrics", "parameter_hash", "screen_cues_sha256", "bank_sha256")
                match = all(old[key] == result[key] for key in fields)
                match &= old["fit"]["validation_history"] == result["fit"]["validation_history"]
                with (
                    np.load(original / "predictions.npz") as a,
                    np.load(self.output / cell["id"] / "predictions.npz") as b,
                ):
                    match &= set(a.files) == set(b.files) and all(
                        np.array_equal(a[key], b[key]) for key in a.files
                    )
                self.ledger["repeat_passed"] = bool(match)
                dump(self.path, self.ledger)
                if not match:
                    raise RuntimeError("Exact repeat mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fixture", "screen", "report"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    config = json.loads(MANIFEST.read_text())
    run = Run(args.output.resolve(), config, args.phase)
    try:
        if args.phase == "report":
            from .report import report

            report(run)
        else:
            getattr(run, args.phase)()
        run.finish("complete")
    except BaseException as error:
        run.finish("failed", repr(error))
        raise


if __name__ == "__main__":
    main()
