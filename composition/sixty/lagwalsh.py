"""Reconstruct the five-cycle from disjoint replies and test actual Walsh addresses."""

import argparse
import json
from itertools import combinations as choose
from itertools import permutations
from pathlib import Path

from .lagstock import ARCHIVE


def edge(i):
    return 1 << (i % 5) | 1 << ((i + 1) % 5)


def schedules():
    """Second pairs in order of a fixed first cycle."""
    all_pairs = [b for b in range(32) if b.bit_count() == 2]

    def visit(order):
        if len(order) == 5:
            if not order[0] & order[-1]:
                yield order
            return
        for t in all_pairs:
            if not order or not t & order[-1]:
                yield from visit([*order, t])

    return list(visit([]))


def runs(cycle, diagonals, offers, menus):
    result = []
    # Five independent labels are necessary to beat 50 by lagfive.py.
    assignments = []
    for order in permutations(menus):
        hits = {}
        for i, j in choose(range(5), 2):
            hits[1 << i | 1 << j] = offers[order[i]] & offers[order[j]]
        assignments.append((hits, order))
    for k in range(6):
        for extra in choose(diagonals, k):
            available = [*cycle, *extra]
            best = (50, ())
            for hits, order in assignments:
                good = 0
                for request in available:
                    good |= hits[request]
                if good.bit_count() > best[0]:
                    best = (good.bit_count(), order)
            result.append([list(extra), *best])
    return result


def law(row, col):
    masks = [
        sum(((v & s).bit_count() % 2) << j for j, s in enumerate(col))
        for v in range(16)
    ]
    adjacent = [row[i] ^ row[(i + 1) % 5] for i in range(5)]
    diagonals = [row[i] ^ row[(i + 2) % 5] for i in range(5)]
    assert sorted([*row, *adjacent, *diagonals]) == list(range(1, 16))
    assert sorted(masks) == [v for v in range(32) if v.bit_count() % 2 == 0]
    assert all(masks[t].bit_count() == 4 for t in adjacent)
    assert all(any(e & masks[v] == e for e in map(edge, range(5))) for v in adjacent)
    assert all(
        masks[t].bit_count() == 2 and masks[t] not in map(edge, range(5))
        for t in diagonals
    )
    return masks, adjacent, diagonals


def run():
    old = json.loads((ARCHIVE / "campaign59/pentagon.json").read_text())
    row, col = old["r"], old["s"]
    masks, adjacent, diagonals = law(row, col)
    # The reverse basis uses the order r_0,r_3,r_1,r_4,r_2 to recover E_i.
    code = [[row[3 * i % 5], row[i]] for i in range(5)]
    assert [[masks[a], masks[b]] for a, b in code] == [
        [edge(i), edge(2 * i)] for i in range(5)
    ]
    words = schedules()
    cycle = set(map(edge, range(5)))
    same = [t for t in words if set(t) == cycle]
    all_cycles = {tuple(sorted(t)) for t in words}
    assert sorted(same) == sorted(
        [edge(a + d * i) for i in range(5)] for a in range(5) for d in (-2, 2)
    )
    assert len(words) == 120 and len(all_cycles) == 12
    assert all(
        len(set(t)) == 5 and all(sum(x >> j & 1 for x in t) == 2 for j in range(5))
        for t in words
    )
    menus = json.loads((ARCHIVE / "campaign60/lagfive.json").read_text())["report"][
        "menus"
    ]
    physical = json.loads((ARCHIVE / "campaign60/upgrade.json").read_text())["first"][
        "reserve"
    ]["served_masks"]
    table = runs(sorted(cycle), [masks[t] for t in diagonals], physical, menus)
    labels = [[[masks.index(v) for v in a], r, b] for a, r, b in table]
    return {
        "r": row,
        "s": col,
        "pair_masks": masks,
        "adjacent": adjacent,
        "diagonal": diagonals,
        "optimal_code": code,
        "fixed_cycle": same,
        "free": len(words) * len(all_cycles),
        "offers": labels,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
