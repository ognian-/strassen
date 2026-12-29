"""Separate simultaneous real log readings with a continuous phase and bounded errors."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import ceil, gcd, lcm

from ..fiftysix.layersignals import representatives, tone

S = 10**10
P = 10**30
PI = 3141592653589793238462643383279
MAX = 24
X = Q(1, 16)
TRIPLE = (38, (0, 1, 2))
SIX = (660, (0, 35, 105, 589, 71, 624))


def arctan(q):
    v = [Q((-1) ** k, (2 * k + 1) * q ** (2 * k + 1)) for k in range(32)]
    return sum(v), sum(v[:-1])


def calibration():
    lo, hi = arctan(5)
    x, y = arctan(239)
    assert Q(PI, P) < 16 * lo - 4 * y < 16 * hi - 4 * x < Q(PI + 1, P)
    assert Q(PI + 1, P) < Q(22, 7)


@cache
def sine(n, d):
    """Integer approximation to S sin(2 pi n/d) with absolute error below two."""
    k = (n + d // 2) % d - d // 2
    if 2 * k > d:
        k -= d
    u = k * 2 * PI // d
    w = term = u
    for i in range(2, 40, 2):
        term = -term * u * u // (P**2 * i * (i + 1))
        w += term
    return w // (P // S)


@cache
def waves(n, d, k, iscos):
    if iscos:
        n, d = (4 * k * n + d) % (4 * d), 4 * d
    else:
        n = (k * n) % d
    g = gcd(n, d)
    return sine(n // g, d // g)


def scale(q):
    return int(q * S)


def rows():
    return [
        (0, *(tone(m, i) * tone(n, i) for i in range(1, MAX + 1)))
        for [(m, n), *_] in representatives()
    ]


def tail(start=MAX + 1):
    # Bounds all terms k^j r^(k-1), j<=4, by a geometric tail with ratio 1/8.
    assert (start + 1) ** 4 <= 2 * start**4
    return Q(8, 7) * start**4 * X ** (start - 1)


def parameters():
    R = rows()
    for a in R:
        assert all(abs(a[k]) <= k**2 for k in range(1, MAX + 1))
        assert sum(
            k * abs(b) * X ** (k - 1) for k, b in enumerate(a) if k >= 2
        ) + tail() < Q(1, 5)
    groups = defaultdict(list)
    for i, h in combinations(range(len(R)), 2):
        A, B = R[i], R[h]
        j = next(k for k in range(1, MAX + 1) if A[k] != B[k])
        if A[j] < B[j]:
            A, B = B, A
        a = (A[j] - B[j]) * X ** (j - 1) / j
        assert 9 * X**10 <= a <= X
        U = [0] + [(A[k] - B[k]) * X ** (k - 1) / (k * a) for k in range(1, MAX + 1)]
        V = [0] + [-(A[k] + B[k]) * X ** (k - 1) / 2 for k in range(1, MAX + 1)]
        assert U[j] == 1 and V[1] == -1
        assert sum(map(abs, U)) + 2 * tail() / a <= Q(113, 100)
        if j == 11:
            assert sum(map(abs, U[12:])) + 2 * tail() / a < Q(1, 1000)
        ku, kv = j + 1, 3
        key = (
            j,
            tuple(scale(x) for x in U[j : ku + 1]),
            tuple(scale(x) for x in V[1 : kv + 1]),
        )

        def pack(W, k, e, t, a=a):
            return [
                sum(map(abs, W[k + 1 :])) + e + Q(5 * k + 10, S),
                sum(b * abs(v) for b, v in enumerate(W[: k + 1])),
                (sum(b * b * abs(v) for b, v in enumerate(W)) + e) * a * a / t,
            ]

        groups[key].append(
            (i, h, (1 / a, *pack(U, ku, 2 * tail() / a, 8), *pack(V, kv, tail(), 24)))
        )
    return groups


def possible(uv, e, f, lo, hi):
    """Rational half-lines, rounded outwards to units of 1/S. Empty iff excluded here."""
    for u, v in uv:
        for a, b in ((v - f, e - u), (-v - f, e + u)):
            if a > 0:
                hi = min(hi, -((-b * S) // a))
            elif a < 0:
                lo = max(lo, (b * S) // a)
            elif b < 0:
                return None
            if lo > hi:
                return None
    return lo, hi


def travel(origins):
    D, shifts = origins
    assert any(
        abs(waves(b - a, 2 * D, 1, False)) > S * 16 // 100 + 2
        and abs(waves(b - a, 2 * D, 1, True)) > S * 16 // 100 + 2
        for a, b in combinations(shifts, 2)
    )


def certificate(orders, key, bound, bits):
    j, U, V = key
    D, shifts = orders
    l0, e0, du, qu, e1, dv, qv = bound
    u0 = ceil((e0 + Q(1, 2 ** (bits - 5)) * l0) * S)
    v0 = ceil(e1 * S)
    qu = ceil(qu * S)
    qv = ceil(qv * S)
    du = ceil(Q(22, 7) * du * S)
    dv = ceil(Q(22, 7) * dv * S)
    hist = Counter()

    def bounds(n, w):
        d = lcm(D, 2 * w)
        r = (2 * n + 1) * (d // (2 * w))
        sample = []
        for a in shifts:
            t = (r + d // D * a) % d
            u = sum(z * waves(t, d, i, True) for i, z in enumerate(U, j)) // S
            v = sum(z * waves(t, d, i, False) for i, z in enumerate(V, 1)) // S
            sample.append((u, v))
        return sample

    def prune(u, y, x, z):
        while True:
            e = y + (qu * z * z + S * S - 1) // (S * S)
            f = x + (qv * z * z + S * S - 1) // (S * S)
            r = possible(u, e, f, 0, z)
            if r is None:
                return True
            if r[1] >= z - max(z // 512, 1):
                return False
            z = r[1]

    def visit(n, w):
        E = u0 + (du + w - 1) // w
        F = v0 + (dv + w - 1) // w
        uv = bounds(n, w)
        if prune(uv, E, F, 18 * S) and prune([(u, -v) for u, v in uv], E, F, 18 * S):
            hist[w] += 1
            return
        if w >= 2**17:
            raise ValueError((key, bits, w, n, uv, E, F))
        visit(2 * n, 2 * w)
        visit(2 * n + 1, 2 * w)

    for i in range(16):
        visit(i, 16)
    assert sum(Q(m, d) for d, m in hist.items()) == 1
    return sorted(hist.items())


def solve(orders, bits, groups):
    travel(orders)
    data = []
    for key, block in sorted(groups.items()):
        bounds = list(map(max, zip(*(r[2] for r in block), strict=True)))
        hist = certificate(orders, key, bounds, bits)
        data.append([key, len(block), hist])
    return {"origins": orders, "bits": bits, "groups": data}


def run(times, inputs):
    calibration()
    groups = parameters()
    return [solve(TRIPLE, 43, groups), solve(SIX, 42, groups)]
