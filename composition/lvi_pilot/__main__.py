"""Recompute the LVI arithmetic and octonion pilots and verify their saved reports."""

import argparse
import json
from pathlib import Path

from . import calibration, circles, guardlength, pentagon, quotients, transport, triples

PANELS = (calibration, circles, guardlength, pentagon, quotients, transport, triples)
ARCHIVE = Path(__file__).resolve().parents[2] / "artifacts" / "campaign56_pilot"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        help="write fresh reports to this directory instead of comparing",
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
    for panel in PANELS:
        name = panel.__name__.split(".")[-1] + ".json"
        data = (
            json.dumps(panel.run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
        ).encode()
        if args.out:
            (args.out / name).write_bytes(data)
            print("wrote", name)
        elif (ARCHIVE / name).read_bytes() != data:
            raise SystemExit(f"verification failed for {name}")
        else:
            print("matched", name)


if __name__ == "__main__":
    main()
