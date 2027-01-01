"""One physical assignment, keeping all witness locations."""

import functools
import operator
from itertools import combinations as choose

from pysat.card import CardEnc
from pysat.solvers import Cadical195

from ..fiftyseven.choicesbase import past
from ..sixty.observations_lifts import match, prices, verify
from ._write import emit

C = [
    a
    for a in range(128)
    if all(
        sum(a >> (i - 1) & 1 for i in range(1, 8) if i >> j & 1) % 2 == 0
        for j in range(3)
    )
]
M = {
    x: {
        j: [x ^ v for v in C if v.bit_count() == 3 and v >> (j - 1) & 1]
        for j in range(1, 8)
    }
    for x in C
}


def cases():
    for W in choose(C, 10):
        if 0 not in W:
            continue
        D = {x: [i for i, m in M[x].items() if set(m) <= set(W)] for x in W}
        if (
            min(map(len, D.values()))
            and len(set(functools.reduce(operator.iadd, D.values(), []))) >= 6
        ):
            yield D


def orbit():
    S = {tuple(a) for a in cases()}
    T = set()
    for a in range(1, 8):
        for b in range(1, 8):
            for c in range(1, 8):
                Y = [a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c]
                if 0 in Y:
                    continue
                for z in min(S):
                    T.add(
                        tuple(
                            sorted(
                                sum(
                                    (((x ^ z) >> j) & 1) << (y - 1)
                                    for j, y in enumerate(Y)
                                )
                                for x in min(S)
                            )
                        )
                    )
    assert T == S and len(T) == 210
    return len(T)


def solve(limit=128):
    D = next(cases())
    singles = {45: 76, 76: 45, 82: 51, 51: 82}
    I = {(x, z): 1 for x in D for z in range(0, 32, 2)}
    I = {a: i for i, a in enumerate(I, 1)}
    sol = Cadical195()
    n = len(I)
    price = []
    for x in D:
        sol.add_clause([i for (y, z), i in I.items() if y == x])
    sol.add_clause([I[45, 0]])
    double = {}
    full = {}
    for (x, z), i in I.items():
        price += [i] * (4 if x in singles else 2 if x in (42, 75) else 1)
        if x in singles:
            n += 1
            full[x, z] = n
            price += [n] * 4
            sol.add_clause([-n, i])
        elif x not in (42, 75):
            n += 1
            double[x, z] = n
            price.append(n)
    for (x, z), i in I.items():
        sons = []
        for r in D[x]:
            for t in (0, 1):
                n += 1
                sons.append(n)
                sol.add_clause([-n, I[x, z ^ ((1 << (r - 1)) & 30)]])
                if x in singles:
                    sol.add_clause([-i, full[singles[x], z], n])
                for y in M[x][r]:
                    j, k = [i for i in range(7) if (x ^ y) >> i & 1 and i != r - 1]
                    for m in (
                        (0, (1 << j) | (1 << k))
                        if not t
                        else ((1 << j) + (1 << (r - 1)), (1 << k) + (1 << (r - 1)))
                    ):
                        sol.add_clause([-n, I[y, z ^ (m & 30)]])
                        if x in singles and y not in singles:
                            sol.add_clause(
                                [-n, full[singles[x], z], double[y, z ^ (m & 30)]]
                            )
        sol.add_clause([-i] + sons)
    enc = CardEnc.atmost(price, limit, n, encoding=6)
    sol.append_formula(enc)
    ans = sol.solve()
    assert not ans
    sol.delete()
    return {
        "board": list(D.items()),
        "impossible": limit,
        "cells": len(I),
        "costslots": len(price),
        "aux": enc.nv - n,
    }


def plate(n, h):
    d = 2 * n - 3
    A = [
        [
            2 if j // 3 == i else -2 if 6 <= j < n - 2 or j == 3 - 3 * i else -4
            for j in range(n)
        ]
        for i in [0, 1]
    ]

    def val(i, T):
        return sum(A[i][j] for j in T)

    avail = [
        p
        for p in choose(range(n), 2)
        if all(val(i, p) <= 0 for i in [0, 1]) and p != (0, 3)
    ]
    edge = {}
    for i in [0, 1]:
        zeros = [p for p in avail if val(i, p) == 0]
        omit = {(3 * i + 1 if j == 0 else 3 * i + 2, n - 3 - j) for j in range(n - 18)}
        assert omit <= set(zeros)
        for e in zeros:
            if e not in omit:
                edge[e] = i
    assert len(edge) == 2 * (d - 1)
    pairs = []
    for k in range(3):
        for j in range(6, n - 2):
            pair = ((k, j), (k + 3, j))
            if len(pairs) < h and all(e in edge for e in pair) and j not in (6, 7):
                pairs.append(pair)
    assert len(pairs) == h
    groups = pairs + [(e,) for e in edge if not any(e in g for g in pairs)]
    pins = {((0, 6),): (0, n - 2), ((3, 7),): (3, n - 1)}
    assert set(pins) <= set(groups)
    chosen = match(
        {
            g: [
                T
                for T in avail
                if T not in edge
                and (T == pins[g] if g in pins else T[1] < n - 2)
                and all(val(edge[e], T) < 0 for e in g)
                and len(set(T).intersection(*map(set, g))) == 1
            ]
            for g in groups
        }
    )
    assert chosen
    sites = [(v, 0) for v in A]
    links = [(0, 1)]
    for g in groups:
        for e in g:
            links.append((edge[e], len(sites)))
        sites.append(prices(n, chosen[g], g))
    data = verify(n, sites, links)
    for i in [0, 1]:
        assert data["degrees"][i] == d
        assert sum(n - 2 + i in T for x in data["cells"] for T in x) == 1
    assert data["extra"] == 4 and len(data["cells"]) + 4 == 8 * n - 9 - h
    return {
        "n": n,
        "h": h,
        "weights": A,
        "groups": [[g, chosen[g]] for g in groups],
        "empty": data["empty"],
    }


def run():
    old = past(61, "observations_anchors")["cubes"]
    assert old["counts"] == [[1, 2048, 15], [8, 1152, 120]]
    return {
        "size": orbit(),
        "audit": old["counts"],
        "cost": solve(),
        "plates": [plate(n, h) for n, h in [(18, 13), (19, 5), (20, 0)]],
    }


if __name__ == "__main__":
    emit(run)
