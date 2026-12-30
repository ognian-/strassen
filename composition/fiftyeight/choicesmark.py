"""Exact ray in the three-substitution mark problem. Price a real gate signal."""

from fractions import Fraction as Q
from itertools import pairwise

from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.choicesmarks import compose, graph, paired, restricted


def menu(z):
    unit = z.denominator
    p = 100 * unit, 0, 10 * unit
    d = 175 * unit + z.numerator
    T = paired(graph(3, True), p, d, unit)
    return unit, p, d, T


def intervals():
    # A given announcement can be charged at most four times. First
    # coordinate of each leaf is integral + k*x, for k in 0..4.
    end = Q(28, 3)
    cuts = sorted({Q(i, k) for k in range(1, 5) for i in range(40) if Q(i, k) <= end})
    samples = []
    for a, b in pairwise(cuts):
        z = (a + b) / 2
        n, _p, _d, T = menu(z)
        h = 694 * n + 3 * z.numerator
        M = T[2]
        assert T[:2] == [[(92 * n, 92 * n)], [(101 * n, 101 * n)]]
        assert M[0][0] == h and M[0][1] <= h + 175 * n and M[-1][1] <= h
        assert any(max(m) <= 722 * n for m in M)
        if b <= Q(7, 3):
            assert M[0][1] >= h + 122 * n and all(r >= 722 * n for r, s in M[1:])
        samples.append([str(a), str(b), n, M])
    n, _p, _d, T = menu(end)
    assert T[-1][0][0] == 722 * n
    return samples


def orders():
    rows = []
    for i in range(1, 9):
        x = Q(6) if i == 1 else Q(28, i + 3)
        n, p, d, T = menu(x)
        A = (2 * i + 1) * p[0]
        h = T[2][0][0]
        valid = [restricted(i, p, d, n, [None, None, row], False) for row in T[2]]
        gains = []
        if i <= 3:
            _, shown, hidden, each = compose(
                graph(i, True), graph(3, True), p, d, unit=n
            )
            gains = [shown[-1], hidden[-1], [m[-1] for m in each]]
        if i >= 2:
            assert (
                min(z[0] for z in valid) == A + 722 * n
                and A + h + 28 * i * n // (i + 3) == A + 722 * n
            )
        else:
            assert gains[1] - gains[0] == 8 * n
        rows.append([i, str(x), T, valid, gains])
    return rows


def activate():
    D = past(56, "sharednodes")
    plans = D["walks"][25]
    assert plans["request"] == "107/60/01" and plans["fees"][1] == 12
    fits = {}
    for i, _, q, y, _, _ in D["games"][0][-1]:
        if i == 0:
            s = tuple(q[-1])
            fits[s] = fits.get(s, False) or y[-1][0] <= 457 and y[-1][1] <= 451
    assert fits == {(283, 283): True, (286, 280): False}
    v = plans["sets"]
    # Activate just one node on the same delivered tree. True requests AB,
    # false BC. Each admissible singleton appears in the original menu.
    P = [i for i, t in enumerate(v) if len(t[1]) <= 1]
    direct = min((max(v[i][2][0], v[i][2][2]), i) for i in P)
    informed = min(
        (max(v[i][2][0], v[j][2][2]), i, j) for i in P for j in P if v[i][0] == v[j][0]
    )
    assert direct[0] == 536 and informed[0] == 524
    return {
        "bit": [[k, v] for k, v in fits.items()],
        "fixed": direct,
        "activated": informed,
        "nodes": [v[i] for i in informed[1:]],
        "trace": plans["traces"][v[informed[1]][0]],
    }


def run(times=None, inputs=None):
    old = paired(graph(3, True), (20, 10, 40), 28)[2]
    assert old == [(157, 213), (160, 160), (185, 157)]
    return normalized(
        {"cells": intervals(), "orders": orders(), "gate": activate(), "slack": old}
    )
