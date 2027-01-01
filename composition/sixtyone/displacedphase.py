"""Finite displacements on the nine-site chart. Integer envelopes after a local interval solve."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt, prod

from mpmath.ctx_iv import MPIntervalContext

from ..fiftynine.poles import LINES, base, change, det
from .calibrations import save

T = 10**22
PRICE = 10**14
SITES = "abcdefghi"
ALL = range(9)
CRIT = [tuple(map(SITES.index, line)) for line in LINES]


def lift(iv, z):
    a = int((z * T).mid)
    assert a - 2 < T * z < a + 2
    return a


def geometry(sign):
    iv = MPIntervalContext()
    iv.dps = 68
    P, V, _ = base(iv)
    e = iv.mpf(sign) / 10**6

    def conj(z):
        return iv.mpc(z.real, -z.imag)

    def root(X, v):
        x = iv.mpc(*X[1:])
        v = iv.mpc(*v[1:])
        a = 1 / (x * x) + x / 2
        k = a.real * a.real + a.imag * a.imag - 1
        assert 0 in abs(conj(v) + a * v - 1 - 2 * iv.mpc(0, 1))
        M = 4096
        U = iv.mpf([-M, M])
        d = iv.mpc(U, U)
        for t in range(10):
            w = v + e * d
            g = 1 / (x * x * (x + e * w)) - iv.mpf(1) / 4
            if t == 0:
                assert (
                    abs(e * (2 * w * g - e * w * w / (x * x * (x + e * w) ** 2)))
                    < abs(abs(a) - 1) / 2
                )
            b = g * w * w
            d = (conj(a) * b - conj(b)) / k
            assert abs(d) < M
        return x + e * (v + e * d)

    X = [root(a, b) for a, b in zip(P, V, strict=True)]
    assert all(0 not in abs(x - y) for x, y in combinations(X, 2))
    z = [1 / x for x in X]
    weights = [
        x * x / prod(x - v for j, v in enumerate(z) if j != h) for h, x in enumerate(z)
    ]
    D = [
        [w * x**i * conj(x) ** j for w, x in zip(weights, z, strict=True)]
        for i, j in product(range(3), repeat=2)
    ]
    for j, row in enumerate(D):
        row.extend(iv.mpc(2 * int(i == j), 0) for i in ALL)
    for k in ALL:
        p = max(range(k, 9), key=lambda j: float(abs(D[j][k]).mid))
        D[k], D[p] = D[p], D[k]
        v = D[k][k]
        assert 0 not in abs(v)
        D[k] = [w / v for w in D[k]]
        for j in ALL:
            if k != j:
                D[j] = [w - D[j][k] * z for w, z in zip(D[j], D[k], strict=True)]
    Y = [[(lift(iv, z.real), lift(iv, z.imag)) for z in row[9:]] for row in D]
    G = [row + [(b, -a) for a, b in row] for row in Y]
    assert all(abs(a) < 9 * T and abs(b) < 9 * T for g in G for a, b in g)
    lines = {}
    stable = {}
    for l in combinations(ALL, 3):
        F = [(1, X[i].real, X[i].imag) for i in l]
        d = det(*F)
        assert 0 not in abs(d)
        areas = []
        for h in ALL:
            row = (1, X[h].real, X[h].imag)
            areas.append(
                tuple(lift(iv, e * det(*change(F, j, row)) / d) for j in range(3))
            )
        if l in CRIT:
            lines[l] = areas
        else:
            stable[l] = max(sum(abs(x) + 2 for x in a) for a in areas)
    pad = max(
        min(r for l, r in stable.items() if i in l and j in l)
        for i, j in combinations(ALL, 2)
    )
    return {
        "G": G,
        "lines": {"".join(SITES[i] for i in l): v for l, v in lines.items()},
        "pad": pad,
        "stable": max(stable.values()),
        "sign": sign,
    }


def language(G):
    lines = {}
    for l, P in G["lines"].items():
        assert all(abs(c) < 16 * T for r in P for c in r)
        for h in sorted(set(SITES).difference(l)):
            i = SITES.index(h)
            for d in l:
                items = []
                for k in range(18):
                    X, Y = G["G"][i][k]
                    a, b = G["sign"] * X // 10**6, G["sign"] * Y // 10**6
                    s = -a - b
                    for j, q in enumerate(l):
                        v = P[i][j]
                        x, y = G["G"][SITES.index(q)][k]
                        if q == d:
                            B = v * x // T
                            C = v * y // T
                        else:
                            s += v * (x + y) // T
                    items.append((s, B, C, a, b))
                lines[l, d, h] = items
    return lines


def V(x):
    return (1 - x) / (1 + x)


def K(x):
    return (1 + x * x) / (2 * abs(x * (x - 1)))


def middle(lo, hi, positive):
    while hi - lo > 1:
        z = (lo + hi) // 2
        if positive(Q(z, T)):
            hi = z
        else:
            lo = z
    return Q(lo, T)


def lower(G):
    # All A,B coefficients are in units 1/T.
    def terms(d, h, j):
        a, b, c, *_ = G["def", d, h][j]
        if j == 13:
            b, c = c, b
        p, q = abs(a + c), abs(b)
        assert abs(b) > 1 and ((a + c) * b > 0) == (d == "e")
        assert (
            (25 * T < p < 26 * T and 118 * T < q < 119 * T)
            if d == "e"
            else (169 * T < p < 170 * T and 25 * T < q < 26 * T)
        )
        return p, q

    def common(h, j, x):
        p, q = terms("e", h, j)
        return (q - 2000) * x - p - 2000

    def side(x, j, op):
        return op(common(h, j, x) for h in "ci")

    fixed = []
    for op in (max, sum):
        x = middle(2 * T, 3 * T, lambda z, op=op: side(z, 13, op) > side(-V(-z), 4, op))
        z = min(side(x, 13, op), side(-V(-x), 4, op)) * K(-x)
        fixed.append((x, z))

    # Undamaged call at bdi. Concentration on any one of the three with pair 01 suffices.
    def undamaged(h, k):
        return abs(sum(G["bdi", "b", h][k][:3])) - 2000

    q = Q(T + isqrt(2 * T * T), T)
    k = 1 / (q + Q(1, T))
    E = max(undamaged("e", j) for j in (4, 8, 13, 17))
    assert 33 * T < E < 34 * T

    # Same-site costs. Use the sign of the principal contribution on each side.
    def together(x, j):
        return max(costs(x, j, h) for h in "ci")

    def costs(x, j, h):
        v = common(h, j, x)
        _a, b, c, X, Y = G["def", "e", h][j]
        if j == 4:
            X, Y = Y, X
            c = b
        sign = -1 if c > 0 else 1
        return max(x / (x + 1) * v + sign * X, (x + 1) / (2 * x) * v + sign * Y) - 10

    paired = middle(2 * T, 3 * T, lambda z: together(z, 13) > together(-V(-z), 4))
    paired_low = min(together(paired, 13), together(-V(-paired), 4))

    def donor(x, j):
        def branch(h):
            p, r = terms("f", h, j)
            return p - 2000 - (r - 2000) * V(x)

        return k * sum(branch(h) for h in "ci")

    def outside(x):
        return min(donor(x, j) for j in (4, 13))

    assert outside(Q(27, 10)) > 150 * T
    assert 73 * T < undamaged("f", 8) < 74 * T
    assert max(abs(sum(r[:3])) for r in G["def", "e", "b"]) > 46 * T + 2000

    # A finite set of necessary bdi and def comparisons.
    levels = (4, 8, 13, 17)

    def affine(h, j, i):
        a, b, c, X, Y = G["bdi", "b", h][j]
        if i:
            b, c = c, b
        sign = -1 if c > 0 else 1
        return (abs(c) - 2000, sign * (a + b) - 2000, sign * X - 10, sign * Y - 10)

    def lines(i, w=None):
        def get(j):
            c, b, _X, _Y = affine("e", j, i)
            if w is None:
                return (c, b)
            d, g, *_ = affine("f", j, i)
            return (q * c + w * d, q * b + w * g)

        return [get(j) for j in levels]

    M = lines(0), lines(1)

    def cross(M):
        def F(v):
            return max(c * v + b for c, b in M[0])

        def R(v):
            return max(c * (-V(-v)) + b for c, b in M[1])

        x = middle(11 * T // 10, 4 * T, lambda v: F(v) > R(v))
        return x, min(F(x), R(x))

    b, third = cross(M)
    for i, j in product((0, 1), (4, 13)):
        # Once the f branch is known, u_b outside the third quadrant is impossible.
        a, r, s, *_ = G["bdi", "b", "e"][j]
        d, p, t, *_ = G["bdi", "b", "f"][j]
        if not i and j == 4 or i and j == 13:
            continue
        if i:
            r, s = s, r
            p, t = t, p
        assert (a + r) * s > 0 and (d + p) * t > 0
        assert q * (abs(a + r) + abs(s) * Q(6, 5) - 10000) > 81 * T
        assert (
            q * (abs(a + r) + abs(s) * Q(6, 5) - 10000)
            + K(Q(27, 10)) * (abs(d + p) + abs(t) * Q(6, 5) - 10000)
            > 150 * T
        )

    def inwards(x, b):
        Z = [
            max(c * r + d for c, d in lines(i, K(x))) for i, r in enumerate((b, -V(-b)))
        ]
        return min(Z)

    z = Q(25458, 10000)
    for _ in range(3):
        u, _ = cross([lines(i, K(z)) for i in range(2)])
        z = middle(2 * T, 3 * T, lambda v, b=u: inwards(v, b) < outside(v))
    assert 149 * T < outside(z) < 150 * T
    f = z if donor(z, 4) < donor(z, 13) else V(z)
    named = [
        q * third,
        q * third * (q + 1) / 2 - 9 * T // 10**6,
        min(inwards(z, u), outside(z)),
    ]

    # Same-site price in the separate bank. The trial constructs two tangent cuts.
    def local_pair():
        branches = [[affine("e", j, i) for j in levels] for i in range(2)]
        assert all(r[0] > 0 for S in branches for r in S)
        slow = 0 if G["bdi", "b", "e"][8][2] > 0 else 1
        h = branches[slow][1 + slow]

        def reciprocals(z):
            return z * (1 - z), 2 * z * (1 - z) / (1 + z) ** 2

        def fee(x, z, r, i):
            return (x * r[0] + r[1]) / reciprocals(z)[i] + r[2 + i]

        a = b
        for _ in range(3):
            u = a if not slow else -V(-a)
            z = middle(
                40 * T // 100,
                43 * T // 100,
                lambda y, q=u: fee(q, y, h, 1) > fee(q, y, h, 0),
            )
            A = reciprocals(z)
            L = [
                [
                    (c / d, y / d + t)
                    for c, y, r, s in rows
                    for d, t in zip(A, (r, s), strict=True)
                ]
                for rows in branches
            ]
            a, price = cross(L)
        price -= 10**6
        slopes = (1 - 2 * z, 2 * (1 - 3 * z) / (1 + z) ** 3)

        def cuts(R):
            result = []
            for j, (c, y, r, s) in zip(levels, R, strict=True):
                for i, t in enumerate((r, s)):
                    v = ((price - t) * A[i] - y - c) / c
                    w = (price - t) * slopes[i] / c
                    result.append((v, w, j, i))
            return result

        veto = {}
        for (f, l, p, r), (g, m, j, t) in product(*map(cuts, branches)):
            assert f > 0 and g > 0
            if f * g < 2:
                veto["left" if f * m + g * l > 0 else "right"] = [p, r, j, t]
        assert len(veto) == 2
        return a, z, price, veto

    bx, ez, price, veto = local_pair()
    named[1] = price
    uniform = [fixed[0][1], paired_low, fixed[1][1]]
    return (q, fixed[0][0], fixed[1][0], paired, b, u, f, bx, ez), uniform, named, veto


def ratios(u, w):
    return (
        (Q(1), Q(1)),
        (Q(1), u),
        (V(u), Q(1)),
        (Q(1), w),
        (V(w), Q(1)),
        ((1 - u * w) / (1 + u * w), (u + w) / (1 + u * w)),
    )


def guards(u, w):
    def pair(t):
        return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))

    P = [pair(t) for t in (Q(0), Q(1), u, w)]
    for A, B in combinations(P, 2):
        v = abs(A[0] * B[1] - A[1] * B[0])
        assert v > 0
        assert max(abs(A[i]) + abs(B[i]) for i in range(2)) * 9 < 6 * 10**6 * v
    for A in combinations([(x, y, 1) for x, y in P], 3):
        for j in range(3):
            assert sum(
                abs(det(*change(A, j, V))) * k
                for k, V in zip(
                    (9, 9, 144), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), strict=True
                )
            ) < 42 * 10**6 * abs(det(*A))
    assert all(abs(x) + abs(y) < 8 for x, y in ratios(u, w))


def assess(L, U, W):
    # Integers in units of T. Account for all floor and interval errors by a final enlargement.
    R = {}
    helpers = {}
    for h in SITES:
        u, w = U[h], W[h]
        guards(u, w)
        R[h] = [(int(r * T), int(s * T)) for r, s in ratios(u, w)]
        a = (1 + u * u) / (2 * u * (u - 1))
        assert abs(a) < 3
        helpers[h] = [
            int(t * T)
            for t in (a, a * (1 - u * u) / (1 + u * u), a * 2 * u / (1 + u * u))
        ]
    best = [[(-1, None) for _ in range(3)] for e in range(2)]
    for line in LINES:
        for d in line:
            for j, (r, s) in enumerate(R[d]):
                costs = [[0, 0, 0, None, None] for _ in range(18)]
                for h in SITES:
                    if h in line:
                        continue
                    a, b, c = helpers[h]
                    for k, (A, B, C, X, Y) in enumerate(L[line, d, h]):
                        v = A + (B * r + C * s) // T
                        i, l, t = sorted(
                            [abs(v * a // T), abs(X - v * b // T), abs(Y - v * c // T)],
                            reverse=True,
                        )
                        g = costs[k]
                        if i > g[0]:
                            g[1], g[0] = g[0], i
                            g[3] = h
                        elif i > g[1]:
                            g[1] = i
                        if i + l > g[2]:
                            g[2], g[4] = i + l, h
                for k, (a, b, c, h, f) in enumerate(costs):
                    for z, t in enumerate((a, c, max(a + b, c))):
                        location = [
                            line,
                            d,
                            j,
                            k,
                            f if (z == 1 or z == 2 and c >= a + b) else h,
                        ]
                        panel = best[int(j > 2)]
                        if t > panel[z][0]:
                            panel[z] = (t, location)
    # First three pairs for one loss, all six pairs for two.
    return [[max(best[i][z] for i in range(k + 1)) for z in range(3)] for k in range(2)]


def solve(sign):
    geom = geometry(sign)
    assert 10**6 * geom["pad"] < 8 * T and 10**6 * geom["stable"] < 30 * T
    L = language(geom)
    (q, x, y, p, b, u, z, bx, ez), F, S, veto = lower(L)
    common = dict.fromkeys(SITES, -Q(1, 4))
    individual = {h: Q(1, 4) if h in "def" else Q(-2) for h in SITES}

    def shared(u):
        return dict.fromkeys(SITES, u)

    def named(v):
        return {h: 1 / q if h in "de" else v if h == "f" else -q for h in SITES}

    placed = individual | {"b": Q(-2, 10**6)}
    reports = {}
    designs = {}
    for name, U, W in (
        ("rational", shared(-Q(12, 5)), common),
        ("limit", shared(-q), common),
        ("one", shared(-x), common),
        ("two", shared(-y), common),
        ("named", named(Q(2545792428, 10**9)), individual),
        ("same", shared(-p), common),
        ("localone", named(Q(2545792428, 10**9)) | {"b": -b}, placed),
        ("localsame", named(Q(2545792428, 10**9)) | {"b": -bx, "e": ez}, placed),
        ("localtwo", named(z) | {"b": -u}, placed),
    ):
        designs[name] = {h: [str(U[h]), str(W[h])] for h in SITES}
        A = assess(L, U, W)
        H = S if name in ("named", "localone", "localsame", "localtwo") else F
        reports[name] = [
            [
                [int(v * PRICE // T), int((u + 10**6) * PRICE // T) + 1, receipt]
                for v, (u, receipt) in zip(H, panel, strict=True)
            ]
            for panel in A
        ]
    for i, rule in enumerate(("one", "same", "two")):
        for code in (rule, "local" + rule):
            for panel in reports[code]:
                lo, hi, _ = panel[i]
                assert 0 < hi - lo <= 3
    return {
        "reports": reports,
        "designs": designs,
        "parameters": [int(v * T) for v in (q, x, y, p, b, u, z, bx, ez)],
        "chart": geom,
        "veto": veto,
    }


def run():
    return [solve(e) for e in (-1, 1)]


if __name__ == "__main__":
    save(run())
