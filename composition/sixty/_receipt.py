"""Record only after every archived output matches two saved executions."""

import argparse
import json
from pathlib import Path

from ..campaign60 import ARCHIVE, INPUTS, RECEIPT, digest, invocation


def build(first, second):
    if len({p.resolve() for p in (first, second, ARCHIVE)}) != 3:
        raise ValueError("use two separate replay trees")
    names = sorted(x.stem for x in ARCHIVE.glob("*.json"))
    if not INPUTS.issubset(names) or len(names) <= len(INPUTS):
        raise ValueError("missing inputs or no results")
    checks = {}
    copies = {"a": [], "b": []}
    for name in names:
        path = ARCHIVE / f"{name}.json"
        checks[name] = digest(path)
        json.loads(path.read_bytes())
        if name in INPUTS:
            continue
        invocation(name, first, first, first)
        paths = [first / path.name, second / path.name]
        if paths[0].samefile(paths[1]):
            raise ValueError(f"{name} has only one copy")
        for (group, matched), p in zip(copies.items(), paths, strict=True):
            if p.samefile(path):
                raise ValueError(f"{group} reuses the archive file for {name}")
            if digest(p) != checks[name]:
                raise ValueError(f"mismatch on {group} for {name}")
            matched.append(name)
    return {"sha256": checks, "inputs": sorted(INPUTS), **copies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    data = build(args.first, args.second)
    body = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(body)
    elif body != RECEIPT.read_text():
        raise ValueError("verification record differs from the archive")
    print(f"Matched {len(data['a'])} tables in both executions")


if __name__ == "__main__":
    main()
