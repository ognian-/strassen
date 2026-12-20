"""Run as Python inside Sage. All intervals below use Arb, 320 bits."""

import json
from functools import lru_cache
from sage.all import RealBallField, matrix

R = RealBallField(320)
S = 10**14
t0 = R(28381) / 1000


def bounds(x, scale=S):
    return [int((x * scale).lower().floor()), int((x * scale).upper().ceil())]


def reading(t, j):
    if j == 0:
        return R(1), R(0)
    a = (3 * t * j / 4).sqrt()
    ci = a.Ci()
    si = a.Si() - R.pi() / 2
    sn, cs = a.sin(), a.cos()
    f = (cs * ci + sn * si - a.log() - R.euler_constant()).exp()
    return f, f * (cs * si - sn * ci) * a / (2 * t)


@lru_cache(None)
def terms(code):
    return [reading(R(code) / 10**9, j) for j in range(5)]


def responses(c, code):
    return [sum(x * v for x, v in zip(c, t)) for t in zip(*terms(code))]


def isolate(c):
    # Every accepted piece has fixed sign, or non-vanishing derivative
    # and opposite endpoint signs. Use bisection on the latter.
    counts = [0, 0]
    roots = []

    def recur(i, j):
        k = (i + j) // 2
        y, d = responses(c, k)
        h = R(j - k) / 10**9
        second = sum(map(abs, c[1:])) / (R(i) / 10**9) ** 2
        if abs(y) > h * (abs(d) + h * second / 2):
            counts[0] += 1
            return
        if abs(d) > h * second:
            counts[1] += 1
            a, p = responses(c, i)
            b, q = responses(c, j)
            if a * b > 0:
                return
            assert a * b < 0
            while j > i + 1:
                k = (i + j) // 2
                v = responses(c, k)[0]
                if v * a > 0:
                    i = k
                else:
                    assert v * a < 0
                    j = k
            roots.append([i, j, 1 if d > 0 else -1])
            return
        assert j > i + 1
        recur(i, k)
        recur(k, j)

    recur(20 * 10**9, 100 * 10**9)
    return dict(poly=c, roots=roots, leaves=counts)


def rounded(c, price):
    i, j = 28 * 10**9, 29 * 10**9
    d = sum(c)

    def sign(k):
        a = d - price * responses(c, k)[0]
        if a < 0:
            return -1
        assert a > 0
        return 1

    assert sign(i) == -1 and sign(j) == 1
    while j - i > 1:
        k = (i + j) // 2
        if sign(k) > 0:
            j = k
        else:
            i = k
    return [i, j]


def inverse():
    atoms = [reading(i * t0, 1)[0] if i else R(1) for i in range(37)]
    K = matrix(R, 7, 7, lambda i, j: atoms[i * j])
    op = matrix(R, 7, 7, lambda i, j: int(i >= j)) * K.inverse()
    err = op * K
    for i in range(7):
        for j in range(7):
            assert (err[i, j] - int(i >= j)).contains_zero() and abs(
                err[i, j] - int(i >= j)
            ) < R(10) ** -35
    gain = max(sum(abs(z) for z in row) for row in op)
    return dict(
        moments=[bounds(v, 10**33) for v in atoms],
        weights=[[bounds(z) for z in row] for row in op],
        gain=bounds(gain, 10**6),
    )


F = [1, 23, 4]


def mul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] += x * y
    return r


origin = mul(F, F)
arm = mul(F, [1, 24, 4])
union = [2 * a - o for a, o in zip(arm, origin)]
full = mul([1, 24, 4], [1, 24, 4])
# a-b has numerator origin-28 q F. d-union has numerator 840 q²-union.
u = [o - 28 * x for o, x in zip(origin, [0] + F + [0])]
v = [840 * (i == 2) - y for i, y in enumerate(union)]
print(
    json.dumps(
        dict(
            sign=[isolate(u), isolate(v)],
            crossing=[rounded(p, 12) for p in (origin, arm, full, union)],
            tail=inverse(),
        )
    )
)
