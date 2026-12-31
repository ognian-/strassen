"""Return an unknown bad address to the physical cap-thirteen tape."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path

from ..fiftyeight.calibrations_joint import past
from .movement_advice import setup

GROUPS = [[0, 21, 3, 8], [4, 16], [14, 23], [18, 11], [24, 12], [26, 13]]


def matching(V, edges):
    @cache
    def best(V):
        if not V:
            return ()
        i, *others = V
        choices = [best(tuple(others))]
        for j in others:
            if (i, j) in edges:
                choices.append(((i, j),) + best(tuple(x for x in others if x != j)))
        return max(choices, key=len)

    return list(best(tuple(V)))


def projected(U, rows):
    assert all(len(r) == len(U) and len({x % 2 for x in r}) == 1 for r in rows)
    # Before comparing two erasures, move to a basis of the equal-parity lattice.
    singular = []
    units = []
    counts = Counter()
    prices = {}
    cols = list(zip(*rows, strict=True))
    for i, j in combinations(range(len(U)), 2):
        u, v = cols[i], cols[j]
        a = gcd(
            *(u[b] * v[c] - v[b] * u[c] for b, c in combinations(range(len(rows)), 2))
        )
        assert a % 2 == 0
        counts[a // 2] += 1
        prices[U[i], U[j]] = a // 2
        if not a:
            singular.append((U[i], U[j]))
        if a == 2:
            units.append((U[i], U[j]))
    assert all(gcd(*c) == 1 for c in cols)
    classes = Counter(min(c, tuple(-x for x in c)) for c in cols)
    assert sum(v * (v - 1) // 2 for v in classes.values()) == len(singular)
    # A single six-letter disclosure with two late maps per letter.
    assert sorted(x for v in GROUPS for x in v) == U
    for g in GROUPS:
        assert all(prices[p] for p in combinations(sorted(g), 2))
    late = [
        [prices[tuple(sorted(g[j : j + 2]))] for j in range(0, len(g), 2)]
        for g in GROUPS
    ]
    assert late == [[1, 1], [1], [1], [2], [2], [2]]
    return {
        "indices": sorted(counts.items()),
        "largest_class": max(classes.values()),
        "collision": singular[:1],
        "unit_matching": matching(U, set(units)),
        "rational_matching": matching(U, set(combinations(U, 2)) - set(singular)),
    }


def run():
    S, U = setup()
    old = past(60, "movement_advice")
    assert old["U"] == U
    record = [
        (-1, -1),
        (-1, 3),
        (-1, -1),
        (-1, 1),
        (-3, 1),
        (-3, 1),
        (-3, 1),
        (-1, -1),
        (-1, 1),
        (-1, -1),
        (-3, -1),
        (-1, 1),
        (-1, -1),
        (-1, -1),
    ]
    result = []
    for entry, rec in zip(past(57, "erased")["ends"], old["orders"], strict=True):
        a, b = rec["ordered"]
        root = tuple(entry["order"]), entry["height"]
        variants = []
        for i, (l, r) in enumerate(((a, b), (b, a))):
            route = l + l[::-1] + r
            state = root
            new = []
            for j, u in enumerate(route):
                _, p, h, m = next(k for k in S.children(*state) if k[0] == u)
                state = p, h
                if j == 3:
                    assert state == root
                new.append([m.values[x] for x in U])
            seen = new[:2] + new[4:]
            v = rec["prefix_values"]
            assert seen == v[2 * i :] + v[: 2 * i]
            assert not any(seen[0] + seen[2])
            assert not any(new[2] + new[3])
            # Compare the chronological projection after undoing the visit order.
            assert all(
                min((x, y), (-x, -y)) == w
                for x, y, w in zip(v[1], v[3], record, strict=True)
            )
            variants.append(
                {
                    "route": route,
                    "outward": projected(U, seen),
                    "all": projected(U, new),
                    "return": new[2:4],
                }
            )
        result.append(variants)
    return {"disclosure": GROUPS, "orders": result}


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
