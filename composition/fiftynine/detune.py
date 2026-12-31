"""Two alternating tails, all admissible origins and the price of an unknown height."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import factorial

from ..fiftyfour._dyadic import interval
from ..fiftysix import sixthjet as sj

ORD = (0, 2, 1)
FAST = (0, 1)
DY = {"E": 0, "N": 1, "D": -1}
D = 96
S = 1 << D
B = interval(D)
Box = type(B(1))


def q(t):
    return B(t.numerator, t.denominator)


def bounds(u, v):
    return Box(u.lo, v.hi)


def expand(u, lim):
    return Box(u.lo - lim.hi, u.hi + lim.hi)


def constants():
    sj.proofpi()
    t = sum(Q(2, 3 ** (2 * i + 1) * (2 * i + 1)) for i in range(32))
    return bounds(q(sj.LO), q(sj.HI)), bounds(q(t), q(t + Q(1, 3**64)))


PI, LOG = constants()
K = 8 + 4 * PI**2
C = K * (1 + PI / 2) - PI**2 * PI / 12
CO = [B(1, factorial(i)) for i in range(26)]


def poly(t, f):
    assert -S <= t.lo <= t.hi <= S
    ans = B(0)
    for i in range(24, -1, -1):
        ans = ans * t + f(i) * CO[i]
    return expand(ans, 3 * CO[25])


def power(t):
    j = int((t.lo + t.hi + S) // (2 * S))
    a = poly(LOG * (t - j) / 16, lambda i: 1)
    for i in range(4):
        a = a**2
    return a * (B(2**j) if j >= 0 else B(1, 2 ** (-j)))


def truncate(H):
    v = [Q(0), Q(0)]
    for h in range(H + 1):
        v[h % 2] += Q(2 * (-1) ** (h // 2), (h + 1) * (h + 2) * (h + 3))
    return v


def delta(h):
    a, b = truncate(h)
    return LOG * q((3 + 2 * b) / (1 - a)) - PI


def histories(clock):
    def one(w):
        return [
            r
            for i in range(len(clock))
            for r in sj.turns(
                tuple(
                    (sj.DX[c], DY[c], clock[(j + i) % len(clock)])
                    for j, c in enumerate(w)
                )
            )
        ]

    return [one(w) for w in sj.pair(0)]


def jets(t):
    cs = [poly(m * t, lambda i: (1, 0, -1, 0)[i % 4]) for m in range(3)]
    sn = [poly(m * t, lambda i: (0, 1, 0, -1)[i % 4]) for m in range(3)]

    @lru_cache(None)
    def p(x, y, m):
        return (
            (-1) ** m * (x * cs[m] - y * sn[m]),
            (-1) ** (m + 1) * m * (x * sn[m] + y * cs[m]),
        )

    @lru_cache(None)
    def ex(lo, hi):
        return power(Box(lo, hi))

    def f(row):
        s = d = u = v = r = z = B(0)
        for key in row:
            a, b = p(*key)
            y = 2 * s - a
            A = ex(y.lo, y.hi)
            T = ex(2 * s.lo, 2 * s.hi)
            u += A
            v += T
            r += A * (2 * d - b)
            z += T * (2 * d)
            s += a
            d += b
        return s, C * u - K * v, d, LOG * (C * r - K * z)

    return f


def magnitude(u):
    if u.hi < 0:
        return -u
    if u.lo > 0:
        return u
    return Box(0, max(-u.lo, u.hi))


def enc(u, scale=10**6):
    return [int(u.lo * scale // S), int(-(-u.hi * scale // S))]


def smallest(samples):
    order = sorted((x.lo, x.hi, key) for key, x in samples)
    (lo, hi, k), (alt, _, _) = order[:2]
    assert lo > 0 and hi < alt
    return [k, enc(Box(lo, hi), 10**9)]


def nominal(h):
    a, b = [[sj.profile([x * (-1) ** m for x, _, m in w]) for w in side] for side in h]
    tied = []
    for i, j in product(range(len(a)), range(len(b))):
        x, y = a[i], b[j]
        assert (x[0] == y[0]) == (i // 12 == j // 12)
        if x[1:3] != y[1:3]:
            sj.gap(x[1] - y[1], x[2] - y[2])
        else:
            assert x[:4] == y[:4]
            sj.gap(x[4] - y[4], x[5] - y[5])
            tied.append((i, j))
    return set(tied)


def transfer(tied, h):
    f = jets(B(0))
    left, right = ([f(w) for w in side] for side in h)
    same = []
    opp = []
    ratio = []
    charge = []
    for i, j in sorted(tied):
        u, v = left[i][3], right[j][3]
        assert left[i][2].lo <= -2 * S <= left[i][2].hi
        a, b = sorted((magnitude(u), magnitude(v)), key=lambda t: t.lo)
        assert a.lo > 0 and a.hi < b.lo
        same.append(((i, j), magnitude(u - v)))
        opp.append(((i, j), magnitude(u + v)))
        ratio.append(((i, j), b / a))
        charge.append(((i, j), 2 * (b - a) / (a + 2)))
    (i, j), ret = smallest(charge)
    u, v = left[i][3], right[j][3]
    assert v.hi < u.lo and u.hi < 0 and ret[1] < 4 * 10**9
    return {
        "known": smallest(same),
        "unknown_sign": smallest(opp),
        "unknown": ((i, j), ret),
        "first_ratio": smallest(ratio),
        "slopes": [enc(u), enc(v)],
        "rows": [[i, j, enc(left[i][3]), enc(right[j][3])] for i, j in sorted(tied)],
    }


def comparisons(h, tied, d, limit=False):
    f = jets(d)
    l, r = ([f(w) for w in side] for side in h)
    groups = [[], [], []]
    for i, j in product(range(len(l)), range(len(r))):
        if i // 12 != j // 12:
            groups[0].append((i, j, magnitude(l[i][0] - r[j][0])))
        else:
            hit = (i, j) in tied
            k = 3 if limit and hit else 1
            groups[1 + hit].append((i, j, magnitude(l[i][k] - r[j][k])))
    mins = []
    for g in groups:
        if not g:
            continue
        i, j, t = min(g, key=lambda z: z[2].lo)
        assert t.lo > 0, (i, j, enc(d), enc(t))
        mins.append([i, j, *enc(t, 10**9)])
    return mins


def certify(clock):
    h = histories(clock)
    tied = nominal(h)
    assert len(tied) == (46 if clock == ORD else 0)
    radius = 10000
    sup = bounds(B(-1, radius), B(1, radius))
    domain = comparisons(h, tied, sup, True)
    early = []
    k = 0
    while k**3 < 7 * radius:
        d = delta(k)
        assert (d if k and k % 4 < 2 else -d).lo > 0
        early.append(
            [k, enc(d, 10**9), comparisons(h, tied, d), comparisons(h, tied, -d)]
        )
        k += 1
    return {
        "critical": transfer(tied, h) if tied else None,
        "radius": radius,
        "limits": domain,
        "early": early,
        "periodic_from": k,
    }


def run(times, inputs):
    return {"ordinary": certify(ORD), "shortcut": certify(FAST)}
