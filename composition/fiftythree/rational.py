"""One-sided Farey brackets for the moving critical slope."""

from fractions import Fraction as Q
from math import gcd, isqrt

from ..fiftytwo.clocks import D, hi, lo
from .common import old


def U(x):
    return (D * x - lo) / (hi - lo)


def evaluate(A, x):
    a, b, c = A
    return a + x * (b + c * x)


def bracket(E, N):
    def sign(a, b):
        x = U(Q(a, b))
        if x <= 0:
            return False
        return x >= 1 or evaluate(E, x) > 0

    a, b = 0, 1
    c, d = 1, 1
    steps = 0
    while b + d <= N:
        top = sign(a + c, b + d)
        x, y, v, w = (c, d, a, b) if top else (a, b, c, d)
        l, r = 1, 1 + (N - y) // w
        while r - l > 1:
            m = (l + r) // 2
            if sign(x + m * v, y + m * w) == top:
                l = m
            else:
                r = m
        if top:
            c, d = c + l * a, d + l * b
        else:
            a, b = a + l * c, b + l * d
        steps += 1
    assert (
        b * c - a * d == 1 and max(b, d) <= N < b + d and not sign(a, b) and sign(c, d)
    )
    return Q(a, b), Q(c, d), steps


def isolate(A, l, r, bits=280):
    assert evaluate(A, l) < 0 < evaluate(A, r)
    for _ in range(bits):
        m = (l + r) / 2
        if evaluate(A, m) < 0:
            l = m
        else:
            r = m
    return l, r


H, J = Q(390417, 10**7), Q(390419, 10**7)


def row(W, u):
    return tuple(i + u * j for i, j in zip(W[::2], W[1::2]))


def speed(W):
    _a, b, c, d, e, f = W
    t = [
        -D * x
        for x in (
            b + d * H + f * H**2,
            b + d * J + f * J**2,
            b + d * (J + H) / 2 + f * J * H,
        )
    ]
    v = [(hi - lo) * (c + d * u + 2 * h * (e + f * u)) for h in (H, J) for u in (0, 1)]
    assert min(t) > 0 and min(v) > 0
    return min(t) / max(v), max(t) / min(v)


def run(times, inputs):
    z = old("clocks")
    E = list(map(int, z["E"]))
    W = list(map(int, z["W"]))
    A, B, C = E
    assert B * B > 4 * A * C and isqrt(B * B - 4 * A * C) ** 2 != B * B - 4 * A * C
    k = hi - lo
    P = [A * k * k - B * k * lo + C * lo * lo, D * (B * k - 2 * C * lo), C * D * D]
    P = [u // gcd(*P) for u in P]
    den = max(abs(P[1]), abs(P[1] + 2 * P[2]))
    l, r = Q(0), Q(1)
    u, v = isolate(E, l, r)
    a, b = (lo + k * u) / D, (lo + k * v) / D
    left, right = isolate(row(W, u), H, J)[0], isolate(row(W, v), H, J)[1]
    m, M = speed(W)
    assert Q(762, 1000) < m < M < Q(764, 1000)
    L, N = 0, D
    while N - L > 1:
        mid = (L + N) // 2
        if U(bracket(E, mid)[0]) > 0:
            N = mid
        else:
            L = mid
    records = []
    for n in [L, N, *[10**j for j in range(1, 31) if 10**j > N]]:
        x, y, steps = bracket(E, n)
        assert x < a < b < y
        for t in (x, y):
            assert abs(evaluate(P, t)) * t.denominator**2 >= 1
        data = [n, str(x), str(y), steps]
        if n > L:
            X, Y = isolate(row(W, U(x)), H, J)
            assert m * (a - x) <= left - Y <= right - X <= M * (b - x)
            data.extend(
                [str(X), str(Y), float((left - Y) * n * n), float((left - Y) / (a - x))]
            )
        records.append(data)
    return {
        "first": N,
        "gapDen": str(den),
        "radius": list(map(str, [left, right])),
        "slope": list(map(str, [a, b])),
        "speed": [float(m), float(M)],
        "brackets": records,
    }
