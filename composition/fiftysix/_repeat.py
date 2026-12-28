"""Check the two LVI evidence collections or compare two fresh executions."""

import argparse
import json
from hashlib import sha256
from math import isfinite
from pathlib import Path

from ..campaign56 import ARCHIVE, PANELS, REQUIRES

VERIFY = ARCHIVE.with_name("campaign56_verification")
PHYSICAL = ("menuclock", "tripleclock")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(payloads):
    # Same convention as LIV and LV. Bind the exact bytes to the panel name.
    manifest = [
        (name, sha256(data).hexdigest()) for name, data in sorted(payloads.items())
    ]
    return sha256(json.dumps(manifest).encode()).hexdigest()


def inventory(folder, pattern, names):
    files = {f.stem for f in folder.glob(pattern)}
    missing, extra = set(names) - files, files - set(names)
    require(
        folder.is_dir() and not missing and not extra,
        f"{folder}/{pattern} missing {sorted(missing)}, unexpected {sorted(extra)}",
    )


def compare(folder, archive):
    inventory(folder, "*.json", archive)
    for name, expected in archive.items():
        require(
            (folder / f"{name}.json").read_bytes() == expected,
            f"Different bytes for {name} in {folder}",
        )
    return digest(archive)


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


def actual(name, time):
    """Fingerprint reconstructed decisions, ignoring the driver's outer timer."""
    from ._receipts import menus, triples

    payload = json.loads((ARCHIVE / f"{name}.json").read_bytes())
    result = {"menuclock": menus, "tripleclock": triples}[name](time, payload)
    return sha256(canonical(result)).hexdigest()


def check_timings(folder, names, saved):
    if saved:
        times = json.loads(folder.read_bytes())
        require(
            isinstance(times, dict) and set(times) == set(names),
            f"Timing inventory in {folder}",
        )
    else:
        inventory(folder, "*.time", names)
        times = {n: json.loads((folder / f"{n}.time").read_bytes()) for n in names}
    structures = {}
    measured = {}
    for name, data in times.items():
        structures[name] = shape(data)
        require(
            isinstance(data, dict)
            and type(data.get("total")) in (float, int)
            and data["total"] > 0,
            f"Missing duration for {name}",
        )
        if name in PHYSICAL:
            measured[name] = actual(name, data)
    return times, structures, measured


def verify(folders=(), *, record=False, single=()):
    """A is always complete. Only explicit recording can omit names from B."""
    require(__debug__, "Verification requires assertions")
    saved = not folders
    require(not single or record, "--single is only valid with --record")
    receipt = VERIFY / "checks.json"
    if saved:
        require(not record, "Cannot record from saved evidence")
        inventory(VERIFY, "*.json", ("a", "b", "checks"))
        prior = json.loads(receipt.read_bytes())
        single = prior["single"]
        folders = [VERIFY / "a.json", VERIFY / "b.json"]
    else:
        require(len(folders) == 2, "Two result directories required")
        require(not folders[0].samefile(folders[1]), "Same directory supplied twice")
    omitted = set(single)
    require(
        len(single) == len(omitted) and omitted < set(PANELS),
        f"Duplicate, unknown or exhaustive list of single runs: {single}",
    )
    inventory(ARCHIVE, "*.json", PANELS)
    archive = {n: (ARCHIVE / f"{n}.json").read_bytes() for n in PANELS}
    original = {}
    if not saved and not record and receipt.exists():
        original = json.loads(receipt.read_bytes())["physical"]
    summary = {
        "panels": len(PANELS),
        "bytewise": len(PANELS) - len(omitted),
        "single": sorted(omitted),
        "dependencies": {n: list(v) for n, v in REQUIRES.items()},
        "archive": digest(archive),
        "physical": {n: [] for n in PHYSICAL},
        "runs": [],
    }
    files = {}
    first = forms = None
    for label, folder in zip("ab", folders, strict=True):
        expected = {
            n: data for n, data in archive.items() if label == "a" or n not in omitted
        }
        checked = digest(expected) if saved else compare(folder, expected)
        times, fields, measured = check_timings(folder, expected, saved)
        if label == "a":
            first, forms = times, fields
        else:
            for n in expected:
                require(fields[n] == forms[n], f"Different timing fields for {n}")
                require(times[n] != first[n], f"Identical timing records for {n}")
        for n, code in measured.items():
            runs = summary["physical"][n]
            require(code not in runs, f"Repeated physical data for {n}")
            require(
                code not in original.get(n, []),
                f"Archived physical data reused for {n}",
            )
            runs.append(code)
        raw = canonical(times)
        summary["runs"].append(
            {
                "label": label,
                "count": len(expected),
                "archive": checked,
                "times": sha256(raw).hexdigest(),
                "sum_panel_seconds": round(
                    sum(times[n]["total"] for n in sorted(expected)), 3
                ),
            }
        )
        if record:
            files[VERIFY / f"{label}.json"] = raw
    if saved:
        require(canonical(summary) == canonical(prior), "Comparison receipt differs")
    if record:
        VERIFY.mkdir(exist_ok=True)
        files[receipt] = canonical(summary)
        for path, data in files.items():
            path.write_bytes(data)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folders", nargs="*", type=Path, help="Two result folders with timing files"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--measured", action="store_true", help="Show the checked physical fingerprints"
    )
    mode.add_argument(
        "--extract",
        nargs=2,
        metavar=("PANEL", "PASS"),
        help="Print one checked timing record",
    )
    mode.add_argument(
        "--record", action="store_true", help="Save the two original comparisons"
    )
    parser.add_argument(
        "--single",
        nargs="+",
        action="extend",
        choices=PANELS,
        default=[],
        help="Names present only in A when recording. Put this option last.",
    )
    args = parser.parse_args()
    if args.folders and (args.measured or args.extract):
        parser.error("--measured and --extract use saved evidence")
    try:
        result = verify(args.folders, record=args.record, single=args.single)
        if args.measured:
            result = result["physical"]
        elif args.extract:
            name, label = args.extract
            require(label in ("a", "b") and name in PANELS, "Expected PANEL and a or b")
            times = json.loads((VERIFY / f"{label}.json").read_bytes())
            require(name in times, f"No measured pass {label} for {name}")
            result = times[name]
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(canonical(result).decode(), end="")


if __name__ == "__main__":
    main()
