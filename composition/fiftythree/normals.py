"""All vanishing patterns, universal two-normal lower bound and prices at every loss."""

from functools import reduce
from itertools import combinations
from math import gcd, lcm
from operator import and_
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftytwo.banks import bits, family, obligations
from ..fortyfive.variations import run as source
from ._duals import EXTRA, ODD, PARITY, chosen, lower
from ._flats import catalogue, exposed, make, sweep
from .common import past


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def realize(A, M):
    from sympy import Matrix

    for j, T in enumerate(A):
        K = Matrix([r for k, r in enumerate(T) if not M >> k & 1]).nullspace()
        if len(K) != 1:
            continue
        w = K[0]
        den = lcm(*(int(t.q) for t in w))
        u = [int(den * t) for t in w]
        if sum(1 << k for k, t in enumerate(T) if dot(t, u)) == M:
            return j, [x // gcd(*u) for x in u], M
    raise AssertionError(M)


def menu(U, banks, M):
    C = [sum(1 << j for j, t in enumerate(U) if (t & b).bit_count() < 3) for b in banks]
    L = [sum(1 << j for j, K in enumerate(C) if K >> i & 1) for i in range(len(U))]
    a = max(t.bit_count() for t in L)
    best = [i for i, t in enumerate(L) if t.bit_count() == a]
    assert all(t for t in L) and a < len(banks)
    pairs = [
        (i, j)
        for i, j in combinations(range(len(L)), 2)
        if (L[i] | L[j]).bit_count() == len(banks)
    ]
    shared = [int(U[i] in M) + int(U[j] in M) for i, j in pairs]
    assert shared and all(t for t in shared)
    minimal = []
    for q in sorted(set(C), key=lambda q: (q.bit_count(), q)):
        if not any((t & q) == t for t in minimal):
            minimal.append(q)
    assert all(a & b for a, b in combinations(minimal, 2))
    t = next(x for x in combinations(minimal, 3) if not reduce(and_, x))
    triple = [C.index(x) for x in t]
    return {
        "masks": U,
        "patterns": len(set(L)),
        "covered": a,
        "best": best,
        "fail": [j for j in range(len(banks)) if not L[best[0]] >> j & 1],
        "pairs": pairs,
        "old": shared.count(2),
        "classes": len(set(C)),
        "minimal": len(minimal),
        "triple": triple,
        "example": [list(bits(banks[j])) for j in triple],
    }


def prove(ids, cost, systems):
    T = [[A[j] for j in ids] for A in systems]
    P, M, G = family()
    assert [cost[i] for i in ids] == P
    for j, v, m in past(51, "banks")["proof"]:
        assert any(v) and sum(1 << k for k, t in enumerate(T[j]) if dot(t, v)) == m
    X = [[i, *realize(T, m)] for i, m in EXTRA.items()]
    dual, par = lower(P, {**dict(enumerate(M)), **EXTRA})
    sols = chosen(ids)
    targets = [[r, len(Q), sum(P[j] for j in Q)] for r, Q in sols.items()]
    assert targets == [[1, 8, 26885], [2, 9, 30258]] + [u[:3] for u in dual]
    assert all(len(q) == len(set(q)) for q in sols.values())
    B = [b for d, b in obligations(P, M, G, 36995)]
    assert len(B) == 266
    cats = []
    survived = []
    with TemporaryDirectory() as d:
        exe = make(d)
        for A in T:
            groups, hist, H = sweep(A, d, exe)
            W = catalogue(A, B, groups, hist, H)
            assert max(k for k, n in W["hist"][-1]) == 58
            cats.append(W)
            rows = []
            for r, Q in sols.items():
                ev = exposed(H, groups, set(Q))
                hits = len(Q) - int(maximum := ev.max())
                assert hits == r
                rows.append([r, hits, int(np.count_nonzero(ev == maximum))])
            survived.append(rows)
    U = sorted(set().union(*(c["relevant"] for c in cats)))
    cuts = menu(U, B, M)
    for c in cats:
        c["relevant"] = [U.index(j) for j in c["relevant"]]
    return {
        "ids": ids,
        "systems": T,
        "catalogues": cats,
        "menu": cuts,
        "banks": B,
        "extra": X,
        "odd": ODD,
        "parity": [sorted(PARITY.items()), par],
        "survived": survived,
        "chosen": sorted(sols.items()),
        "prices": targets,
        "dual": dual,
    }


def run(times, inputs):
    return source(times, inputs, level=-1, systems_audit=prove)
