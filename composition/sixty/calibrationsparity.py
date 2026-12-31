"""Parity after rational saturation, and actual small integer readings."""

import argparse
import json
from itertools import combinations_with_replacement, product
from math import gcd, prod
from pathlib import Path

from ..fiftynine.gocstepphi import array, indices, integer, operator
from .calibrationssupport import add, mul

LEGENDS = ((1, 0), (0, 1), (1, 1), (1, -1))
ATOMS = list(product(LEGENDS, repeat=4))
T = array(integer)


def atom(a):
    return [prod(x[y] for x, y in zip(a, bits, strict=True)) for bits in indices]


def dot(u, v):
    return sum(x * y for x, y in zip(u, v, strict=True))


def saturated(rows):
    B = {}
    for v in rows:
        while d := gcd(*v):
            v = tuple(i // d for i in v)
            i = next((k for k, x in B.items() if v[k] % 2), None)
            if i is None:
                B[next(k for k, x in enumerate(v) if x % 2)] = v
                break
            u = B[i]
            v = tuple(u[i] * x - v[i] * y for x, y in zip(v, u, strict=True))
    return list(B.values())


def height(B):
    def mapbits(v):
        return sum((dot(v, u) % 2) << j for j, u in enumerate(B))

    goal = mapbits(T)
    A = {mapbits(atom(a)) for a in product(LEGENDS[:3], repeat=4)}
    levels = {0}
    history = []
    while goal not in levels:
        history.append(len(levels))
        levels |= {x ^ y for x, y in product(levels, A)}
        assert len(history) <= 6
    return len(history), history


def realize(B, k):
    # Signed base packing is injective on the tested partial sums.
    base = 32 * max(sum(map(abs, u)) for u in B) + 1

    def charge(v):
        value = 0
        for u in B:
            value = base * value + dot(v, u)
        return value

    goal = charge(T)
    cand = {}
    for j, a in enumerate(ATOMS, 1):
        m = charge(atom(a))
        if m:
            cand.setdefault(m, j)
            cand.setdefault(-m, -j)
    if k == 1:
        return [cand[goal]] if goal in cand else None
    if k == 2:
        return next(([cand[x], cand[goal - x]] for x in cand if goal - x in cand), None)
    pairs = {}
    for x, y in combinations_with_replacement(cand, 2):
        pairs.setdefault(x + y, (cand[x], cand[y]))
    if k in (3, 4):
        for x in cand if k == 3 else pairs:
            if goal - x in pairs:
                return [*([cand[x]] if k == 3 else pairs[x]), *pairs[goal - x]]
    if k == 5:
        for x, a in cand.items():
            w = goal - x
            for y, q in pairs.items():
                if w - y in pairs:
                    return [a, *q, *pairs[w - y]]
    return None


def doubled(B):
    base = 40 * max(sum(map(abs, u)) for u in B) + 1

    def charge(v):
        w = 0
        for u in B:
            w = base * w + dot(v, u)
        return w

    G = charge(T) * 2
    c = {}
    for j, a in enumerate(ATOMS, 1):
        m = charge(atom(a))
        for s in (1, -1, 2, -2):
            c[s * m] = j, s
    for i, k in c.items():
        w = G - i
        for j, l in c.items():
            if w - j in c:
                terms = [k, l, c[w - j]]
                whole = [(s, *ATOMS[z - 1]) for z, s in terms]
                assert all(dot(u, array(whole)) == 2 * dot(u, T) for u in B)
                return terms
    return None


def assess(B, x, y, n):
    S = saturated(B)
    assert len(S) == len(B)
    k, h = height(S)
    choices = None
    for j in range(k, 6):
        choices = realize(B, j)
        if choices:
            whole = [(1 if i > 0 else -1, *ATOMS[abs(i) - 1]) for i in choices]
            assert all(dot(u, array(whole)) == dot(u, T) for u in B)
            break
    triple = doubled(B) if x in (63, 95) and y in (63, 95) and k == 4 else None
    return [x, y, n, len(S), k, h, choices, triple]


def run():
    report = []
    for x, y, m in [
        (63, 63, 1),
        (63, 95, 1),
        (95, 63, 1),
        (95, 95, 1),
        (32, 96, 3),
        (3, 64, 6),
        (31, 31, 1),
        (127, 31, 1),
        (96, 96, 1),
    ]:
        W = [
            r
            for (i, j, k, h), r in operator().items()
            if x >> i & 1 and x >> j & 1 and y >> k & 1 and y >> h & 1
        ]
        B = {0: (1,) + (0,) * 15}
        for n in range(1, m + 1):
            D = {}
            for u, v in product(B.values(), W):
                add(D, mul(u, v))
            B = D
            report.append(assess(list(B.values()), x, y, n))
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
