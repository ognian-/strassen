"""Changing a request, a prefix or the seat in the original four-by-four experiment."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from composition.sixty.seatcode import MASKS, Board

from .issued_seats import detail

STRAIGHT = ((0, 1, 7, 10), (2, 3, 5, 12), (4, 9, 11, 15), (6, 8, 13, 14))
EDITED = ((2, 3, 6, 8, 12), (0, 5, 7, 14), (1, 10, 15), (4, 9, 11, 13))
PATCH = [*range(264, 272), *range(776, 784)]


def cost(b, tables, groups):
    masks = [sum(1 << j for j in g) for g in groups]
    return detail(tables, [1] * 16, b.index, masks, 4)


def run():
    b = Board()
    assert b.index[0] == 0 and b.index.count(0) == 1
    old = [[t for t in MASKS if b.first[t] == i] for i in range(16)]
    current = [r.copy() for r in old]
    for t in PATCH:
        k = 9 if t < 700 else 15
        assert b.served[k] >> t & 1
        current[8].remove(t)
        current[k].append(t)
    tables = [b.allowed(r) for r in current]
    assert all(t and all(t) for t in tables)
    # Any return to the original row keeps its fifth site at 64.
    for t in PATCH:
        assert b.allowed(current[8] + [t])[4] == 4
    direct = cost(b, tables, STRAIGHT)
    edit = cost(b, tables, EDITED)
    assert direct["paid"] == {0: 1} and direct["changed"] == []
    assert edit["paid"] == {} and len(edit["changed"]) == 1
    # Lower bound even for a free partition of the row labels, with
    # all other requests fixed, if one or more patch entries remain on 8.
    fixed = [b.allowed([t for t in r if t not in PATCH]) for r in old]
    fixed[8] = tuple(4 if i == 4 else x for i, x in enumerate(fixed[8]))
    good = {}
    for group in combinations(range(16), 4):
        price = sum(
            b.index.count(c)
            * min(sum(not (fixed[i][c] & s) for i in group) for s in (1, 2, 4))
            for c in range(6)
        )
        if price <= 1:
            good[sum(1 << i for i in group)] = price

    def split(rest, n):
        if not rest:
            return []
        low = rest & -rest
        for g, p in good.items():
            if g & low and not g & ~rest and p <= n:
                r = split(rest ^ g, n - p)
                if r is not None:
                    return [g, *r]
        return None

    relaxed = split(65535, 1)
    return {
        "actual": tables,
        "direct": direct,
        "edit": edit,
        "relaxed": fixed,
        "small_groups": len(good),
        "relaxed_solution": relaxed,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
