"""Reprice the mixed-lag refusal classes in actual five-address stocks."""

import argparse
import json
from itertools import combinations
from math import gcd
from pathlib import Path

ARCHIVE = Path(__file__).parents[2] / "artifacts"
SELECTED = (0, 1, 5, 12)
CLASSES = ((44, 76), (137,), (201, 288, 343), (10,))
UNIONS = (1032, 343, 137, 423, 1253, 10)


def run():
    from ..fiftynine._binprices import Instrument

    data = json.loads((ARCHIVE / "campaign59/shelves.json").read_text())["optimal"]
    # Reconstruct the quotient maps only. No stock or address search.
    board = Instrument(8)
    slots, classes = board.residues()
    readings = {int(slot): j for j, slot in enumerate(slots)}
    stocks = [stock for stock, _ in data]
    union = sorted(set.union(*map(set, stocks)))
    assert not set(union).intersection(board.physical)
    fail = [[] for _ in stocks]
    matches = []
    for group, names in enumerate(CLASSES):
        for slot in names:
            g = board.index[slot]
            pos = readings[slot]
            values = [int(classes[b, pos]) for b in union]
            receipt = dict(zip(union, values, strict=True))
            picks = []
            for i, stock in enumerate(stocks):
                first = [x for x in stock if gcd(g, receipt[x]) == 1]
                if i == SELECTED[group]:
                    assert not first
                elif i in SELECTED:
                    assert first
                picks.append(first)
            matches.append([slot, g, values, picks])
    for slot, pos in readings.items():
        g = board.index[slot]
        for i, stock in enumerate(stocks):
            r = [int(classes[b, pos]) for b in stock]
            if any(gcd(z, g) == 1 for z in r):
                continue
            hits = [
                [a, b]
                for a, b in combinations(stock, 2)
                if gcd(int(classes[a, pos]), int(classes[b, pos]), g) == 1
            ]
            assert hits
            fail[i].append([slot, g, hits])
    assert [hits for _, hits in data] == fail
    rejects = [[slot for slot, _, _ in x] for x in fail]
    assert all(
        not set(rejects[a]).intersection(rejects[b])
        for a, b in combinations(SELECTED, 2)
    )
    unions = []
    for slot in UNIONS:
        g = board.index[slot]
        pos = readings[slot]
        values = [int(classes[b, pos]) for b in union]
        receipt = dict(zip(union, values, strict=True))
        picks = [[b for b in stock if gcd(g, receipt[b]) == 1] for stock in stocks]
        unions.append([slot, g, values, picks])
    return {
        "menus": stocks,
        "addresses": union,
        "slots": len(readings),
        "rejects": rejects,
        "trials": matches,
        "unions": unions,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
