"""Clockwise deadlines and legal reassignments on the actual C3 x C11 action."""

import argparse
import json
from itertools import combinations, product
from math import gcd
from pathlib import Path

from .scroll_field import X
from .scroll_surface import HERE

EDGES = [
    [next(t for t in range(33) if (t % 3, t % 11) == (i, j)) for j in range(11)]
    for i in range(3)
]


def cycles():
    for i, j in combinations(range(3), 2):
        for a, b in combinations(range(11), 2):
            yield EDGES[i][a], EDGES[j][a], EDGES[j][b], EDGES[i][b]
    for i, j, k in product(range(11), repeat=3):
        if len({i, j, k}) == 3:
            yield (
                EDGES[0][i],
                EDGES[1][i],
                EDGES[1][j],
                EDGES[2][j],
                EDGES[2][k],
                EDGES[0][k],
            )


def balance(c, row, shift=0):
    return sum((-1) ** k * row[(x - shift) % 33] for k, x in enumerate(c)) == 0


def sample(c, row):
    a, b, d, g, _, f = c
    R = (0, row[a] - row[b], row[a] - row[b] + row[d] - row[g])
    assert R[2] == row[f] - row[c[-2]]
    C = [-row[t] for t in EDGES[0]]
    C[d % 11] = -R[1] - row[d]
    T = [row[x] + R[x % 3] + C[x % 11] for x in range(33)]
    assert all(not T[q] for q in c) and sum(x != 0 for x in T) == 19
    assert sum(X**j * m for j, m in enumerate(T)) == sum(
        X**j * m for j, m in enumerate(row)
    )
    return T


def uncorrected(c, row):
    a, b, d, g, _, _f = c
    r = [0, row[a] - row[b], row[a] - row[b] + row[d] - row[g]]
    vals = {0: (1, [])}
    for j in range(11):
        x = [row[EDGES[i][j]] + r[i] for i in range(3)]
        valid = [z for z in set(x) if all(x[t % 3] == z for t in c if t % 11 == j)]
        nxt = {}
        for u, (n, s) in vals.items():
            for z in sorted(valid):
                k = u + sum(x) - 3 * z
                p = nxt.get(k, (0, []))[0]
                nxt[k] = (p + n, [*s, z])
        vals = nxt
    if 0 not in vals:
        return 0, []
    n, s = vals[0]
    recipe = [row[i] + r[i % 3] - s[i % 11] for i in range(33)]
    assert sum(recipe) == 0 and sum(v != 0 for v in recipe) == 19
    assert sum(X**j * m for j, m in enumerate(recipe)) == sum(
        X**j * m for j, m in enumerate(row)
    )
    return n, recipe


def summary(term):
    row = term + [0] * (33 - len(term))
    zeros = [c for c in cycles() if balance(c, row)]
    assert all(len(c) == 6 for c in zeros)
    overlaps = [sum(balance(c, row, t) for c in zeros) for t in range(33)]
    good = next((c for c in zeros if balance(c, row, 3)), None)
    bad = next((c for c in zeros if not balance(c, row, 3)), None)
    support = {
        label: sample(c, row) for label, c in (("bad", bad), ("good", good)) if c
    }
    counts = [uncorrected(c, row) for c in zeros]
    return {
        "uncorrected": [sum(n for n, v in counts), max(counts)[1]],
        "balanced": zeros,
        "overlap": overlaps,
        "samples": support,
        "schedules": len(zeros) * 3**8,
    }


def run():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    price = [summary(v["recipe"][0]) for v in data["families"]]
    cells = list(cycles())
    assert len({tuple(sorted(c)) for c in cells}) == 1155
    results = []
    for L in range(20, 34):
        dist, first = min((sum(t < L for t in cell), cell) for cell in cells)
        results.append([L, dist, first])
    designs = [
        [t for t in range(33) if t % 3 and t % 11],
        [t for t in range(33) if bool(t % 3) == bool(t % 11)],
        list(range(32)),
        list(range(33)),
    ]
    for d, H in enumerate(designs, 1):
        assert min(len(set(c) & set(H)) for c in cells) == d
    days = [t for t in range(33) if gcd(t, 33) == 1]
    assert len(days) == 20
    first = [X**j for j in range(33)]
    sums = [sum(first[(j * t) % 33] for t in days) for j in range(33)]
    assert set(sums) == {20, -2, -10, 1}
    return {
        "recipes": price,
        "periods": results,
        "designs": designs,
        "unmarked": [x.n[0] for x in sums],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
