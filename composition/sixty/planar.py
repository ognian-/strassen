"""Joint pivots, disclosure, and implementation on physical Catalan populations."""

import argparse
import json
from pathlib import Path

from . import planar_angles, planar_bits, planar_flats
from .planar_receiver import Board, cost, nearest, past


def panel(p, data):
    B = Board(p, data["physical"])
    assert B.n == data["n"]
    i = B.index.index(max(B.index))
    new = cost(B, i, p == 6)
    best = cost(B, data["best"][0], p == 6)
    return {
        "p": p,
        "n": B.n,
        "bound": B.h,
        "round": B.round,
        "merge": [nearest(B.G, B.H, B.d, B.index, units) for units in (False, True)],
        "flats": planar_flats.study(B),
        "angles": planar_angles.optimum(B.G, B.H),
        "bills": planar_bits.prices(B, data, new, best),
    }


def run():
    data = past(59, "binprices")
    return [panel(p, data[p - 6]) for p in (6, 7, 8)]


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
