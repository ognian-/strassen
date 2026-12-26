"""Minimum receipt memory when two returns can remove an inventory kind."""

import numpy as np

from ..fortyseven.common import get
from ._billmachine import award, minimize
from ._licenses import FIRST, OFFERS, N, classes, panel
from .legprices import one_cost


def machine(R, arc, fees, compress=True):
    tick, f, g, p, q, stock = fees
    a, b = max(0, tick - p), max(0, tick - q)
    r = f // a + 1 if a else 0
    s = g // b + 1 if b else 0
    Z = classes(R, arc)
    valid, L, left, right = one_cost(R, arc)
    E = tick * L + left * p + right * q + (Z == 1) * a + (Z == 2) * b
    assert np.all(E[valid] >= 0)
    # Once any third-order site appears, the one-kind service is
    # impossible. Discard its accumulated charge.
    E = np.where(valid, E, 0).astype(np.int32)
    k = R.kind
    table = np.column_stack((Z, E))
    if compress:
        _, rows, ids = np.unique(table, axis=0, return_index=True, return_inverse=True)
        ids = ids.ravel()
        columns = np.column_stack((Z[:, :N].T, E[:, :N].T, ids, k[:N]))
        symbols = np.unique(columns, axis=0, return_index=True)[1]
    else:
        rows = ids = symbols = np.arange(N)
    symbols = list(map(int, symbols))
    info = [(int(ids[j]), int(k[j])) for j in symbols]
    data = [
        [(int(Z[i, j] == 1), int(Z[i, j] == 2), int(E[i, j])) for j in [*symbols, N]]
        for i in rows
    ]
    start = (0, 0, 0, 0, int(ids[FIRST[0]]))
    U = [start]
    index = {start: 0}
    out = []
    T = []
    for x, y, z, t, i in U:
        destinations = []
        for (u, v, h), (j, l) in zip(data[i][:-1], info, strict=True):
            role = max(t, l)
            w = (
                min(r, x + u),
                min(s, y + v),
                min(stock + 1, z + h) if role == 1 else 0,
                role,
                j,
            )
            if w not in index:
                index[w] = len(U)
                U.append(w)
            destinations.append(index[w])
        T.append(destinations)
        u, v, h = data[i][-1]
        A = a * (x + u) - f
        B = b * (y + v) - g
        bonus = stock - z - h if t == 1 else -1
        winners = [0, A, B, A + B + max(0, bonus)]
        choice = award(winners, False)
        one = t == 0 or (choice == 3 and bonus >= 0)
        out.append((choice, award(winners, True), int(one)))
    stats = []
    for ties, inv in ((0, 0), (0, 1), (1, 0)):
        result = minimize([2 * v[ties] + v[2] * inv for v in out], T)[1]
        stats.append(result)
    return [len(U), len(symbols), stats]


def run(times, inputs):
    result = get("legprices", inputs)
    out = []
    for i in range(2):
        R = panel(i)
        arc = OFFERS[i]["escape"]
        Z = classes(R, arc)
        _valid, L, left, _right = one_cost(R, arc)
        # A two-leg return to exactly the same receipt skips the
        # unit detour in the separate graph. Add a neutral third leg.
        direct = [
            (int(L[u, v] + L[v, u]), int(u), int(v))
            for u, v in np.argwhere(left[:, :N])
            if not (Z[u, v] or Z[v, u])
        ]
        free = min(direct)
        turn = min(t for t in direct if t[0] > 0)
        unit = next(
            (1, int(u), int(v), w, int(u))
            for u, v in np.argwhere(left[:, :N])
            if not Z[u, v]
            for w in range(N)
            if R.kind[w] == 0 and not Z[v, w] and L[u, v] + L[v, w] == 1
        )
        assert not free[0] and turn[0] == 2 - i
        checks = []
        tests = [(1, 0, 0, 0, 0, h) for h in range(13)]
        tests.extend(
            [
                (1, 1, 1, 0, 0, 2),
                (4, 1, 1, 0, 0, 8),
                (3, 2, 1, 1, 1, 6),
                (2, 3, 3, 1, 4, 9),
            ]
        )
        for fees in tests:
            n, k, t = machine(R, arc, fees)
            if fees[-1] <= 2:
                stats = machine(R, arc, fees, False)[2]
                assert stats == t
            checks.append([fees, n, k, t])
        assert tuple(result["physical"][i][1][-1][1]) == arc
        out.append({"unit": unit, "short": turn, "zero": free, "checks": checks})
    return out
