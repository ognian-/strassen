"""Verify independent runs of Campaign LV or check their saved receipts."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from ..campaign55 import ARCHIVE, PANELS, REQUIRES
from ..fiftyfour._repeat import digest, inventory, shape
from ..fiftyfour._repeat_physical import require, same
from ._deployment import async_prices, display, exchange

VERIFY = ARCHIVE.with_name("campaign55_verification")
REPLAY = ARCHIVE.with_name("campaign55_replay")
PHYSICAL = {"predecessors": exchange, "quotes": display, "mailquotes": async_prices}


def canonical(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(folder, key, extension="json"):
    return (folder / f"{key}.{extension}").read_bytes()


def actual(case, data):
    require(data["total"] > 0, f"Missing duration for {case}")
    z = PHYSICAL[case](data, json.loads(read(ARCHIVE, case)))
    return sha256(canonical(z)).hexdigest()


def check_timings(folder, names, saved):
    if saved:
        times = json.loads(folder.read_bytes())
        same(sorted(times), sorted(names), "timed inventory")
    else:
        inventory(folder, "*.time", names)
        times = {name: json.loads(read(folder, name, "time")) for name in names}
    measured = {}
    structures = {}
    for name in names:
        data = times[name]
        require(
            isinstance(data, dict) and data.get("total", 0) > 0,
            f"Missing duration for {name}",
        )
        if name in PHYSICAL:
            measured[name] = actual(name, data)
        else:
            structures[name] = shape(data)
    return times, structures, measured


def snapshots():
    keys = [f"{name}.{run}" for name in PHYSICAL for run in "ab"]
    inventory(REPLAY, "*.json", keys)
    checks = {}
    for name in PHYSICAL:
        checks[name] = [
            actual(name, json.loads(read(REPLAY, f"{name}.{run}"))) for run in "ab"
        ]
        require(len(set(checks[name])) == 2, f"Duplicate physical pass for {name}")
    return checks


def compare(folder, archive):
    inventory(folder, "*.json", archive)
    results = {}
    for name, expected in archive.items():
        data = read(folder, name)
        require(data == expected, f"Different bytes for {name} in {folder}")
        results[name] = data
    return digest(results)


def verify(folders=(), *, record=False):
    """Check all panels, including original and fresh physical decisions."""
    saved = not folders
    if record or saved:
        require(not record or not saved, "Cannot write from saved receipts")
        if saved:
            folders = [VERIFY / f"{label}.json" for label in "ab"]
        require(len(folders) == 2, "Recording requires two complete runs")
    inventory(ARCHIVE, "*.json", PANELS)
    archive = {name: read(ARCHIVE, name) for name in PANELS}
    original = snapshots()
    current = {
        "bytewise": len(archive),
        "dependencies": {k: list(v) for k, v in REQUIRES.items()},
        "archive": digest(archive),
        "physical": original,
        "raw": digest({p.stem: p.read_bytes() for p in REPLAY.glob("*.json")}),
        "runs": [],
    }
    known = {name: set(rows) for name, rows in original.items()}
    files = {}
    forms = None
    for i, folder in enumerate(folders):
        match = current["archive"] if saved else compare(folder, archive)
        times, structure, measured = check_timings(folder, PANELS, saved)
        if forms is not None:
            same(forms, structure, "Timing fields")
        forms = structure
        for key, d in measured.items():
            require(d not in known[key], f"Repeated physical data for {key}")
            known[key].add(d)
        raw = canonical(times)
        current["runs"].append(
            {
                "archive": match,
                "times": sha256(raw).hexdigest(),
                "sum_panel_seconds": round(sum(times[n]["total"] for n in PANELS), 3),
                "physical": measured,
            }
        )
        if record:
            files[VERIFY / ("ab"[i] + ".json")] = raw
    receipt = VERIFY / "checks.json"
    if saved:
        same(current, json.loads(receipt.read_bytes()), "Comparison receipt")
    if record:
        files[receipt] = canonical(current)
        VERIFY.mkdir(exist_ok=True)
        for path, data in files.items():
            path.write_bytes(data)
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folders", nargs="*", type=Path, help="Fresh result folders with timing files"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--measured",
        action="store_true",
        help="Check the original physical observations only",
    )
    mode.add_argument(
        "--record",
        action="store_true",
        help="Save receipts after checking two fresh runs",
    )
    args = parser.parse_args()
    if args.measured and args.folders:
        parser.error("--measured reads the archived pair only")
    if not __debug__:
        parser.error("Verification requires assertions")
    output = snapshots() if args.measured else verify(args.folders, record=args.record)
    print(canonical(output).decode(), end="")


if __name__ == "__main__":
    main()
