"""Replay scope controls and the separate mid-campaign pilots."""

import argparse
import json
from pathlib import Path

from . import (
    bridge,
    bytebook,
    centers,
    chronology,
    cm,
    codes,
    cycles,
    descent,
    edits,
    flows,
    frames,
    punctures,
    shells,
)

BASE = Path(__file__).resolve().parents[2] / "artifacts" / "campaign54_pilot"
PANELS = {
    m.__name__.rsplit(".", 1)[-1]: m.run
    for m in (
        bridge,
        centers,
        chronology,
        cm,
        codes,
        cycles,
        edits,
        descent,
        bytebook,
        flows,
        frames,
        punctures,
        shells,
    )
}


def serialized(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="write a replay directory instead of comparing"
    )
    parser.add_argument(
        "--sibling",
        type=Path,
        help="also verify the pinned Theory 347 exterior algebra",
    )
    parser.add_argument(
        "--only", choices=PANELS, help="limit the core comparison to one panel"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions enabled")
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    tests = {args.only: PANELS[args.only]} if args.only else PANELS.copy()
    if args.sibling:
        tests["theory347"] = lambda: cm.sibling(args.sibling)
    for name, panel in tests.items():
        data = serialized(panel())
        if args.out:
            (args.out / (name + ".json")).write_text(data)
            print("wrote", name)
        else:
            if data != (BASE / (name + ".json")).read_text():
                raise SystemExit(f"{name} changed")
            print("verified", name)


if __name__ == "__main__":
    main()
