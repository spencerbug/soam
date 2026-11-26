"""Zero-fit custody and exact repeat check; no numerical model calls."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    freeze = json.loads((CAMPAIGN / "source-freeze.json").read_text())
    for path, expected in freeze["archive_file_sha256"].items():
        assert sha(ROOT / path) == expected, path
    a = Path("/private/tmp/soam-cue-basin-a/reports/cue-basin-a/raw")
    repeats = {}
    for bank in ["PB1-fixture", *(f"PB1-bank{i:02}" for i in range(1, 5))]:
        initial = "CB1-A-F" if bank == "PB1-fixture" else "CB1-A-D"
        left, right = a / initial / (bank + ".json.gz"), a / "CB1-A-V" / (bank + ".json.gz")
        assert left.read_bytes() == right.read_bytes(), bank
        repeats[bank] = sha(left)
    b = Path("/private/tmp/soam-cue-basin-b/reports/cue-basin-b/raw")
    for name in ("masks.json", "erasures.json"):
        assert (b / "CB1-B-F" / name).read_bytes() == (b / "CB1-B-FR" / name).read_bytes(), name
    with (CAMPAIGN / "custody-verification.json").open("x") as handle:
        json.dump({"archive_files_unchanged": len(freeze["archive_file_sha256"]),
                   "A_exact_repeats": repeats, "B_fixture_mask_and_erasure_repeat": True,
                   "new_group_fields": 0, "fits": 0, "builds": 0}, handle, indent=2)


if __name__ == "__main__":
    main()
