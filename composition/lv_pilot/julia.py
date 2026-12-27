"""Periodic translated Collatz charts and two jets of the return map."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate, pairwise

from ..liv_pilot.flows import balanced, chart, crossing, lags, velocities

MARKS = ((3, 2), (5, 2))  # twice the coordinates


def compose(jets):
    """Apply germs in chronological order. Pairs are linear and quadratic terms."""
    A, B = 1, 0
    for a, b in jets:
        A, B = a * A, a * B + b * A * A
    return A, B


def oriented(word):
    z = chart(tuple(accumulate(word, initial=1)))
    v = velocities(z)
    assert z[0] == z[-1]
    return v


def read(v, a):
    A, B = compose((a, a * (x - y)) for x, y in v)
    assert A == a ** len(v) and B % A == 0
    return B // A


def switches():
    records = []
    for p in (0, 1):
        centres = chart((1, 2, 14, 28, 29), (0, p, 0, 3))
        edges = list(pairwise((*centres, centres[0])))
        hits = [[crossing(u, v, z) for z in MARKS] for u, v in edges]
        weights = [Q(2) ** (a - b) for a, b in hits]
        A, B = compose((a, 0) for a in weights)
        assert B == 0 and A == Q(2) ** (2 * p - 1)
        records.append(
            {
                "parents": [0, p, 0, 3],
                "centres": centres,
                "open_lags": lags(velocities(centres)),
                "closed_hits": hits,
                "weights": list(map(str, weights)),
                "multiplier": str(A),
            }
        )
    assert records[0]["open_lags"] == records[1]["open_lags"]
    return records


def census(n):
    rows = Counter()
    seen = set()
    joins = set()
    unbased = {}
    cycles = 0
    witness = None
    for w in balanced(n):
        v = oriented(w)
        L = lags(v)
        seen.add(L)
        x = read(v, 2)
        assert read(v, 1) == 0
        rows[x] += 1
        joins.add((L, x))
        if w == min(w[j:] + w[:j] for j in range(len(w))):
            cycles += 1
            coords = tuple(sorted(read(v[j:] + v[:j], 2) for j in range(len(v))))
            if coords in unbased and witness is None:
                witness = [unbased[coords], w, coords]
            unbased[coords] = w
    assert len(joins) == rows.total()
    return {
        "each": n,
        "words": rows.total(),
        "power": len(seen),
        "quadratic": len(rows),
        "largest_class": max(rows.values()),
        "joint": len(joins),
        "cycles": cycles,
        "phase_bags": len(unbased),
        "phase_collision": witness,
        "min": min(rows),
        "max": max(rows),
    }


def ordered():
    pair = []
    for digits in ("116631363", "161316633"):
        w = tuple(map(int, digits))
        z = chart(tuple(accumulate(w, initial=1)))
        v = velocities(z)
        pair.append(
            {
                "word": digits,
                "edges": sorted(pairwise(z)),
                "lags": lags(v),
                "normalized": read(v, 2),
                "return": compose((2, 2 * (x - y)) for x, y in v),
            }
        )
    for k in ("edges", "lags"):
        assert pair[0][k] == pair[1][k]
    assert pair[0]["normalized"] != pair[1]["normalized"]
    return pair


def panel():
    return {
        "switch": switches(),
        "ordered": ordered(),
        "census": [census(n) for n in range(1, 5)],
    }


if __name__ == "__main__":
    print(json.dumps(panel(), sort_keys=True, indent=2))
