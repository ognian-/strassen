"""Integral readback under two independent choices of label."""

from itertools import product
from math import gcd

import numpy as np

from ..fiftyfour.areas import basis as primitive
from ..fiftyfour.areas import subsets, up
from ..liv_pilot.cm import basis, pairing, probe


def turn(x, j):
    b = 1 << j
    return {k ^ b: (v if k & b else -v) for k, v in x.items()}


def act(x, i, j):
    for k in range(i % 4):
        x = turn(x, 0)
    for k in range(j % 4):
        x = turn(x, 1)
    return x


def neg(x):
    return {k: -v for k, v in x.items()}


def crossed(p):
    # Signed cross product R14 R32, with the sign giving positive all-a.
    W = {0: 1, 9: 1, 6: 1, 15: 1}
    if p == 2:
        return W
    A, B = basis(p - 2)
    return {
        u + (v << 4): a * b
        for Z, Y in [(W, A), (neg(turn(W, 0)), B)]
        for u, a in Z.items()
        for v, b in Y.items()
    }


def cm(p):
    U, V = basis(p)
    W = crossed(p)
    R = probe(p, set())
    assert turn(U, 0) == V and turn(U, 1) == neg(V)
    assert act(R, 1, 1) == R and act(U, 1, 1) == U
    Y = act(W, 1, 1)
    assert not (W.keys() & Y.keys()) and W | Y == U
    trials = []
    for group, column, price in [(4, U, 2), (16, W, 4), (16, U, 8)]:
        Q = list(product(range(4), range(1 if group == 4 else 4)))
        maps = [act(column, i, j) for i, j in Q]
        rows = [[(-1) ** p * pairing(p, act(R, i, j), v) for v in [U, V]] for i, j in Q]
        for c, v in enumerate([U, V]):
            out = {}
            for z, row in zip(maps, rows, strict=True):
                for k, t in z.items():
                    out[k] = out.get(k, 0) + t * row[c]
            assert {k: t for k, t in out.items() if t} == {
                k: price * (2**p) * t for k, t in v.items()
            }
        for i, j in Q:
            k = Q.index((i, j))
            for a, b in [(1, 0), (0, 1)]:
                q = ((i + a) % 4, (j + b) % 4) if group == 16 else ((i + a - b) % 4, 0)
                assert act(maps[k], a, b) == maps[Q.index(q)]
                x, y = rows[k]
                assert rows[Q.index(q)] == ([-y, x] if a else [y, -x])
        trials.append(price * (1 << p))
    return [p, len(W), *trials]


def bezout(x, y):
    if not y:
        return 1, 0
    a, b = bezout(y, x % y)
    return b, a - (x // y) * b


def partial(n, p):
    source = subsets(n, p)
    heads, Y = primitive(n, p, source)
    piv = np.array([source.index(h) for h in heads])
    T = Y.toarray()
    V = T[piv]
    inv = np.rint(np.linalg.inv(V)).astype(int)
    L = np.zeros(T.T.shape, int)
    L[:, piv] = inv
    assert np.array_equal(L @ T, np.eye(len(piv), dtype=int))
    return source, heads, T, L


def area(p, rates):
    a, b, c, d = rates
    assert gcd(a, b) == gcd(c, d) == 1
    alpha, beta = gcd(b * d, a * c), gcd(a * d, b * c)
    assert gcd(alpha, beta) == 1
    n = 2 * p - 2
    P, heads, Y, L = partial(n, p - 2)
    Q, _, Z, F = partial(n, p - 1)
    U = up(n, P, Q).toarray()
    # Read a middle class in coordinates both included and only first included.
    # Its complementary entries are addressed in the same row order.
    z = len(heads)
    X = np.zeros((len(Q), z), int)
    for i, h in enumerate(heads):
        stack = []
        for j in range(n):
            if h >> j & 1:
                stack.pop()
            else:
                stack.append(j)
        _, last = stack
        assert len(stack) == 2
        for u, t in zip(P, Y[:, i], strict=True):
            if t:
                X[Q.index(u | (1 << last)), i] = -t
    assert np.array_equal(U.T @ X, -Y) and not (U.T @ Z).any()
    A = np.column_stack([np.zeros((len(P), Z.shape[1]), int), Y])
    B = np.column_stack([Z, X])
    raw = np.vstack([a * c * A, b * d * A, a * d * B, b * c * B])
    multiplier = np.array([beta] * Z.shape[1] + [1] * z)
    assert not (raw % multiplier).any()
    sat = raw // multiplier
    eye = np.eye(len(sat), dtype=int)
    k = len(P)
    r = len(Q)
    u, v = bezout(a * c, b * d)
    first = u * eye[:k] + v * eye[k : 2 * k]
    u, v = bezout(a * d, b * c)
    second = u * eye[2 * k : 2 * k + r] + v * eye[2 * k + r :]
    u, v = bezout(alpha, beta)
    section = L @ (u * first - v * U.T @ second)
    read = np.vstack([F @ (second - beta * X @ section), section])
    assert np.array_equal(read @ sat, np.eye(sat.shape[1], dtype=int))
    ret = (beta // multiplier)[:, None] * read
    assert np.array_equal(ret @ raw, beta * np.eye(len(multiplier), dtype=int))
    assert np.array_equal(raw @ (ret @ sat), beta * sat)
    # Principal angles from exactly computed inner products.
    K = np.vstack([np.zeros((2 * k, Z.shape[1]), int), Z, Z])
    D = np.vstack([2 * Y, 2 * Y, -U @ Y, -U @ Y])
    weights = np.repeat([a * c, b * d, a * d, b * c], [k, k, r, r])
    assert not (K.T @ (weights[:, None] ** 2 * D)).any()
    cos = []
    for T, H, M in ((K, Z, [0, 0, 1, 1]), (D, Y, [4, 4, 2, 2])):
        gain = []
        for h in range(3):
            values = np.array([a * c, b * d, a * d, b * c])
            w = int(M @ (values**h))
            assert np.array_equal(T.T @ (weights[:, None] ** h * T), w * (H.T @ H))
            gain.append(w)
        i, j, l = gain
        g = gcd(j * j, i * l)
        cos.append([T.shape[1], j * j // g, i * l // g])
    return {
        "pairs": p,
        "rates": list(rates),
        "cancellations": [alpha, beta],
        "index": beta ** Z.shape[1],
        "angle_squared": cos,
        "least": beta,
    }


def run(times, inputs):
    return {
        "cm": [cm(p) for p in range(2, 7)],
        "reference": [
            area(p, rates)
            for p in range(2, 6)
            for rates in [(3, 2, 3, 2), (3, 2, 2, 3), (3, 2, 9, 4), (2, 3, 5, 7)]
        ],
    }
