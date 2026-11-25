"""One-time, same-volume custody transfer of this campaign's two locked raw archives."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "runs/associative-information"
RECEIPT = Path(__file__).with_name("archive-custody.json")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify(folder, expected):
    actual = {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file()}
    assert actual.keys() == expected.keys(), "Raw file inventory changed"
    for name, p in actual.items():
        assert not p.is_symlink(), "Unexpected nested raw symlink"
        assert p.stat().st_size == expected[name]["bytes"]
        assert sha(p) == expected[name]["sha256"], name
    return sum(v["bytes"] for v in expected.values())


def main():
    assert not RECEIPT.exists(), "Existing transfer receipt; reconcile before recovery"
    DEST.mkdir(parents=True, exist_ok=True)
    records = {}
    for track in ("A", "B"):
        tree = ROOT.parent / f"soam-info-{track.lower()}"
        report = tree / f"reports/associative-information-{track.lower()}"
        source, target = report / "archive", DEST / track
        manifest = report / ("archive-manifest.json" if track == "A" else "analysis/raw-manifest.json")
        expected = json.loads(manifest.read_text())["files"]
        assert source.is_dir() and not source.is_symlink() and not target.exists()
        assert source.stat().st_dev == DEST.stat().st_dev, "Atomic rename requires same volume"
        size = verify(source, expected)
        os.rename(source, target)
        verify(target, expected)
        source.symlink_to(target, target_is_directory=True)
        records[track] = {
            "canonical_path": str(target), "original_path_alias": str(source),
            "manifest_sha256": sha(manifest), "files": len(expected), "raw_bytes": size,
            "before_and_after_sha256_verified": True, "physical_raw_copies": 1,
            "git_raw_blobs_created": 0,
        }
        # Keep partial custody visible if the second transfer is interrupted.
        RECEIPT.write_text(json.dumps({"tracks": records, "complete": len(records) == 2}, indent=2) + "\n")


if __name__ == "__main__":
    main()
