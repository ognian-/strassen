"""Three sales, one limited seat and optional payment at an intermediate date."""

from functools import cache
from itertools import permutations

import numpy as np

from composition.fiftyfour.common import past
from composition.fiftyfour.offers import weight

M = past(54, "offers")
D = np.asarray(M["early"])
L = np.asarray(M["late"])
V = [(a, b, h) for h in range(4) for a, b in permutations(range(15), 2)]
IX = {v: j for j, v in enumerate(V)}
INF = 1000000


@cache
def edges(rule):
    arcs = []
    for a, b, h in V:
        opts = [(IX[a, b, h], a, a, 0)]
        for i in [0, 1]:
            k = h | 1 << i
            if (
                (rule == "locked" and i == 0)
                or (rule == "survive" and k == 3)
                or (rule == "replace" and i == 0 and h & 1)
            ):
                continue
            for r in range(15):
                if r in (a, b):
                    continue
                opts.append(
                    (
                        IX[r, b, k] if not i else IX[a, r, k],
                        b if i else a,
                        r,
                        int(h != k),
                    )
                )
        arcs.append(opts + [(0, 0, 0, -1)] * (27 - len(opts)))
    return np.asarray(arcs).transpose(2, 0, 1)


SCALE = 4
RULES = ("locked", "survive", "replace", "free")


def rates(dual):
    return (
        np.array(M["w"])
        if not dual
        else sum(np.array(list(map(weight, x))) for x in M["targets"])
    )


def data(rule, t, u, s, dual):
    J, A, B, F = edges(rule)
    U = np.where(F < 0, INF, rates(dual)[A] * F * s)
    early = U[:210] + D[A[:210], B[:210]] * t
    middle = U + D[A, B] * u
    final = []
    for d, req in zip([0, 1, 1], ([4], [5], [2, 5])):
        ok = np.array([set(req) <= {a, b} for a, b, h in V])
        final.append(np.where(ok[J], SCALE * L[d, A, B] + U, INF))
    a, b, c = (v.min(axis=1) for v in final)
    options = [middle + v[J] for v in (a, b, c, np.maximum(a, b), np.maximum(a, c))]
    A, B, C, X, Y = (early + v.min(axis=1)[J[:210]] for v in options)
    assert np.all(B <= C)
    S = np.maximum(A, B)
    blind = np.maximum(X, C).min(axis=1)
    target = np.maximum(A.min(axis=1), C.min(axis=1))
    out = [Y.min(axis=1), target, np.maximum(A, C).min(axis=1), blind, C, S, X, A]
    return out, (J, final, options, Y)


def prices(U):
    Y0, T, E, B, C, S, _X, _A = U
    good = (C < B[:, None]) & (S < T[:, None])
    left = np.where(good, C - T[:, None], INF).min(axis=1)
    right = np.where(good, B[:, None] - S, 0).max(axis=1)
    benefit = B - T
    gain = np.maximum(0, B - np.maximum(C, S + benefit[:, None]).min(axis=1))
    feasible = Y0 < INF
    assert np.array_equal(left < right, gain > 0) and np.all(gain[~feasible] == 0)
    assert np.all(left >= 0) and np.all(E >= T) and np.all(E <= Y0)
    assert np.all(np.maximum(C, S + (B.min() - T.min())) >= B.min())
    return left, right, gain


def matching():
    for k, (source, rows) in enumerate(M["served"]):
        for omitted, match in rows[1]:
            assert {o for o, i, v in match} == set(range(15)) - set(omitted)
            assert len({i for o, i, v in match}) == len(match) == 13
            assert all(
                source[i] ^ v == M["targets"][k % 2][o] and v in (0, 11)
                for o, i, v in match
            )
    # Direct transfer inequality at the crossing for the only required destinations.
    for j, d in [(0, 4), (1, 5), (1, 2)]:
        for i, k in permutations(range(15), 2):
            assert L[j, i, d] * D[i, k] + L[j, k, d] * D[i, d] >= L[j, i, d] * D[i, d]
    assert min(L[1, i, 2] for i in range(15) if i != 2) == 8
    assert min(L[1, i, 5] for i in range(15) if i != 5) == 6
    assert (
        L[1, 4, 2] == D[4, 2] == 9 and D[2, 4] <= D[2, 5] and L[0, 2, 4] <= L[1, 2, 5]
    )
    assert all(2 * min(rates(z)) >= rates(z)[4] for z in (False, True))


def rows(rule, t, u, s, dual, *, positive=False):
    U, (J, F, O, Y) = data(rule, t, u, s, dual)
    y, target, late, blind, C, S, X, A = U
    left, right, gain = prices(U)
    W = rates(dual)
    ledger = {}
    policies = []
    for i in np.flatnonzero(y < INF):
        a, b, _ = V[i]
        if positive and (not gain[i] or not left[i]):
            continue
        if rule in ("survive", "free") and a > b:
            continue

        def step(q, kind, goal, fee=0, i=i):
            j = J[i, q]
            k = J[j, np.argmin(O[kind][j])]
            h = J[k, np.argmin(F[goal][k])]
            total = fee
            for z, x, v in [
                (i, j, t * D),
                (j, k, u * D),
                (k, h, SCALE * L[int(goal != 0)]),
            ]:
                old, now = V[z], V[x]
                for l in (0, 1):
                    total += int(v[old[l], now[l]])
                    if not old[2] & (1 << l) and now[2] & (1 << l):
                        total += int(W[old[l]]) * s
            assert set(M["requirements"][[0, 1, 3][goal]]) <= set(V[h][:2])
            path = (int(j), int(k), int(h), int(fee), int(total))
            return ledger.setdefault(path, len(ledger)), total

        def record(bill, p, q, r):
            ans = [p, q, p, r]
            assert max(v for _, v in ans) == bill
            return [
                int(bill),
                [v for v, _ in ans],
                [j for j, (_, v) in enumerate(ans) if v == bill],
            ]

        q = Y[i].argmin()
        no = record(y[i], step(q, 4, 0), step(q, 4, 1), step(q, 4, 2))
        q0 = A[i].argmin()
        q1 = C[i].argmin()
        first = record(target[i], step(q0, 0, 0), step(q1, 2, 1), step(q1, 2, 2))
        q = np.maximum(A[i], C[i]).argmin()
        later = record(late[i], step(q, 0, 0), step(q, 2, 1), step(q, 2, 2))
        q = np.maximum(X[i], C[i]).argmin()
        event = record(blind[i], step(q, 3, 0), step(q, 3, 1), step(q, 2, 2))
        win = []
        if gain[i] > 0:
            f = int(blind[i] - target[i])
            q = np.maximum(S[i] + f, C[i]).argmin()
            better = record(
                blind[i] - gain[i], step(q, 0, 0, f), step(q, 1, 1, f), step(q, 2, 2)
            )
            win = [int(left[i]), int(right[i]), f, int(gain[i]), better]
        policies.append([a, b, no, first, later, event, win])
    return {
        "rule": rule,
        "prices": [t, u, s, int(dual)],
        "free": [int(q.min()) for q in U[:4]],
        "paths": list(ledger),
        "rows": policies,
    }


def run(times, inputs):
    matching()
    outcomes = []
    for rule in RULES:
        for dual in (False, True):
            outcomes.append(rows(rule, 3, 1, 2, dual))
    # Positive signal thresholds over a second price panel.
    extra = []
    for rule in RULES:
        for dual in (False, True):
            positive = 0
            samples = []
            for t, u, s in [
                (1, 3, 2),
                (2, 2, 2),
                (4, 4, 2),
                (0, 1, 0),
                (1, 2, 1),
                (3, 2, 0),
                (3, 2, 4),
                (4, 0, 8),
            ]:
                U, _ = data(rule, t, u, s, dual)
                l, _r, g = prices(U)
                assert np.all(g == 0) if rule == "locked" else True
                positive += int((g > 0).sum())
                samples.append(
                    [
                        t,
                        u,
                        s,
                        [int(z.min()) for z in U[:4]],
                        int((g > 0).sum()),
                        int(g.max()),
                        int(((l > 0) & (g > 0)).sum()),
                    ]
                )
            extra.append([rule, int(dual), positive, samples])
    return {
        "panels": outcomes,
        "more": extra,
        "shift": [rows("replace", 1, 2, 1, z, positive=True) for z in (False, True)],
    }
