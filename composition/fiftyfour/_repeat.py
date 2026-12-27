"""Check fresh LIV runs or their saved comparison receipts."""

import argparse
import json
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import median

from ..campaign54 import ARCHIVE, PANELS
from ._repeat_physical import MEASURED, checked, metrics, quotes, require, same

REPEAT = ARCHIVE.with_name("campaign54_repeat")
VERIFY = ARCHIVE.with_name("campaign54_verification")
# These are time sidecars. The main payload for each is still compared bytewise.
RECEIPTS = (
    "centroid",
    "compatible",
    "fillings",
    "filtering",
    "founders",
    "incoming",
    "levels",
    "metric",
    "perturb",
    "portraits",
    "readflags",
    "refunds",
    "saving",
    "slices",
    "speed",
    "spr",
    "threearms",
    "turning",
    "visits",
)


def inventory(folder, pattern, names):
    files = {f.stem for f in folder.glob(pattern)}
    missing, extra = set(names) - files, files - set(names)
    require(
        not missing and not extra,
        f"{folder}/{pattern} missing {sorted(missing)}, unexpected {sorted(extra)}",
    )


def shape(value):
    if isinstance(value, dict):
        return {k: shape(v) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v) for v in value]
    require(
        type(value) in (float, int) and isfinite(value) and value >= 0,
        f"Invalid measurement {value!r}",
    )
    return type(value).__name__


def timing(panel, data, reference=None):
    form = shape(data)
    require(
        isinstance(data, dict) and data.get("total", 0) > 0,
        f"Missing duration for {panel}",
    )
    if reference is not None:
        require(form == shape(reference), f"Changed timing fields for {panel}")
    if panel == "slices" and reference is not None:
        for key in data:
            if key.isdigit():
                require(
                    data[key][1] == reference[key][1], f"Different proof count at {key}"
                )
    if panel == "centroid":
        for key, case in data.items():
            if key == "total":
                continue
            raw = case["raw"]
            require(len(raw) == 9, f"Missing CPU samples at {key}")
            expected = [
                median(raw[3 * j + (k - j) % 3] for j in range(3)) for k in range(3)
            ]
            same(case["cpu"], expected, f"Incorrect CPU medians at {key}")
    if panel == "filtering":
        for key, case in data.items():
            if not isinstance(case, dict):
                continue
            for name in ("BLOCKS", "PROJECT", "ADAPT", "CENTER", "DIRECT"):
                for column in zip(*case[name], strict=True):
                    require(
                        sorted(column) == list(column),
                        f"Unordered clocks at {key}/{name}",
                    )
            for name in ("eight", "filter"):
                if name in case:
                    t = case[name]
                    for axis in ("cpu", "wall"):
                        require(
                            t["compile_" + axis]
                            <= t["fill_" + axis]
                            <= t["trace_" + axis],
                            f"Unordered {axis} at {key}/{name}",
                        )
    return form


def compare_physical(folder, stable):
    current = checked(folder)
    for name in stable:
        same(
            stable[name],
            current[name],
            f"Changed counters or workload in {folder}/{name}",
        )


def controls():
    inventory(REPEAT, "*.json", (*MEASURED, *RECEIPTS))
    stable = checked(ARCHIVE)
    compare_physical(REPEAT, stable)
    receipts = {}
    for name in RECEIPTS:
        data = json.loads((REPEAT / (name + ".json")).read_bytes())
        timing(name, data)
        receipts[name] = data
    return stable, receipts


def digest(payloads):
    # Bind names, lengths via individual digests, and exact bytes.
    manifest = [
        (name, sha256(data).hexdigest()) for name, data in sorted(payloads.items())
    ]
    return sha256(json.dumps(manifest).encode()).hexdigest()


def read_timings(folder, names, saved):
    if saved:
        times = json.loads((folder / "seconds.json").read_bytes())
        require(set(times) == set(names), f"Incomplete timing records in {folder}")
        return times
    inventory(folder, "*.time", names)
    return {p: json.loads((folder / (p + ".time")).read_bytes()) for p in names}


def verify(folders, *, saved=False, record=False):
    """Only save results after validating both runs against the same archive."""
    names = PANELS
    inventory(ARCHIVE, "*.json", names)
    stable, receipts = controls()
    if record or saved:
        require(len(folders) == 2, "Two fresh runs required")
    archive = {p: (ARCHIVE / (p + ".json")).read_bytes() for p in names}
    ordinary = set(names) - set(MEASURED)
    summary = {
        "panels": len(names),
        "bytewise": len(ordinary),
        "measured": sorted(MEASURED),
        "archive": digest(archive),
        "repeat_archive": digest(
            {f.stem: f.read_bytes() for f in REPEAT.glob("*.json")}
        ),
        "first": metrics(ARCHIVE),
        "repeat": metrics(REPEAT),
        "runs": [],
    }
    distinct = [ARCHIVE, REPEAT]
    timing_forms = None
    copies = {}
    for j, folder in enumerate(folders):
        inventory(folder, "*.json", (*MEASURED, "seconds") if saved else names)
        for previous in distinct:
            for p in MEASURED:
                filename = p + ".json"
                require(
                    (previous / filename).read_bytes()
                    != (folder / filename).read_bytes(),
                    f"Identical measurement in {previous} and {folder} for {p}",
                )
        distinct.append(folder)
        payloads = archive.copy() if saved else {}
        for p in MEASURED if saved else names:
            payloads[p] = (folder / (p + ".json")).read_bytes()
            if p in ordinary:
                require(
                    payloads[p] == archive[p], f"Changed bytes in {folder}/{p}.json"
                )
        compare_physical(folder, stable)
        times = read_timings(folder, names, saved)
        forms = {p: timing(p, times[p], receipts.get(p)) for p in names}
        if timing_forms is not None:
            require(forms == timing_forms, "Different duration fields across the runs")
        timing_forms = forms
        seconds = (
            json.dumps(times, sort_keys=True, allow_nan=False, indent=2) + "\n"
        ).encode()
        info = {
            "payloads": digest(payloads),
            "seconds": sha256(seconds).hexdigest(),
            "sum_panel_seconds": round(
                sum(times[p]["total"] for p in sorted(names)), 3
            ),
            "metrics": metrics(folder),
        }
        summary["runs"].append(info)
        if record:
            out = VERIFY / ("a", "b")[j]
            copies[out / "seconds.json"] = seconds
            for p in MEASURED:
                copies[out / (p + ".json")] = payloads[p]
    summary["post_hoc"] = quotes(distinct)
    report = VERIFY / "checks.json"
    if saved:
        same(summary, json.loads(report.read_bytes()), "The comparison receipt differs")
    if record:
        copies[report] = (json.dumps(summary, indent=2) + "\n").encode()
        for name, data in copies.items():
            name.parent.mkdir(parents=True, exist_ok=True)
            name.write_bytes(data)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folders", nargs="*", type=Path, help="Fresh results with .time sidecars"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--measured", action="store_true", help="Only the original two measured passes"
    )
    mode.add_argument(
        "--record",
        action="store_true",
        help="Replace comparison receipts from two complete fresh runs",
    )
    args = parser.parse_args()
    if args.measured:
        if args.folders:
            parser.error("--measured reads the archived pair only")
        controls()
        print(
            f"Checked {len(MEASURED)} measured pairs and {len(RECEIPTS)} timing receipts"
        )
        return
    if args.record and len(args.folders) != 2:
        parser.error("--record needs two fresh result directories")
    saved = not args.folders
    folders = args.folders or [VERIFY / "a", VERIFY / "b"]
    result = verify(folders, saved=saved, record=args.record)
    mode = "saved" if saved else "fresh"
    print(
        f"{len(folders)} {mode} comparisons, {result['panels']} panels each, "
        f"{result['bytewise']} bytewise and {len(MEASURED)} with measured decisions and clocks"
    )


if __name__ == "__main__":
    main()
