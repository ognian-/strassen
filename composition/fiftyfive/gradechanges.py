"""When a paid support repair is possible and what a new window must disclose."""

from fractions import Fraction
from functools import cache
from itertools import combinations

import numpy as np

from ..fiftyfour.firstcap import solve_game
from ..fiftythree._lottery import group
from ..fortyseven.common import get
from ._grades import controls, historical, ledger, options, price, windows
from .gradebook import bind

REQUIRES = ("gradebook",)


def indices(u):
    while u:
        b = u & -u
        yield b.bit_length() - 1
        u ^= b


def info(table):
    # For every distinct pair of windows, some currently eligible
    # installation can test the distinguishing membership bit.
    reps = list(dict.fromkeys(table))
    n = len(reps)
    full = (1 << n) - 1
    cols = {}
    for m in sorted(set().union(*(set(indices(v)) for v in table))):
        v = sum(((x >> m) & 1) << i for i, x in enumerate(reps))
        if v and v < full:
            cols.setdefault(min(v, full ^ v), m)

    @cache
    def adaptive(s):
        if s.bit_count() <= 1:
            return (0, [])
        best = [n + 1, []]
        for col, j in cols.items():
            a = s & col
            b = s ^ a
            if a and b:
                h, p = adaptive(a)
                k, q = adaptive(b)
                if 1 + max(h, k) < best[0]:
                    best = [1 + max(h, k), [j, p, q]]
        return best

    @cache
    def fixed(S, left):
        if not S:
            return []
        if not left or any(x.bit_count() > 1 << left for x in S):
            return None
        a = max(S, key=int.bit_count)
        i = a & -a
        b = (a ^ i) & -(a ^ i)
        for col, j in cols.items():
            if bool(col & i) == bool(col & b):
                continue
            groups = tuple(
                sorted(y for x in S for y in (x & col, x & ~col) if y.bit_count() > 1)
            )
            answer = fixed(groups, left - 1)
            if answer is not None:
                return [j, *answer]

    d, tree = adaptive(full)
    for k in range(d, n + 1):
        chosen = fixed((full,) if n > 1 else (), k)
        if chosen is not None:
            break
    return {
        "classes": [reps.index(t) for t in table],
        "words": [hex(r) for r in reps],
        "levels": [n, (n - 1).bit_length(), len(cols), d, k],
        "adaptive": tree,
        "fixed": chosen,
    }


def game(menus, table, initial):
    M = len(menus)
    rated = list(dict.fromkeys(table))
    W = np.array([[(i ^ j).bit_count() for j in menus] for i in menus], dtype=np.int16)
    full = (1 << M) - 1

    @cache
    def visit(available):
        ids = list(indices(available))

        barrier = W[initial, ids].min()
        # Stopping now compares the bill with paying for one direct
        # change to a surviving support from the original support.
        required = np.full(len(ids), -barrier, dtype=np.int16)
        greedy = np.zeros(len(ids), dtype=np.int16)
        for new in sorted({available & t for t in rated} - {available, 0}):
            nxt, extra = visit(new)
            allowed = list(indices(new))
            fee = W[np.ix_(ids, allowed)]
            bound = (fee + nxt[None, :]).min(1)
            required = np.maximum(required, bound)
            choice = fee.argmin(1)
            greedy = np.maximum(greedy, fee.min(1) + extra[choice])
        return required, greedy

    a, b = visit(full)
    S = full
    p = initial
    history = []
    for j, w in enumerate(table):
        S &= w
        if not S:
            history.append([5744 + 32 * j, 0])
            break
        q = min(indices(S), key=lambda q: W[p, q])
        history.append(
            [
                5744 + 32 * j,
                S.bit_count(),
                menus[q],
                int(W[p, q]),
                min(int(W[initial, y]) for y in indices(S)),
            ]
        )
        p = q
    return {
        "states": visit.cache_info().currsize,
        "premium": int(a[initial]),
        "greedy": int(b[initial]),
        "history": history,
    }


def deployment(P, roster, cap, initial, fees):
    Y = P[:72, :, 0] * 100 <= P[:72, :, 1] * cap
    active = np.flatnonzero(Y[:56].all(0))
    menus = [roster[j] for j in active]
    W = Y[56:, active]
    first = np.flatnonzero(~Y[56:, roster.index(initial)])
    tables = [sum(1 << int(i) for i in np.flatnonzero(t)) for t in W]
    out = {
        "count": len(menus),
        "codes": info(tables),
        "first": 5744 + 32 * int(first[0]) if len(first) else None,
        "sizes": W.sum(axis=1).tolist(),
    }
    if cap <= 91:
        out["menu"] = menus
        out["calendar"] = game(menus, tables, menus.index(initial))
        eligible = fees[:, :, active, 0] * 100 <= fees[:, :, active, 1] * cap
        assert np.array_equal(eligible[0], W)
        out["shifted"] = [int(np.count_nonzero(r != W)) for r in eligible]
        # Check every actual transition and reprice the selected route.
        C = np.array([[(i ^ j).bit_count() for j in menus] for i in menus])
        changed = []
        for i in range(len(W)):
            H = eligible[:, i, :][C, np.arange(len(menus))[None, :]]
            changed.append(int(np.count_nonzero(H != W[i])))
        out["transitions"] = changed
        trigger = 0
        for n in range(1, len(tables) + 1):
            if found := next(
                (
                    c
                    for c in combinations(range(len(W)), n)
                    if not W[list(c)].all(0).any()
                ),
                None,
            ):
                trigger = [5744 + 32 * i for i in found]
                break
            if W.all(0).any():
                break
        out["obstruction"] = trigger
    return out


def evaluate(X, P, fees):
    def best(s):
        reports = []
        for row in s.transpose(1, 0, 2):
            q, j, i = max(
                (Fraction(int(n), int(d)), j, int(i)) for j, (n, d, i) in enumerate(row)
            )
            reports.append((q, j, i))
        q = min(a for a, _, _ in reports)
        return [
            [q.numerator, q.denominator],
            [[X[h], j, i] for h, (a, j, i) in enumerate(reports) if a == q],
        ]

    results = [best(z) for z in (P[:56], P[:72], np.concatenate((P[:56], P[72:])))]
    initial = results[0][1][0][0]
    assert initial == 29486
    return {
        "winners": results,
        "grades": [
            [g, deployment(P, X, g, initial, fees)] for g in (90, 91, 92, 95, 98, 99)
        ],
    }


def rotations(Z):
    return group([(d, k, t.T.tolist()) for d, k, t in Z])[0]


def run(times, inputs):
    z = get("gradebook", inputs)
    b = historical()
    control = controls(b)
    x = bind(z)
    y = bind(z, True)
    future = [ledger(x), ledger(y)]
    X = options()
    P = price(X, np.concatenate([windows(t) for t in [b, *future]]))
    # Only the 175 admitted supports can be called at these two caps.
    visible = np.flatnonzero((P[:56, :, 0] * 100 <= P[:56, :, 1] * 91).all(0))
    assert visible.tolist() and len(visible) == 175
    costs = np.concatenate([windows(ledger(x, h)) for h in range(1, 16)])
    fixed = price([X[i] for i in visible], costs).reshape(15, 16, len(visible), 3)
    fees = np.zeros((16, 16, len(X), 3), dtype=np.int64)
    fees[0] = P[56:72]
    fees[1:, :, visible, :] = fixed
    result = evaluate(X, P, fees)
    result["controls"] = control
    R = rotations(b)
    F, G = map(rotations, future)
    result["duals"] = [
        solve_game(j, H, True) for j, H in enumerate((F, G, R + F, R + G))
    ]
    return result
