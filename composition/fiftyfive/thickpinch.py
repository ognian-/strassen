"""Conductor thickness, finite Abel extensions and literal addresses."""

from itertools import product

import numpy as np
import sympy as sp

from ..fiftyfour import jetobstruction
from ..fiftyfour.arclabels import pairs
from ..fiftyfour.arcprices import cases


def rah(e):
    X, a, b, s, u, y = sp.symbols("X a b s u y")

    def div(n):
        return sum(a**j * X ** (n - j - 1) for j in range(n))

    f = b * b - s * b * a**e - a ** (2 * e + 1)
    M = sp.Matrix([[b, div(2 * e + 1) + s * b * div(e)], [X - a, s * X**e - b]])
    assert sp.expand(M.det() + X ** (2 * e + 1) + f) == 0
    A = u * (u - s)
    B = A**e * (s - u)
    K = sp.Matrix([[u * X**e, X - A], [X ** (2 * e), (s - u) * X**e]])
    H = sp.Matrix([[(u - s) * div(e), 1], [1, 0]])
    assert H.det() == -1
    assert (M * H - H * K).subs({a: A, b: B}).applyfunc(sp.expand).is_zero_matrix
    assert sp.expand(f.subs({a: A, b: B})) == 0
    assert (
        sp.expand(f.subs(b, y + s * a**e / 2) - y * y + a ** (2 * e) * (a + s * s / 4))
        == 0
    )
    return [e, 2 * e, 2 * e + 1, 2 * e - 1]


def ramification():
    J = jetobstruction.run({}, None)
    base = sp.sqrt(-3)
    v = sp.Symbol("v")
    results = []
    for rec in J["two_fibres"]:
        c = sp.sympify(rec["log_ratio"])
        assert sp.simplify(c + base / 3) == 0
        for e in range(1, 8):
            P = 1 + c * v**e
            # Detect on the entire nonreduced fibre after a change of parameter.
            for k in (1, 3, 5):
                new = sp.Poly(sp.rem(P.subs(v, 2 * v + v * v) ** k, v ** (2 * e), v), v)
                assert new.nth(0) == 1 and all(not new.nth(i) for i in range(1, e))
                assert sp.simplify(new.nth(e) - k * (2**e) * c) == 0
            results.append([e, 2 * e, e + 1])
    return results


def count(q, N, r, M, e):
    h = (M + 1) // 2
    v = 0
    for (k, j, square), m in cases(q, N, r).items():
        if j == N:
            stop = min(N, h, e * k + (N + 1) // 2)
            v += m * q ** (N - stop)
        elif k == N or 2 * e * k + j >= M:
            v += m * q ** max(0, N - h)
        elif square and not j % 2:
            t = j // 2
            if e * k + t >= N:
                v += m
            else:
                v += 2 * m * q ** (N - min(N, M - e * k - t, N + e * k - t))
    return v


def horizon(N, r, e):
    return max(2 * N - 1, N + 2 * e * min(N - 1, 2 * r))


def first_change(e, N, M, r):
    if not r:
        return N >= e + 2 and M >= 2 * e + 2
    return (N >= 2 * r + 2 and M >= 2 * r * (2 * e + 1) + 2) or (
        r > 1 and N >= 2 * e + 3 and M >= 4 * e + 4
    )


def columns(p, M, e, r):
    mod = p**M
    assert mod**2 < 2**62
    a = np.arange(0, mod, p, dtype=np.int64)
    A = [a // p**j % p for j in range(M)]

    def step(v):
        return [
            sum((v[t] * A[i - t] for t in range(i + 1)), np.zeros_like(a)) % p
            for i in range(M)
        ]

    def pack(v):
        return sum(u * p**i for i, u in enumerate(v))

    Y = step(A)
    W = Y
    mixed = a * a % mod
    for _i in range(2 * e - 2):
        W = step(W)
        mixed = mixed * a % mod
    V = step(W)
    F = [(x + (W[i - 2 * r] if i >= 2 * r else 0)) % p for i, x in enumerate(V)]
    return a, pack(Y), pack(F), a * a % mod, mixed * ((a + p ** (2 * r)) % mod) % mod


def literal(p, e, r, M):
    a, Y, F, Z, G = columns(p, M, e, r)
    A, B = pairs(a, F, Y)
    C, D = pairs(a, G, Z)
    examples = []
    for N in range(1, M + 1):
        m = p**N
        S = np.unique((A % m) * m + B % m)
        T = np.unique((C % m) * m + D % m)
        assert len(S) == len(T) == count(p, N, r, M, e)
        if not np.array_equal(S, T):
            examples.append(N)
    assert examples == [i for i in range(1, M + 1) if first_change(e, i, M, r)]
    return [p, e, r, M, len(A), min(examples, default=0)]


def leading(e, p):
    # Check all single higher digits on the first exceptional ball.
    assert p == 2 * e + 1
    M = 2 * p + 5

    def valuation(z):
        k = 0
        while z % p == 0 and k < M:
            k += 1
            z //= p
        return k

    X = p * p
    for r in (2, 3, M):

        def f(a, r=r):
            return a ** (p - 1) * (a + p ** (2 * r))

        for d, j in product(range(1, 4), range(1, p)):
            a = X * (1 + j * p**d)
            assert valuation(f(a) - f(X)) == 2 * p + d + 1
            assert min(2 * p + p * d, 2 * p + d + 2 * r - 2) >= 2 * p + d + 2
    return [e, p, M, p ** (M - 2 * p - 2), p ** (2 * p - 1), p ** (2 * p)]


def run(times, inputs):
    levels = []
    for q, e, N, r in product((3, 5), range(1, 6), range(2, 13), range(7)):
        h = horizon(N, r, e)
        c = count(q, N, r, h, e)
        assert count(q, N, r, h - 1, e) > c == count(q, N, r, h + 2, e)
        if q == 5 and N == 8 and e in (1, 2, 3):
            levels.append([e, r, h, count(q, N, r, N, e), c])
    cases0 = [
        literal(p, e, r, M)
        for p, M in ((3, 7), (3, 8), (5, 6))
        for e, r in product(range(1, 4), range(5))
    ]
    return {
        "conductor": [rah(i) for i in range(1, 7)],
        "ramified": ramification(),
        "last_correction": levels,
        "literal": cases0,
        "message": [leading((p - 1) // 2, p) for p in (3, 5, 7, 11)],
    }
