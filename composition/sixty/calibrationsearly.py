"""Transient prices on the two small panels before they fill their eventual spaces."""

import argparse
import json
from fractions import Fraction as Q
from itertools import combinations, product
from math import lcm
from pathlib import Path

from ..fiftynine.gocstepphi import operator
from .calibrationsparity import LEGENDS, T, atom, dot, saturated
from .calibrationssupport import add, mul

A, B, P = LEGENDS[:3]


def powers(rows, k):
    basis = {0: (1,) + (0,) * 15}
    for _ in range(k):
        D = {}
        for u, v in product(rows, basis.values()):
            add(D, mul(u, v))
        basis = D
        yield D


def parity(rows, active):
    W = saturated(rows)

    def mapbits(v):
        return sum((dot(v, u) % 2) << j for j, u in enumerate(W))

    G = mapbits(T)
    L = [LEGENDS[:3] if x else [A] for x in active]
    S = {mapbits(atom(u)) for u in product(*L)}
    H = S | {0}
    H2 = {i ^ j for i, j in product(H, repeat=2)}
    H3 = {i ^ j for i, j in product(H2, H)}
    regions = [{0}, H, H2, H3]
    height = next(
        k
        for k in range(1, 7)
        if any(G ^ z in regions[k - k // 2] for z in regions[k // 2])
    )
    return len(W), len(S), int(0 in S), height


def direction(rows):
    # Set corner 00 to zero and solve in the lexicographic remaining entries.
    n = len(rows)
    E = [
        [Q(z) for z in (w[2], w[3], w[8], w[9], w[10], w[11])[:n]] + [Q(dot(T, w))]
        for w in rows
    ]
    for i in range(n):
        k = next(k for k in range(i, n) if E[k][i])
        E[i], E[k] = E[k], E[i]
        p = [x / E[i][i] for x in E[i]]
        E = [
            p if k == i else [y - r[i] * x for x, y in zip(p, r, strict=True)]
            for k, r in enumerate(E)
        ]
    a, b, c, d, e, f = [row[-1] for row in E] + [Q(0)] * (6 - n)
    assert a * d != b * c
    x = (e * d - f * c) / (a * d - b * c)
    y = (a * f - b * e) / (a * d - b * c)
    out = []
    for term in [((1, x), A, B, (a, b)), (B, A, (1, y), (c, d))]:
        word = []
        for pair in term:
            D = lcm(*(q.denominator for q in pair))
            word.append(([int(q * D) for q in pair], D))
        out.append(word)
    return out


def early_terms(x):
    if x == 3:
        return [
            (1, 1, [((1, -2), A, B, B)]),
            (2, 2, [((1, 3), A, B, (-3, -4))]),
            (2, 3, [((-2, 1), A, B, (-1, -1))]),
            (2, 1, [(B, A, (1, -3), B), ((-3, 2), A, B, (1, 2))]),
            (3, 1, [(P, A, (-35, 399), (3, 4)), ((1, 2), A, (115, -167), (2, 1))]),
        ]
    return [(1, 1, [(B, A, B, (2, -1)), ((1, 2), (1, -2), P, P)])]


def lift4(rows):
    W = saturated(rows)
    choices = list(product(LEGENDS[:3], [A], LEGENDS[:3], LEGENDS[:3]))

    def bits(v):
        return tuple(dot(v, w) % 4 for w in W)

    goal = bits(T)
    Z = [bits(atom(t)) for t in choices]

    def lifts(i):
        u, _, v, w = choices[i]
        sets = [[(1, b), (1, b + 2)] if a else [(0, 1), (2, 1)] for a, b in (u, v, w)]
        for k, r, s, t in product((1, 3), *sets):
            yield bits([k * x for x in atom((r, A, s, t))])

    out = []
    for i, j in combinations(range(len(Z)), 2):
        if all((a + b - c) % 2 == 0 for a, b, c in zip(Z[i], Z[j], goal, strict=True)):
            V = sum(
                all((a + b - c) % 4 == 0 for a, b, c in zip(p, q, goal, strict=True))
                for p, q in product(lifts(i), lifts(j))
            )
            out.append((i, j, V))
    return out


def run():
    data = []
    for x, y, k in [(3, 64, 6), (32, 96, 4)]:
        W = sorted(
            {
                w
                for (i, j, t, l), w in operator().items()
                if x >> i & 1 and x >> j & 1 and y >> t & 1 and y >> l & 1 and any(w)
            }
        )
        P = list(powers(W, k))
        profile = []
        for j in range(k):
            for i in range(j + 1):
                U = P[i].copy()
                for w in P[j].values():
                    add(U, w)
                profile.append(
                    (i + 1, j + 1, *parity(list(U.values()), [1, x != 3, 1, 1]))
                )
        terms = early_terms(x)
        corners = []
        mod4 = []
        if x == 3:
            for n in (3, 4, 5):
                rows = list(P[n - 1].values())
                S = direction(rows)
                corners.append((n, S))
                mod4.append((n, lift4(rows)))
                for w in rows:
                    assert sum(
                        dot(w, atom([[Q(v, d) for v in u] for u, d in z])) for z in S
                    ) == dot(w, T)
        for n, h, F in terms:
            for w in P[n - 1].values():
                assert sum(dot(w, atom(t)) for t in F) == h * dot(w, T)
        data.append(
            {
                "masks": (x, y),
                "witnesses": terms,
                "corners": corners,
                "prices": profile,
                "mod4": mod4,
            }
        )
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
