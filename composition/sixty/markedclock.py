"""LX. Height information on the resonant walk with a paid Pascal query."""

from fractions import Fraction
from itertools import pairwise, product
from math import gcd, lcm

from mpmath.ctx_iv import MPIntervalContext

from ..fiftynine.detune import FAST, LOG, ORD, PI, S, histories
from ..fiftysix.sixthjet import gap, profile
from .walkcells import read, save


def derivative(w):
    s = t = 0
    a = b = Fraction(0)
    for x, y, m in w:
        p = (-1) ** m * x
        q = -((-1) ** m) * m * y
        a += Fraction(2) ** (2 * s - p) * (2 * t - q)
        b -= Fraction(2) ** (2 * s) * 2 * t
        s += p
        t += q
    return a, b


def line(a, b):
    D = lcm(a.denominator, b.denominator)
    u, v = int(D * a), int(D * b)
    assert u
    g = gcd(u, v) * (1 if u > 0 else -1)
    return [u // g, v // g]


def phase(clock):
    h = histories(clock)
    A, B = [[profile([x * (-1) ** m for x, _, m in w]) for w in side] for side in h]
    ties = []
    third = 0
    for i, j in product(range(len(A)), range(len(B))):
        x, y = A[i], B[j]
        if x[1:3] != y[1:3]:
            gap(x[1] - y[1], x[2] - y[2])
            third += int(x[0] == y[0])
        else:
            assert x[:4] == y[:4]
            gap(x[4] - y[4], x[5] - y[5])
            ties.append([i, j])
    return {
        "size": len(A) ** 2,
        "same_multiplier_cubic_controls": third,
        "sixth_ties": ties,
    }


def slopes(iv):
    def ivq(f):
        return iv.mpf(f.numerator) / f.denominator

    pi = iv.mpf([PI.lo, PI.hi]) / S
    L = iv.mpf([LOG.lo, LOG.hi]) / S
    K = 8 + 4 * pi**2
    C = K * (1 + pi / 2) - pi**3 / 12
    T = histories(ORD)
    powers = [[derivative(w) for w in side] for side in T]
    lines = [[line(*x) for x in row[24:]] for row in powers]
    assert len({tuple(v) for U in lines for v in U}) == 24
    d = (pi - 2 * L, pi + 2 * L)
    values = [[(C * ivq(u) + K * ivq(v)) * L for u, v in row] for row in powers]
    old = read("detune")["ordinary"]["critical"]["rows"]
    assert [[i, j] for i, j, *_ in old] == phase(ORD)["sixth_ties"]
    out = []
    for i, j, U, V in old:
        u, v = values[0][i], values[1][j]
        assert U[0] < 10**6 * u < U[1] and V[0] < 10**6 * v < V[1]
        assert abs(u) > 87 and abs(v) > 87
        out.append((i, j, u, v))
    return lines, out, d, 1 - L, (pi - 3) / 2


def enclosing(x, scale=10**9):
    lower = int((x * scale).a)
    assert lower < x * scale < lower + 1
    return [lower, lower + 1]


def wrap(iv, data):
    results = []
    for i, j, u, v in data:
        z = abs(iv.ln(abs(u / v))) * 10257 / 5
        digit = int(z.a)
        dist = abs(z - digit - iv.mpf(1) / 2)
        assert dist < iv.mpf(".3591")
        results.append((i, j, digit, dist))
    _, _, _, t = max(results, key=lambda r: float(r[3].a))
    assert 5000 * iv.mpf(".0159") * 87 * iv.mpf("1.75") > 10257
    return {
        "scale": "10257/5",
        "nearest": [i for i in enclosing(iv.mpf(1) / 2 - t)],
        "floors": [digit for _, _, digit, _ in results],
    }


def exceptions(data, D):
    # k_even/k_odd values beyond 0 and infinity.
    directions = []
    for i, j, u, v in data:
        for branch, ratio in enumerate((u / v, v / u)):
            m = D[0] * ratio / D[1]
            if abs(m) * 8 < 1 or abs(m) > 8:
                continue
            assert 1 < 8 * abs(m) and abs(m) < 8
            directions.append((i, j, branch, m))
    X = sorted(directions, key=lambda z: float(abs(z[-1]).a))
    assert all(abs(s[-1]) < abs(t[-1]) for s, t in pairwise(X))
    return [[i, j, l, 1 if m > 0 else -1] for i, j, l, m in X]


def record(iv, data, D, observer, mirror, full=False, balanced=False):
    # The minor bound for each pairing, then verify attainable ratios.
    jobs = []
    for i, j, u, v in data:
        for s, t in product((0, 1), repeat=2):
            if full and s != t:
                continue
            A, B = u * D[s], v * D[t]
            C, F = observer[s], observer[t]
            if mirror:
                A, B, C, F = map(abs, (A, B, C, F))
            if abs(A) + abs(C) > abs(B) + abs(F):
                A, B, C, F = B, A, F, C
            assert abs(A) + abs(C) < abs(B) + abs(F)
            gap = abs(A * F - B * C) / (abs(A) + abs(C))
            ratio = ((B if A > 0 else -B) + (F if C > 0 else -F)) / (abs(A) + abs(C))
            jobs.append((gap, [i, j, s, t], abs(ratio)))
    jobs.sort(key=lambda t: float(t[0].a))
    n = 2 if balanced else 1
    assert all(t[0] < q[0] for t in jobs[:n] for q in jobs[n:])
    assert all(1 < t[2] < 8 and t[0] < 1 for t in jobs[:n])
    z = jobs[0][0]
    value = enclosing(z)
    if balanced:
        assert {tuple(t[1]) for t in jobs[:2]} == {(26, 34, 0, 0), (26, 34, 1, 1)}
        assert enclosing(jobs[1][0]) == value
    return {
        "pair": [t[1] for t in jobs[:n]],
        "gap_billionths": value,
        "ratio_billionths": [enclosing(t[2]) for t in jobs[:n]],
    }


def polar(iv, data, D):
    _i, _j, u, v = next(row for row in data if row[:2] == (26, 34))
    assert v < u < 0
    t = (1 / D[0] - 1 / D[1]) / abs(u)
    # Solve 1/k1 - 1/k0 = t subject to k0^2+k1^2=2.
    # (k0-k1)/(k0*k1)=t gives a quadratic for their difference.
    delta = 2 * t / (1 + iv.sqrt(1 + 2 * t * t))
    plus = iv.sqrt(4 - delta * delta)
    k0, k1 = (plus + delta) / 2, (plus - delta) / 2
    return (k0, k1)


def run():
    iv = MPIntervalContext()
    iv.dps = 35
    lines, V, D, a, b = slopes(iv)
    T = polar(iv, V, D)
    instruments = {
        "parallel": (iv.mpf(1), iv.mpf(1)),
        "linear_optimum": T,
        "direction": (-(a + b) / (a * a + b * b), (a - b) / (a * a + b * b)),
        "whole": (iv.sqrt(2), iv.sqrt(2)),
        "log_multiplier": (2 * D[0], 2 * D[1]),
    }
    return {
        "ordinary": phase(ORD),
        "shortcut": phase(FAST),
        "projective": lines,
        "polar_billionths": [enclosing(t) for t in T],
        "prices": {
            key: [
                record(
                    iv,
                    V,
                    D,
                    observer,
                    i and key != "log_multiplier",
                    full=key == "whole",
                    balanced=key == "linear_optimum",
                )
                for i in (False, True)
            ]
            for key, observer in instruments.items()
        },
        "wrap": wrap(iv, V),
        "exceptional": exceptions(V, D),
    }


if __name__ == "__main__":
    save(run())
