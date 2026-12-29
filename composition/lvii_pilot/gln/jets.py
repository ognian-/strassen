"""Spherical families along the two Frobenius orbits of rotation planes."""

from collections import defaultdict
from itertools import product
from math import comb, factorial

from . import parity as p

# The four coordinates give 1,lambda,lambda^2,lambda^3 with lambda^4=3.
S = (0, 0, 3, 8)
T = (10, 8, 5, 0)
Y = (12, 9, 16, 1)
STATES = tuple(product(range(3), range(2), range(4)))
ROT = tuple(product(range(4), range(4), range(2)))


def times(u, v):
    a = [0] * 4
    for i, x in enumerate(u):
        for j, y in enumerate(v):
            a[(i + j) % 4] += x * y * (3 if i + j >= 4 else 1)
    return tuple(i % 17 for i in a)


def scalar(a):
    return a % 17, 0, 0, 0


def power(x, n):
    n %= 17**4 - 1
    y = scalar(1)
    while n:
        if n & 1:
            y = times(x, y)
        x = times(x, x)
        n >>= 1
    return y


def add(x, y, t=1):
    return tuple((a + t * b) % 17 for a, b in zip(x, y))


def place():
    assert times(S, S) == T and power(T, 289) != T
    h = power(T, 2)
    assert power(Y, 4) == times(
        times(scalar(3), h), times(add(h, scalar(3), -1), add(add(h, scalar(3)), T, -7))
    )
    exp = (17**4 - 1) // 4
    for j, k in [(1, 4), (13, 1)]:
        u = (0, j, 0, 0)
        assert power(times(add(S, u, -1), power(add(S, u), -1)), exp) == scalar(k)
    return dict(zip(("T", "s", "y"), (T, S, Y)))


def pairs(k, e):
    X, Z = (p.rep(k, e, t) for t in (p.V, p.W))

    def can(a, b):
        return min((a % 8, b % 8), (-a % 8, -b % 8))

    L = [can(i, j) for i, j in zip(X, Z)]
    f = [L.index(can(b, -a)) for a, b in zip(X, Z)]
    assert all(f[f[i]] == i != f[i] for i in range(4))
    A = (0, f[0])
    return A, tuple(i for i in range(4) if i not in A)


def rotations(k, e, c):
    x, y, b = (p.rep(k, e, t) for t in (p.V, p.W, p.B[c]))
    A, B = pairs(k, e)
    out = {}
    for i, j, h in ROT:
        vals = [i * g + j * w + h * r for g, w, r in zip(x, y, b)]
        out[i, j, h] = tuple(min(a % 8, -a % 8) for a in (vals[z] for z in A + B))
    return out


def norm(z, swap=False):
    if swap:
        z = z[2:] + z[:2]

    def order(w):
        return tuple(sorted(w[:2]) + sorted(w[2:]))

    return min(order(z), order([4 - x for x in z]))


def profile(k, e, c):
    arr = rotations(k, e, c)
    key = arr[0, 1, 1]
    assert norm(key, False) != norm(key, True)
    swap = norm(key, True) < norm(key, False)
    return tuple(norm(z, swap) for z in arr.values())


def tables():
    groups = defaultdict(lambda: defaultdict(list))
    for k, e, c in STATES:
        q = profile(k, e, c)
        assert q[3] == ((0, 2, 2, 2) if k == 0 else (1, 1, 1, 3))
        assert q == profile((-k) % 3, 1 - e, c)
        groups[k, min(c, 2)][q].append((e, c))
    variants = {}
    for k, col in product(range(3), repeat=2):
        v = groups[k, col]
        distinct = 1 + int(bool(k) and col == 2)
        assert len(v) == distinct
        variants[f"{k}{col}"] = list(v.values())

    def diff(g):
        a, b = g
        return [(u, x, y) for u, x, y in zip(ROT, a, b) if x != y]

    for k in (1, 2):
        for u, a, b in zip(ROT, profile(k, 0, 2), profile(k, 0, 3)):
            if not u[2]:
                assert norm(a, True) == b
    p1 = diff(groups[1, 2])
    assert len(p1) == 10
    assert {u for u, x, y in p1 if u[2]} == {(0, 0, 1), (2, 2, 1)}
    assert {(x, y) for u, x, y in p1 if not u[2]} == {
        ((1, 1, 1, 3), (1, 3, 1, 1)),
        ((1, 3, 1, 1), (1, 1, 1, 3)),
    }
    return {"profiles": variants, "differences": p1}


def v2(n):
    assert n
    return (n & -n).bit_length() - 1


def exponents(m):
    return tuple(range(1 + m % 2, m, 2))


def price(m):
    return [
        8 + (m % 2) + 12 * r + v2(factorial(2 * r + (m % 2))) for r in range(m // 2)
    ]


def powers(m):
    # Clear the 2-adic units in each column.
    r = 2 * (m // 2) - 1
    return [
        [8 * n * (17 ** ((r + n) * j) - 17 ** ((r - n) * j)) for j in exponents(m)]
        for n in range(1, r + 1, 2)
    ]


def missing(h, n):
    base = comb(h + n, h)
    return [base, base + (h * comb(h + n - 1, h) if n else 0)]


def quadratic_price(m, double=True):
    w = [x if double else x - 1 for x in price(m)]
    return sorted(
        a + b - int(i == k) for i, a in enumerate(w) for k, b in enumerate(w) if i <= k
    )


def run():
    return {
        "quartic": place(),
        "profiles": tables(),
        "odd_trace_exponents": {m: price(m) for m in range(2, 17)},
        "integral_quadratic_double": {m: quadratic_price(m) for m in range(2, 11)},
        "integral_quadratic_single": {
            m: quadratic_price(m, False) for m in range(2, 11)
        },
        "missing_jet_coordinates": {
            h: [missing(h, n) for n in range(5)] for h in range(1, 6)
        },
    }
