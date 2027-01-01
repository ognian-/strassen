"""Classify additive four-circle covers. Check nonlinear covers and carry interventions."""

from itertools import combinations, product
from math import gcd

from ._write import emit

R = range(8)


def linear():
    # Coordinates on the subgroup with a bijective projection to x,y.
    blocks = [
        sum(
            1 << (((x + i) % 8) * 8 + (y + j) % 8)
            for i, j in product((-1, 0, 1), repeat=2)
        )
        for x, y in product(R, repeat=2)
    ]
    winners = []
    for a, b, c, d in product(R, repeat=4):
        z = 0
        for i, j in product((-1, 0, 1), repeat=2):
            z |= blocks[(a * i + b * j) % 8 * 8 + (c * i + d * j) % 8]
        if z.bit_count() == 64:
            peak = max(gcd(x, 8) for x in (a, b, c, d, a * d - b * c))
            winners.append([a, b, c, d, peak])
    return winners


def other(dims):
    # A quotient of rank three. Work with the parities of the four generators.
    pts = list(product(*(range(n) for n in dims)))

    def add(a, b):
        x, y, z = pts[a]
        u, v, w = pts[b]
        return pos[(x + u) % dims[0], (y + v) % dims[1], (z + w) % dims[2]]

    pos = {p: i for i, p in enumerate(pts)}
    by = [[] for _ in range(8)]
    for j, (x, y, z) in enumerate(pts):
        by[x % 2 + 2 * (y % 2) + 4 * (z % 2)].append(j)
    inv = [next(i for i in range(64) if not add(i, j)) for j in range(64)]

    def bits(a, b):
        return sum(
            1 << x for x in {add(u, v) for u in (a, inv[a]) for v in (b, inv[b])}
        )

    pair = [[bits(i, j) for j in range(64)] for i in range(64)]
    tally = 0
    passed = 0
    good = []
    for i, j, k, l in combinations(range(1, 8), 4):
        if i ^ j ^ k ^ l:
            continue
        for a, b, c, d in product(by[i], by[j], by[k], by[l]):
            tally += 1
            if (
                (pair[a][b] | pair[c][d]).bit_count() < 8
                or (pair[a][c] | pair[b][d]).bit_count() < 8
                or (pair[a][d] | pair[b][c]).bit_count() < 8
            ):
                continue
            passed += 1
            S = {0}
            for h in (a, b, c, d):
                S = S | {add(u, v) for u in S for v in (h, inv[h])}
            if len(S) == 64:
                good.append([a, b, c, d])
    return {"parity": tally, "paired": passed, "count": len(good), "example": good[:1]}


def periodic():
    out = []
    for a, b in product(R, repeat=2):
        if a > b:
            continue
        D = [
            sum(
                1 << j
                for j in {
                    ((y + a * i + u) % 8) * 8 + (z + b * i + v) % 8
                    for i, u, v in product((-1, 0, 1), repeat=3)
                }
            )
            for y, z in product(R, repeat=2)
        ]
        hits = [
            [i, j]
            for i, j in combinations(range(1, 64), 2)
            if (D[0] | D[i] | D[j]).bit_count() == 64
        ]
        if hits:
            out.append({"direction": [a, b], "offsets": hits})
    return out


def projections():
    a = [int(i in (1, 4, 7)) for i in R]
    assert [a[i - 1] + a[i] + a[(i + 1) % 8] for i in R] == [2] + [1] * 7
    z = [[3 - x - y + 3 * x * y for x in a] for y in a]
    assert sum(map(sum, z)) == 171
    return {
        "layer": [21 + x for x in a],
        "pairs": z,
        "hit_counts": [
            sum((x - 3 * u + v) % 8 == 0 for u, v in product((-1, 0, 1), repeat=2))
            for x in R
        ],
        "graph_caps": {str(k): 8 * (k - 168) for k in range(171, 193)},
    }


def run():
    return {
        "lines": linear(),
        "Q842": other([8, 4, 2]),
        "Q444": other([4, 4, 4]),
        "periodic": periodic(),
        "five": projections(),
    }


if __name__ == "__main__":
    emit(run)
