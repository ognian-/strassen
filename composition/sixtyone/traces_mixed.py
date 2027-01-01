"""One unimodular calendar with an integral coordinate correction."""

import json
from collections import Counter
from itertools import combinations

from ._write import emit
from .scroll_field import MOD, K, X
from .traces import HERE, SHIFT, echelon, finite_block, restrictions, scrolls

STOCKS = [int(j >= 5) for j in range(10)]


def absolute_determinant(rows):
    a = [row[:] for row in rows]
    n = len(a)
    pivot = 1
    for i in range(n):
        pos = next((j for j in range(i, n) if a[j][i]), None)
        if pos is None:
            return 0
        a[i], a[pos] = a[pos], a[i]
        h = a[i][i]
        for j in range(i + 1, n):
            x = a[j][i]
            for k in range(i + 1, n):
                q, r = divmod(a[j][k] * h - a[i][k] * x, pivot)
                assert not r
                a[j][k] = q
        pivot = h
    return abs(pivot)


def marked_columns():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    delta = sum(i * c * X ** (i - 1) for i, c in enumerate(MOD) if i)

    def coordinates(u):
        assert u.d == 1
        return [*u.n, *([0] * (20 - len(u.n)))]

    columns = []
    for family in data["families"]:
        g = delta * K(*family["u"])
        stock = []
        for j in range(10):
            roots = [g * X ** (3 * j + 11 * k) for k in range(3)]
            assert sum(roots) == 0
            stock.append([coordinates(x) for x in roots])
        columns.append(stock)
    return columns


def race():
    columns = marked_columns()

    def index(stock):
        return absolute_determinant(
            [x for j, k in enumerate(stock) for x in columns[k][j][:2]]
        )

    records = Counter()
    for minus in combinations(range(10), 5):
        d = index([int(j in minus) for j in range(10)])
        records[d] += 1
    assert index(STOCKS) == 1
    return {
        "determinant": index(STOCKS),
        "one_family": [index([k] * 10) for k in range(2)],
        "balanced": sorted(records.items()),
    }


def projected():
    two = [scrolls(k) for k in range(2)]
    profiles = []
    for i, sign in enumerate(STOCKS):
        mine = two[sign][0]
        blocks = [
            finite_block(mine + two[k][2 * (j - i) % 11], 9)
            for j, k in enumerate(STOCKS)
            if j != i
        ]
        for j in range(5):
            cut = [
                {tuple(sorted((v, k))): 1} for v in [j, (j + 2) % 5] for k in range(5)
            ]
            blocks.append(finite_block(mine + cut, 3))
        ranks = restrictions(blocks)
        assert ranks[-1] == 9 * 9 + 3 * 5
        profiles.append(ranks)
    return {
        "simultaneous_ranks": profiles,
        "same_label_mixed_quadratic_quotient": 15 - len(echelon(two[0][0] + two[1][0])),
    }


def run():
    col = [16, 1, -2, 4, -8]
    action = [7 * t % 11 for t in col]
    assert action == [2 * 9**i % 11 for i in range(5)]
    assert all(7 * t % 3 == 1 for t in col)
    residues = [(2 * SHIFT[i] + SHIFT[i - 1]) % 33 for i in range(5)]
    assert residues[1] != 0
    return {
        "minus_positions": [j for j in range(10) if STOCKS[j]],
        "action_mod_11": action,
        "ambient_residues": residues,
        "calendar": race(),
        "restriction": projected(),
    }


if __name__ == "__main__":
    emit(run)
