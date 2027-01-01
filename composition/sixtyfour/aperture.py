"""One transported calibration on the two original shell laws."""

from functools import cmp_to_key
from itertools import combinations as choose
from math import acos, degrees, sqrt

from ..sixtytwo.angular import angles, canonical, cmp, negative, product, sign
from ._write import emit


def first(p):
    rows = angles(p, p)
    n = len(rows)

    def mass(k, a, b):
        return (k & 15).bit_count() * a + (k >> 4).bit_count() * b

    u = [mass(k, 6, 12) for k in range(1024)]
    v = [mass(k, 15, 6) for k in range(1024)]

    def test(i, j):
        M = [0] * 10
        for t in range(i, j + 1):
            for h, d in enumerate(rows[t % n][1]):
                M[h] |= d
        Q = [0] * 1024
        for k in range(1, 1024):
            q = k & -k
            a = Q[k] = Q[k - q] | M[q.bit_length() - 1]
            if u[k] > v[a]:
                return False
        return True

    j = 0
    A = []
    for i in range(n):
        while not test(i, j):
            j += 1
        assert j < i + n
        A.append((rows[i][0], rows[j % n][0]))
    return A


def turn(a, b):
    return sign(*product(a, b)[2:])


def cost(W, active, scale):
    R = [g for j in active for g in W[j]]
    records = []
    best = None
    for start in sorted({s for g in R for s, _ in g}, key=cmp_to_key(turn)):
        ends = []
        for g in R:
            x, y = next(((a, b) for a, b in g if turn(a, start) >= 0), g[0])
            assert not (turn(start, x) > 0 and turn(x, y) > 0)
            ends.append(y if turn(start, y) <= 0 else negative(y))
        end = min(
            ends,
            key=cmp_to_key(
                lambda a, b, start=start: cmp(
                    product(a, start)[:2], product(b, start)[:2]
                )
            ),
        )
        c = product(end, start)[:2]
        if best is None or cmp(c, best) > 0:
            best = c
            records = []
        if c == best:
            records.append((start, end))
    a, b = best
    return [
        active,
        best,
        round(degrees(acos((a + b * sqrt(3)) / scale**2)) / 4, 10),
        records,
    ]


def shells(N, X):
    R = {p: first(p) for p in (13, 37)}

    def axis(t, p):
        def step(x):
            return canonical(tuple(v * (481 // p) for v in product(x, t)))

        return sorted(
            ((step(x), step(y)) for x, y in R[p]),
            key=cmp_to_key(lambda a, b: turn(a[0], b[0])),
        )

    W = [[axis(t, p) for p in R] for t in X]
    return [cost(W, A, 16 * 481 * N) for n in (1, 2, 3) for A in choose(range(3), n)]


def demo():
    return shells(5, [(5, 0, 0, 0), (3, 0, 4, 0), (3, 0, -4, 0)])


def matrices():
    import numpy as np

    from ..sixtyone.aperture_transport import records, rotation, slots, table

    F = np.diag([1] * 4 + [-1] * 4)
    U = np.kron(rotation(3), F)
    L = 2 * np.eye(24, dtype=int) - U - U.T
    assert np.array_equal(U @ U @ U, np.kron(np.eye(3), F))
    assert np.array_equal(L @ np.tile(np.eye(8, dtype=int)[2], 3), np.zeros(24))
    assert set.intersection(*(slots(t, 1) for t in (0, 1, 2))) == {3}
    K = records(0, 1)
    assert all(records(t, 1) == K for t in (1, 2))
    E = np.eye(3, dtype=int)
    Z = np.zeros_like(E)
    a = 5 * E, Z
    b = np.array([[5, 0, 0], [0, -3, -4], [0, 4, -3]]), Z
    c = b[0].T, Z
    d = (
        np.array([[-1, 0, 0], [0, 3, -2], [0, 2, -3]]),
        np.array([[0, 2, 2], [2, 0, 0], [-2, 0, 0]]),
    )

    def prod(A, B):
        x, y = A
        u, v = B
        return x @ u + 3 * y @ v, x @ v + y @ u

    def adj(A):
        return tuple(t.T for t in A)

    def tr(A):
        assert not np.trace(A[1])
        return int(np.trace(A[0]))

    def consistent(A, B):
        return all(np.array_equal(x, y) for x, y in zip(A, B, strict=True))

    M = table()
    assert np.array_equal(M[1:4, 5:, 4].T, E)
    for X in (a, b, c, d):
        assert consistent(prod(adj(X), X), (25 * E, Z))
        # The mixed map before undoing the pullback is right multiplication
        # by e4 from the fixed quaternion to the other four coordinates.
        assert consistent(prod((M[1:4, 5:, 4].T, Z), X), X)
    probes = (np.array([[0], [1], [-2]]), np.array([[1], [0], [0]]))
    rows = []
    for A in [(a, b, c), (a, b, d)]:
        rel = [prod(adj(A[i]), A[j]) for i, j in choose(range(3), 2)]
        one = [prod(X, probes) for X in A]
        gram = [tr(prod(adj(u), v)) for u, v in choose(one, 2)]
        rows.append([[tr(x) for x in rel], tr(prod(rel[0], rel[1])), gram])
    assert rows[0][0] == rows[1][0] == [-5, -5, 11] and rows[0][2] == rows[1][2]
    assert [r[1] for r in rows] == [1875, -525]
    return {
        "pairs_25_order_625": rows,
        "trace": [str(t) for t in K["commutant"]],
        "runs": K["runs"],
    }


def run():
    from ..fiftyseven.choicesbase import past

    T = demo()
    assert abs(T[0][2] - past(63, "sharedangle")["threshold_deg"]) < 1e-8
    # The same shell comparison with a station removed, or one output suppressed.
    assert max(r[2] for r in T[:6]) < 13 < T[-1][2]
    return {
        "stations": T,
        "transport": matrices(),
        "control": shells(1, [(1, 0, 0, 0)] * 3)[-1],
    }


if __name__ == "__main__":
    emit(run)
