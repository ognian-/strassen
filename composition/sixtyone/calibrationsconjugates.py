"""Conjugate golden tables with rational disjoint answers on the missing half."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftynine.pentagon import H
from .calibrations import old, save


def matrices(g):
    X = old(59, "pentagon")
    W = np.array([[H(i, j) for j in range(16)] for i in range(16)])
    left, right = np.asarray(X["maps"], dtype=np.int64)[2 * g : 2 * g + 2]

    def flat(a, b):
        return (a[:, None, :] * b[None, :, :]).reshape(49, 16)

    x, y = left.transpose((2, 0, 1))
    r, s = right.transpose((2, 0, 1))
    return (flat(x, r) + flat(y, s)) @ W, (flat(x, s) + flat(y, r) + flat(y, s)) @ W


def groups(g):
    X = old(59, "pentagon")
    V = X[("s", "r")[g]]
    A, B = [
        ([1, 3, 5, 11, 12], [6, 10, 13, 15, 14]),
        ([7, 10, 12, 14, 15], [2, 3, 13, 8, 4]),
    ][g]
    q = [sum(H(i, j) for i in X[("r", "s")[g]]) for j in range(16)]
    assert [q[i] for i in [0, *A, *B, *V]] == [5] + [-3] * 5 + [1] * 10
    return A, B, [V[(1 + g) * i % 5] for i in range(5)]


def answers(g):
    A, B, V = groups(g)
    C = np.zeros((16, 16), dtype=np.int64)
    for k in range(5):
        d = C.copy()
        d[V, V[k:] + V[:k]] = 1
        yield -5, d
    Y = (
        [
            [1, 1, 0, -1, 0, 0, 0, 0, 0, 1],
            [1, 0, 0, 0, 0, 1, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 1, 1, -1, 0, 0],
            [0, -1, 0, 1, 1, 1, 1, 0, -1, 0],
            [1, 1, 0, -1, 0, 0, 0, 0, 0, 1],
        ],
        [
            [0, 0, 0, 0, 1, -1, 1, 1, 0, 0],
            [0, 0, 0, 1, 0, 0, 1, 0, 1, -1],
            [0, 1, 1, 0, -1, 0, 0, 0, 1, 0],
            [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
        ],
    )
    for i, T in enumerate(Y):
        c = C.copy()
        c[V[2 * i], 0] = 1
        c[np.ix_(V, A)] = np.array(T)[:, :5].T
        c[np.ix_(V, B)] = np.array(T)[:, 5:].T
        yield 5, c
        yield 5, c.T
    rates = (
        {
            (0, 2, 0): 2,
            (1, 1, 0): -2,
            (1, 2, 1): 1,
            (2, 0, 0): 2,
            (2, 1, 1): 1,
            (2, 2, 1): 3,
        },
        {
            (0, 0, 0): -4,
            (0, 1, 0): -2,
            (1, 0, 0): -2,
            (1, 1, 1): -2,
            (1, 2, 0): -4,
            (2, 1, 0): -4,
            (2, 2, 0): -2,
        },
    )
    for D in rates:
        c = C.copy()
        W = ([0], A, B)
        for i, j in product(range(3), repeat=2):
            for r, p in enumerate(W[i]):
                for s, q in enumerate(W[j]):
                    c[p, q] = D.get((i, j, int(bool(i * j) and r != s)), 0)
        yield 50, c


def proof(g):
    A, B, V = groups(g)
    a, b = matrices(g)
    I = np.eye(7, dtype=np.int64).ravel()
    target = np.outer(I, I)
    # Quotient by the identity. M_A = r M_B, r=phi-1 or -phi.
    l, m = a - I[:, None] * a[0], b - I[:, None] * b[0]
    s, t = g - 1, 1 - 2 * g
    assert np.array_equal(l[:, A], s * l[:, B] + t * m[:, B])
    assert np.array_equal(m[:, A], t * l[:, B] + (s + t) * m[:, B])
    assert not l[:, V].sum(axis=1).any() and not m[:, V].sum(axis=1).any()
    # With the chosen orientation, adjacency has eigenvalue conjugate r.
    for i, j in enumerate(V):
        k, h = V[i - 1], V[(i + 1) % 5]
        assert np.array_equal(l[:, k] + l[:, h], (s + t) * l[:, j] - t * m[:, j])
        assert np.array_equal(m[:, k] + m[:, h], -t * l[:, j] + s * m[:, j])
    # A nonzero minor over the field of nine elements for the B classes.
    from ..sixty import batchreturn as f

    was = f.MOD
    try:
        f.MOD = 3
        assert (
            len(
                f.gaussian(
                    [
                        [f.F(int(x)) for x in row]
                        for row in np.vstack((l[:, V], m[:, V]))
                    ]
                )[1]
            )
            == 4
        )
        assert (
            len(
                f.gaussian(
                    [
                        [f.F(int(x), int(y)) for x, y in zip(u, v, strict=True)]
                        for u, v in zip(l[:, B], m[:, B], strict=True)
                    ]
                )[1]
            )
            == 5
        )
    finally:
        f.MOD = was
    seen = np.zeros((16, 16), dtype=bool)
    R = []
    for d, C in answers(g):
        assert not np.any(seen & C.astype(bool))
        seen |= C.astype(bool)
        assert np.array_equal(a @ C @ (a + b).T - b @ C @ b.T, d * target)
        assert not np.any(b @ C @ a.T - a @ C @ b.T)
        R.append(
            [
                d,
                [
                    [int(i), int(j), int(C[i, j])]
                    for i, j in zip(*C.nonzero(), strict=True)
                ],
            ]
        )
    return {"a": A, "b": B, "v": V, "slots": int(seen.sum()), "answers": R}


def exact(columns):
    # Solve [C|rhs] on the selected support. Column Euclidean norms at
    # most 2 certify rank decisions modulo 131 for each of the minors.
    k = len(columns)
    A = [list(row) for row in zip(*columns, [0] * 5 + [1, 1], strict=True)]
    p = {}
    for j in range(k):
        v = next((i for i in range(len(p), 7) if A[i][j]), None)
        if v is None:
            continue
        r = len(p)
        w = pow(A[v][j], -1, 131)
        A[v], A[r] = A[r], [w * x % 131 for x in A[v]]
        for i in range(7):
            if r != i and A[i][j]:
                x = A[i][j]
                A[i] = [(a - x * b) % 131 for a, b in zip(A[i], A[r], strict=True)]
        p[j] = r
    if any(v[-1] for v in A[len(p) :]):
        return False
    return all(
        A[r][-1] or any(A[r][j] for j in range(k) if j not in p) for r in p.values()
    )


def active(x):
    return [j for j in range(5) if x >> j & 1]


def upper():
    def rotate(x, i, d):
        return sum(1 << ((d * j + i) % 5) for j in active(x))

    Z = [x for x in range(1, 32) if x.bit_count() <= 3]
    triples = sorted(
        {
            min(
                tuple(sorted(rotate(x, i, d) for x in v))
                for i, d in product(range(5), (1, -1))
            )
            for v in product(Z, repeat=3)
            if v[0] | v[1] | v[2] == sum(v)
        }
    )
    M = []
    for u, j in product(range(3), range(5)):
        t = [int((j - i) % 5 in {1, 4}) for i in range(5)]
        r = [int(i == j) for i in range(5)]
        a = (
            [x + y for x, y in zip(t, r, strict=True)]
            if u == 0
            else [-x for x in (t if u == 1 else r)]
        )
        M.append(a + [int(u == 0), int(u == 1)])
    D = {}
    for h in sorted({p for v in triples for p in v}):
        D[h] = [
            a | (b << 5)
            for a, b in product(Z, repeat=2)
            if exact([M[j + 5 * i] for i, n in enumerate((h, a, b)) for j in active(n)])
        ]
    data = []
    for h, k, m in triples:
        assert h == 1
        R = Counter(
            a for a in D[h] for b in D[k] if not a & b for c in D[m] if not (a | b) & c
        )
        data.append([[h, k, m], [[u & 31, u >> 5, r] for u, r in sorted(R.items())]])
    return data


def run():
    return {"proof": [proof(0), proof(1)], "triples": upper()}


if __name__ == "__main__":
    save(run())
