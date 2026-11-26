"""Stratified counts from sealed A evidence. Reads no NPZ matrices or weights."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path


def counts():
    return {"clean_fixed": 0, "memories": 0, "coordinates": {
        kind: collections.Counter() for kind in ("distinguishing", "shared")}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--pb1", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    hashes = json.loads(args.trace.read_bytes())["input_sha256"]
    result = {"all": counts(), "banks": {}}
    for filename, seal in sorted(hashes.items()):
        raw = (args.raw_dir / filename).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == seal
        data = json.loads(gzip.decompress(raw))
        root = data["root"]
        bank = counts()
        result["banks"][root] = bank
        for member in data["members"].values():
            for target in (bank, result["all"]):
                target["memories"] += 1
                target["clean_fixed"] += int(member["fixed"])
                for r in member["coordinates"]:
                    label = r["clean_coordinate"] + " / " + r["erased_outcome"]
                    kind = "distinguishing" if r["distinguishing"] else "shared"
                    target["coordinates"][kind][label] += 1
        receipt_bytes = (args.pb1 / "shared" / root / "receipt.json").read_bytes()
        assert hashlib.sha256(receipt_bytes).hexdigest() == data["receipt_sha256"]
        receipt = json.loads(receipt_bytes)
        bank["storage"] = {"archived_arrays_bytes": receipt["arrays_bytes"],
                           "input_archive_file_bytes": {name: receipt["artifacts"][name]["bytes"]
                               for name in ("parameters.npz", "evaluator.npz")},
                           "diagnostic_compressed_file_bytes": len(raw),
                           "active_state_bytes_per_trajectory": 16*4*8,
                           "fields_bytes_per_visit": 4*8}
    assert len(result["banks"]) == 4 and result["all"]["memories"] == 64
    assert sum(result["all"]["coordinates"]["distinguishing"].values()) == 256
    assert sum(result["all"]["coordinates"]["shared"].values()) == 768
    with args.output.open("x") as f:
        json.dump(result, f, sort_keys=True, allow_nan=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
