"""The index, translated phases, a replacement directory and two contacts on one lane."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations, pairwise, product
from math import comb
from operator import xor
from pathlib import Path

from composition.sixty.instruments_turn import (
    balanced,
    chain,
    lanes,
    ledger,
    probability,
)


def panel(d, h=0):
    # Return two rows at each of four real index labels.
    if d == 1:
        V = [[0, i % 2, i // 2] for i in range(4) for _ in range(2)]
        return V, [[0], [1]] * 4
    if d == 2 and h == 0:
        V = [
            [(i & j).bit_count() % 2 for j in range(4)]
            for i in range(4)
            for _ in range(2)
        ]
        return V, [[0, 0], [1, 1]] * 4
    if d == 2:
        V = [[0] * 5, [1] * 4 + [0]]
        for i in (1, 2, 3):
            y = [int(j in (0, i)) for j in range(4)]
            V.extend((y + [0], [1 - z for z in y] + [0]))
        return V, [[0]] * 8
    Z = (d + 1) // 2
    b = Z % 2
    a = (Z - 3 * b) // 2
    U = [[(i & j).bit_count() % 2 for j in range(8)] for i in range(8)]
    L = [[0] * 12] + [
        [0] + [int((i - j) % 11 not in (1, 3, 4, 5, 9)) for j in range(11)]
        for i in range(7)
    ]
    V = [(a * u + b * v)[: 2 * d + (d % 2)] for u, v in zip(U, L, strict=True)]
    return V, [[]] * 8


def protected():
    records = []
    for d in range(1, 33):
        for h in range(1 + int(d == 2)):
            V, T = panel(d, h)
            n = len(V[0])
            assert n == 2 * d + (d % 2) + h
            for i, j in combinations(range(8), 2):
                U, W = (V[i], V[j]) if i // 2 != j // 2 else (V[i] + T[i], V[j] + T[j])
                num = sum(a != b for a, b in zip(U, W, strict=True))
                assert min(num, len(U) - num) >= d
            records.append([d, n, len(T[0])])
    return records


def shifted():
    samples = []
    for r in range(2, 18):
        for n in (2 * r, 2 * r + 1, 2 * r + 2):
            sets = [{(i + j) % n for j in range(r)} for i in range(n)]
            for k in range(1, 5):
                if n == 2 * r:
                    assert not sets[0] & sets[r]
                    continue
                x = (
                    [k] * n
                    if n == 2 * r + 1
                    else [
                        k // 2 + (k % 2) * (i not in range(0, (r + 1) // 2 * 2, 2))
                        for i in range(n)
                    ]
                )
                d = min(
                    min(w, sum(x) - w)
                    for a, b in combinations(sets, 2)
                    for w in [sum(x[t] for t in a ^ b)]
                )
                assert d == k
                samples.append([r, n, k, sum(x)])
    return samples


def books(n):
    assert n % 3 == 0 and n >= 6
    D = [((1 << n) - 1) ^ (1 << i) for i in range(n)]
    B = {0}
    p = 0
    for i in range(0, n, 3):
        q = D[i : i + 3]
        B.update(p ^ reduce(xor, z, 0) for r in (1, 2, 3) for z in combinations(q, r))
        p ^= reduce(xor, q)
    assert len(B) == 7 * n // 3 + 1 - (n % 2)
    for i, d in enumerate(D):
        for b in (0, 1):
            pairs = [
                (x, x ^ d) for x in B if x >> i & 1 == b and x ^ d in B and x < x ^ d
            ]
            assert len(pairs) >= 2 and len(set(pairs[0] + pairs[1])) == 4
    return sorted(B)


def count(m, g, h, touch):
    if not m:
        return 0
    z = comb(m + g - 1, g) * comb(m + h - 1, h)
    if not touch:
        return z
    a, b = divmod(z * comb(g + h, g) * (m * (g + h) + g * h), m * (g + h))
    assert not b
    return a


def inside(m, g, h, touch):
    P = (1, -1)
    Q0 = (2 if touch else 3, -1)
    out = (Q0[0] + 1, -1)
    path = chain(P, [0] * (out[0] - P[0]))
    F = Counter()
    for V, c in ((path, m), (chain(P, [2, 0, 1]), g), (chain(Q0, [2, 0, 1]), h)):
        for edge in pairwise(V):
            F[edge] += c
    A = tuple(F)

    def visit(Y, X):
        if len(Y) == m:
            if not any(F.values()):
                yield Y
            return
        for u, w in A:
            if u == X[-1] and F[u, w]:
                F[u, w] -= 1
                if w == out:
                    yield from visit(Y + [X + [w]], [P])
                else:
                    yield from visit(Y, X + [w])
                F[u, w] += 1

    items = list(visit([], [P]))
    assert len(items) == count(m, g, h, touch)
    for j in range(1, m + 1):
        for S in combinations(range(m), j):
            assert sum(all(Y[i] == path for i in S) for Y in items) == count(
                m - j, g, h, touch
            )
    return items, path, Q0


def routes(m, g, h, touch):
    V, loop = lanes(1)
    exp = ledger(V, loop, m, g)
    B, lane, q = inside(m, g, h, touch)
    for e in pairwise(chain(q, [2, 0, 1])):
        exp[e] += h
    cells = Counter()
    clear = Counter()
    for S in product(balanced(m), repeat=3):
        X = tuple(
            sum(a > b for a, b in zip(u, v, strict=True))
            for u, v in pairwise((*S, S[0][1:] + S[0][:1]))
        )
        for Y in B:
            k = 0
            W = [(0, 0)]
            for t in range(2 * m):
                for i, opts in enumerate(V):
                    path = opts[1 - S[i][t]]
                    if not i and not S[i][t]:
                        path = (
                            path[: path.index(lane[0])]
                            + Y[k]
                            + path[path.index(lane[-1]) + 1 :]
                        )
                        k += 1
                    assert W[-1] == path[0]
                    W.extend(path[1:])
            assert Counter(pairwise(W)) == exp
            U = W[:-1] * 2
            visits = [
                i
                for i in range(len(W) - 1)
                if U[i] == V[2][0][-2] and U[i + 1] == (0, 0) and U[i + 2] == V[0][1][1]
            ]
            assert len(visits) == X[2]
            j = 1 + V[0][1].index(lane[0])
            y = sum(U[i + j : i + j + len(lane)] == lane for i in visits)
            cells[X] += 1
            clear[X] += y
    a = Q(count(m - 1, g, h, touch), len(B))
    for x, n in cells.items():
        assert n == len(B) * probability(m, x)
        assert a * x[2] * n == clear[x]
    return [
        m,
        g,
        h,
        touch,
        len(B),
        sum(cells.values()),
        str(a),
        str(a * Q(m, 2 * (2 * m - 1)) ** 3),
    ]


def run():
    from composition.fortyseven.common import past

    assert len(past(56, "turnbooks")["disjoint"]) == 123
    return {
        "books": [hex(x) for x in books(123)],
        "even and odd": [len(books(n)) for n in (6, 9, 12, 15, 120)],
        "interval widths": shifted(),
        "distance prefix suffix": protected(),
        "two contacts": [
            routes(m, g, h, touch)
            for touch in (False, True)
            for m, g, h in ((1, 1, 1), (2, 1, 1), (2, 2, 1))
        ],
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
