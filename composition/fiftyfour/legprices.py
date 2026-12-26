"""Price the two physical directions before taking any quotient."""

from collections import Counter
from itertools import product

import numpy as np

from ..fortyseven.common import get
from ._licenses import FIRST, INF, OFFERS, N, classes, panel, physical, roles

TOLLS = (
    (1, 0, 0),
    (2, 0, 1),
    (3, 2, 0),
    (5, 1, 1),
    (5, 2, 3),
    (7, 6, 3),
    (11, 4, 12),
    (1, 3, 1),
)


def rates(tick, alpha, beta):
    a = max(0, tick - alpha)
    b = max(0, tick - beta)
    return np.array([0, a, b, max(a, b), a + b, max(0, tick - alpha - beta)])


def one_cost(R, arc):
    k = R.kind[:N]
    exit_kind = np.append(
        k, 0
    )  # terminal reachable from the order of the registered head
    D = physical(R, [(FIRST, 0), (arc, 0)], one=True)
    valid = (k[:, None] != 2) & (exit_kind[None, :] != 2)
    assert np.array_equal(D < INF, valid)
    left = (k[:, None] == 0) & (exit_kind[None, :] == 1)
    right = (k[:, None] == 1) & (exit_kind[None, :] == 0)
    L = np.where(valid, D - R.D, 0)
    assert np.all(L[~(left | right)] == 0)
    return valid, L, left, right


def independent(R, arc, all_prices, escape):
    C = classes(R, arc)
    k = R.kind[:N]
    own = k == 0
    sale = np.append(own, True)
    # Every active receipt has a native two-step return under its stock
    # rule. Changing the repeat convention adds a purchase-independent cost.
    assert not np.diag(R.edges).any()
    assert not C[np.arange(N), np.arange(N)].any()
    assert np.all((R.edges[:N, :N] & (k[:, None] == k[None, :])).any(axis=1))
    if escape:
        valid, L, left, right = one_cost(R, arc)
    for tick, p, q in TOLLS if all_prices else TOLLS[:1]:
        for flags in range(4):
            arcs = [
                (e, z)
                for i, (e, z) in enumerate(((FIRST, p), (arc, q)))
                if flags >> i & 1
            ]
            g = rates(tick, p if flags & 1 else tick, q if flags & 2 else tick)
            if flags >= 2 or all_prices:
                assert np.array_equal(physical(R, arcs, tick), tick * R.D - g[C])
            if not all_prices:
                continue
            U = physical(R, arcs, tick, True)
            if escape and flags == 3:
                assert np.array_equal(
                    U[valid], ((R.D + L) * tick + left * p + right * q)[valid]
                )
                assert np.all(U[~valid] == INF)
                assert np.all(U[valid] >= (tick * R.D - g[C])[valid])
            elif escape:
                if not flags & 1:
                    assert np.all(U[np.ix_(own, k == 1)] == INF)
                if not flags & 2:
                    assert np.all(U[k == 1, -1] == INF)
            else:
                assert np.all(U[k == 1, -1] == INF)
                assert np.array_equal(
                    U[np.ix_(own, sale)], (R.D * tick)[np.ix_(own, sale)]
                )
    if not all_prices:
        return None
    data = {}
    for s, t in product(range(3), range(3)):
        u = C[np.ix_(k == s, k == t)]
        if u.max():
            data[f"{s}{t}"] = roles(u)
    out = {"profits": data}
    if not escape:
        assert not C[:, -1].any() and not C[np.ix_(own, sale)].any()
    else:
        assert not np.any((C > 0) & valid & ~(left | right))
        assert np.all((C == 1)[valid] == (left & (L == -1))[valid])
        assert np.all((C == 2)[valid] == (right & (L == -1))[valid])
        out["detours"] = [
            sorted(Counter(map(int, L[sel])).items()) for sel in (left, right)
        ]
        out["exit"] = sorted(Counter(map(int, L[right[:, -1], -1])).items())
    return out


def run(times, inputs):
    result = []
    info = get("secondreturns", inputs)
    for i in range(4):
        R = panel(i)
        S = info[R.mode]
        assert not R.edges[N:].any()
        assert not R.edges[FIRST] and not R.edges[FIRST[::-1]]
        edges = {tuple(t[:2]) for t in S["parallel"] + S["complement"]}
        if i < 2:
            for e in sorted(edges):
                independent(R, e, False, False)
        summary = []
        for name, e in OFFERS[R.mode].items():
            summary.append([name, e, independent(R, e, True, name == "escape")])
        result.append([len(edges), summary])
    return {"tolls": TOLLS, "physical": result}
