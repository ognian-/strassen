"""Fractional colouring of mandatory arrivals at the difficult doubleton."""

from ..thirtytwo.fold import BITS, ok
from .common import get
from itertools import combinations
from functools import cache
from fractions import Fraction as F


def case(x, y, g):
    from highspy import Highs, HighsStatus
    import numpy as np

    letters = ([x], [y], BITS, BITS, [])

    @cache
    def domain(p):
        return {i for i, G in enumerate(g) if ok(tuple(sorted(set(G) | set(p))))}

    def child(p, e):
        return tuple(sorted({v | e for v in p}))

    @cache
    def conflict(p, k, q, level):
        if not domain(tuple(sorted(set(p) | set(q)))):
            return True
        return any(
            conflict(child(p, e), k + 1, child(q, e), level + 1)
            for e in letters[k]
            if e in letters[level]
        )

    L = []
    groups = {(391, 422)}
    assert list(next(iter(groups))) in g
    for k, E in enumerate(letters):
        L.extend((p, k) for p in sorted(groups))
        groups = {child(p, e) for p in groups for e in E}
    n = len(L)
    adj = [set() for _ in L]
    for i, j in combinations(range(n), 2):
        if not conflict(*L[i], *L[j]):
            adj[i].add(j)
            adj[j].add(i)

    def visit(A, P, X):
        if not P and not X:
            yield sorted(A)
        if not P:
            return
        pivot = max(sorted(P | X), key=lambda j: len(adj[j] & P))
        for j in sorted(P - adj[pivot]):
            yield from visit(A + [j], P & adj[j], X & adj[j])
            P.remove(j)
            X.add(j)

    sets = list(visit([], set(range(n)), set()))
    h = Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.addVars(n, np.zeros(n), 2 * np.ones(n))
    h.changeColsCost(n, np.arange(n), -np.ones(n))
    for G in sets:
        assert h.addRow(0, 1, len(G), G, np.ones(len(G))) == HighsStatus.kOk
    h.run()
    s = h.getSolution()
    pack = [F(v).limit_denominator(10000) for v in s.col_value]
    cover = [F(-v).limit_denominator(10000) for v in s.row_dual]
    assert min(pack + cover) >= 0 and sum(pack) == sum(cover)
    assert all(sum(pack[i] for i in G) <= 1 for G in sets)
    assert all(sum(t for t, G in zip(cover, sets) if i in G) >= 1 for i in range(n))
    return dict(
        packets=L,
        classes=sets,
        lower=list(map(str, pack)),
        upper=list(map(str, cover)),
        price=str(sum(pack)),
    )


def run(times, inputs):
    return [
        case(x, y, arms[0]["proof"][0][:-1])
        for (x, y, v), arms, _ in get("packets")
        if v
    ]
