"""Exact interval repairs for individual starts of physical compiler problems."""

from ..fiftytwo.calendar import shrink, solve
from ._batch import Batch
from ._cut import check, layers, preprocess, source, summary, table
from ._swaps import Language, common
from .common import old


def verify(S, price, L, X, steps, base):
    assert check(S, L, price, X) == base
    Y = X[:]
    audit = []
    for batch in steps:
        Z = [0] * len(S)
        bills = []
        for i, j, x, y in batch:
            assert 0 <= i <= j < len(S) and x.bit_count() == y.bit_count() == 1
            for t in range(i, j + 1):
                assert not Z[t] & (x | y) and x & Y[t] and not y & Y[t]
                Y[t] ^= x | y
                Z[t] |= x | y
            bills.append(check(S, L, price, Y) - base)
        assert not bills[-1] and min(bills) >= 0
        audit.append(bills)
    return Y, audit


def failure(S, price, A, B):
    # Drop exactly the incompatible dates. Count all pairs that nest elsewhere.
    impossible = [
        i
        for i, (V, W) in enumerate(zip(A, B))
        if not any(not y & ~x for x in V for y in W)
    ]
    assert impossible == [34, 35]
    T = {(0, 0): (1, [])}
    for i, (V, W) in enumerate(zip(A, B)):
        U = {}
        for x, s in V.items():
            for y, t in W.items():
                if i not in impossible and y & ~x:
                    continue
                for p in s:
                    for q in t:
                        if (p, q) in T:
                            m, P = T[p, q]
                            U[x, y] = U.get((x, y), (0, None))[0] + m, P + [[x, y]]
        T = U
    n, P = T[0, 0]
    assert (
        check(S, 0, price, [u[0] for u in P]) == 29
        and check(S, 1, price, [u[1] for u in P]) == 21
    )
    charges = []
    for l, x, y in [(0, 10, 14), (0, 45, 14), (1, 14, 45), (1, 14, 10)]:
        Q = [g[:] for g in P]
        for t in impossible:
            assert (1 << x) & Q[t][l] and not (1 << y) & Q[t][l]
            Q[t][l] ^= (1 << x) | (1 << y)
        assert all(not b & ~a for a, b in Q)
        charges.append(
            [l, x, y, sum(check(S, k, price, [u[k] for u in Q]) for k in (0, 1))]
        )
    return {
        "blocked": impossible,
        "states": [[sorted(A[t]), sorted(B[t])] for t in impossible],
        "pairs": n,
        "witness": P,
        "repairs": charges,
    }


def prices(S, p, ab, known):
    a, A = layers(ab[0], p)
    b, B = layers(ab[1], p)
    X, Y = [solve(U, 1, lambda i, k: p[k])[1][0] for U in (S, shrink(S))]
    assert a + b == known[0] and check(S, 0, p, X) == a and check(S, 1, p, Y) == b
    record = {
        "bills": [a, b],
        "paths": [X, Y],
        "levels": [summary(A), summary(B)],
        "trials": [],
    }
    for width in range(1, 4):
        M, N = (
            (Language(A, X), Language(B, Y))
            if width == 1
            else (Batch(A, X, width), Batch(B, Y, width))
        )
        total, opt, moves = common(M, N)
        record["trials"].append([M.report(), N.report(), opt])
        record["nested"] = total
        if not total:
            assert known[1] > known[0]
            record["failure"] = failure(S, p, A, B)
            return record
        if moves is None:
            continue
        if width == 1:
            moves = [[[q] for q in side] for side in moves]
        U, u = verify(S, p, 0, X, moves[0], a)
        V, v = verify(S, p, 1, Y, moves[1], b)
        assert known[1] == a + b and all(not y & ~x for x, y in zip(U, V))
        assert (known[2] is not None) == (width == 1 and sum(map(len, moves)) <= 1)
        record.update(width=width, exchanges=moves, intermediate=[u, v])
        return record
    raise AssertionError


def run(times, inputs):
    result = []
    for (j, cap, S, P), (k, h, unit, tests) in zip(
        source(), old("calendar")["compiler"], strict=True
    ):
        assert (j, cap) == (k, int(h))
        ab = [preprocess(table(S, l)) for l in (0, 1)]
        rows = [
            prices(S, p, ab, known) for p, known in zip(P, [unit] + tests, strict=True)
        ]
        result.append({"program": j, "capacity": cap, "cases": rows})
    return result
