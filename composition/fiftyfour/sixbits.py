"""At the sharp six-bit bound, force the first question and minimize every subsequent bit."""

import numpy as np

from ..fiftythree.countcodes import optimize
from ..fiftytwo.protocols import codes
from ..fortyseven.common import get
from ._countpeak import groups, inner, partner
from ._counts import FULL, answers, losses, subs, table


def one(B, w, j):
    L = {}
    for v in subs(B):
        if v == w:
            continue
        m = table()[2][w][v]
        b = answers(w, v)[j]
        if m not in L or (b, v) < L[m]:
            L[m] = b, v
    T = sorted(
        (m, b, w, v)
        for m, (b, v) in L.items()
        if not any(n != m and m & n == m and a <= b for n, (a, x) in L.items())
    )
    return optimize(tuple(T), FULL)


def solve(X, j):
    H = inner(X, 1, False, j)
    q, _ = partner(H.min(axis=0), groups())
    root = []
    for a in range(7):
        z = 1 << (6 - a)
        I, J = np.where((H <= z) & (q[::-1] + z <= 64))
        root.extend([a, subs(X)[u], int(m)] for u, m in zip(I, J))
    assert root == [[0, 576, 1023]]
    w = root[0][1]
    T = [one(X & ~D, w, j) for D in losses(1)]
    work = []
    for L in codes(5):
        if all(a + b <= 6 for a, (b, f) in zip(L, T)):
            menus = [f(6 - a) for a, (b, f) in zip(L, T)]
            work.append((153 * sum(L) + sum(b for b, _ in menus), L, menus))
    cost, E, M = min(work)
    return [X, j, len(work), cost, E, M]


def run(times, inputs):
    S = get("countpeak", inputs)["results"][1][3]
    return [
        solve(X, j) for X, *cases in S for j, opt in enumerate(cases) if opt[0] == 6
    ]
