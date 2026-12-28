"""Replay the first-return assessment or write a fresh copy under --out."""

import argparse
import json
from pathlib import Path

from . import boundary, calendar, loops

ARCHIVE = Path(__file__).resolve().parents[2] / "artifacts" / "campaign57_pilot"


def run():
    result = {}
    for n in (36, 60, 70):
        clock = calendar.Clock(n)
        result[n] = {
            "support": calendar.layer_panel(clock),
            "durations": calendar.calendar_panel(clock),
            "boundaries": boundary.boundary_panel(clock),
            "lattices": calendar.averaging_panel(clock),
        }
    return {
        "clocks": result,
        "initial_interval": calendar.interval_panel(64),
        "tree_one_cycle_full": {p: boundary.prime_panel(p) for p in (2, 3, 5, 7, 11)},
        "primitive": boundary.primitive(),
        "mixed_population": boundary.mixed_population(),
        "five_edges": boundary.closure_records(),
        "second_loop": boundary.second_loop(),
        "loops": loops.run(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="directory for the report")
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    data = (
        json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    name = "calendar.json"
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
        (args.out / name).write_bytes(data)
        print("wrote", args.out / name)
    elif data != (ARCHIVE / name).read_bytes():
        raise SystemExit(f"verification failed for {name}")
    else:
        print("matched", name)


if __name__ == "__main__":
    main()
