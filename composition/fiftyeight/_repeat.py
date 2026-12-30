"""Verify the LVIII archive or record byte comparisons with saved panel runs."""

import json
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from ..campaign58 import ARCHIVE, ORDER, PANELS, REQUIRES

RECEIPT = ARCHIVE.with_name("campaign58_verification") / "inventory.json"


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def archive():
    if {p.stem for p in ARCHIVE.glob("*.json")} != set(PANELS):
        raise ValueError("panel and archive names differ")
    index = {}
    for name in ORDER:
        if not set(REQUIRES.get(name, ())) <= index.keys():
            raise ValueError(f"{name} appears before a prerequisite")
        data = (ARCHIVE / f"{name}.json").read_bytes()
        json.loads(data)
        index[name] = sha256(data).hexdigest()
    return index


def compare(folder, expected):
    missing = []
    staged = []
    exact = []
    for name, checksum in expected.items():
        path = folder / f"{name}.json"
        if not path.is_file() or not path.stat().st_size:
            missing.append(name)
            continue
        if sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"mismatch for {path.name} in {folder}")
        time = path.with_suffix(".time")
        if time.is_file() and json.loads(time.read_text()).get("staged"):
            staged.append(name)
        exact.append(name)
    return {
        "matched": sorted(exact),
        "missing": sorted(missing),
        "staged": sorted(staged),
    }


def check():
    data = json.loads(RECEIPT.read_bytes())
    if data["sha256"] != archive():
        raise ValueError("published results changed")
    for group in ("a", "b"):
        g = data[group]
        if sorted(g["matched"] + g["missing"]) != sorted(PANELS):
            raise ValueError(f"incomplete receipt {group}")
        if not set(g["staged"]) <= set(g["matched"]):
            raise ValueError("unmatched staged output")
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--record", nargs=2, type=Path, metavar=("A", "B"))
    args = parser.parse_args()
    if args.record:
        a, b = args.record
        if len({a.resolve(), b.resolve(), ARCHIVE.resolve()}) != 3:
            parser.error("use two distinct replay trees outside the archive")
        records = archive()
        RECEIPT.write_bytes(
            encoded(
                {"sha256": records, "a": compare(a, records), "b": compare(b, records)}
            )
        )
    data = check()
    print(len(data["sha256"]), "archive panels")
    for group in ("a", "b"):
        g = data[group]
        print(
            group,
            len(g["matched"]),
            "matches,",
            len(g["staged"]),
            "marked staged. Missing",
            g["missing"],
        )


if __name__ == "__main__":
    main()
