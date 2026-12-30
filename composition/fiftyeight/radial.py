"""LVIII. Inferring the positive clock from a unit-ball incidence curve."""

from fractions import Fraction as Q
from functools import cache
from math import exp, factorial, gamma, log, sqrt

import numpy as np

M = 5
N = 16384
SEED = 581031
R = (0.2, 0.65, 0.82, 0.96)
FRAC = (0.5, 0.25, 0.125)
CASES = ("gamma3", "gamma5", "gamma7", "original3", "selected3", "original5")
FAMILY = len(CASES) * len(R) * (2 + 2 * len(FRAC))
FAIL = 0.01


def certificate():
    """Short rational enclosures used in the strict all-time comparison."""

    def logs(w):
        # log((1+w)/(1-w))
        z = sum(2 * w ** (2 * i + 1) / (2 * i + 1) for i in range(10))
        return z, z + 2 * w**21 / 21 / (1 - w * w)

    l, r = logs(Q(1, 3))
    harmonic = sum(Q(1, k) for k in range(1, 1025))
    g, h = harmonic - 10 * r - Q(1, 1024), harmonic - 10 * l
    assert Q(576, 1000) < g < h < Q(578, 1000)

    # Machin and alternating series.
    def arc(x):
        return sum((-1) ** k * x ** (2 * k + 1) / (2 * k + 1) for k in range(7))

    pl = 16 * (arc(Q(1, 5)) - Q(1, 15 * 5**15)) - 4 * arc(Q(1, 239))
    ph = pl + Q(16, 15 * 5**15) + Q(4, 15 * 239**15)
    a, b = Q(86602, 100000), Q(86603, 100000)
    assert a * a < Q(3, 4) < b * b
    v, w = logs(Q(1, 7))
    G, H = g - w / 2, h - v / 2

    # Positive sine, cosine, Si, and negated regular part of Ci.
    def series(odd, divide):
        first = int(not odd and divide)
        lo = hi = 0
        for k in range(first, first + 7):
            j = 2 * k + odd
            d = factorial(j) * (j if divide else 1)
            if (k - first) % 2:
                lo -= b**j / d
                hi -= a**j / d
            else:
                lo += a**j / d
                hi += b**j / d
        j += 2
        return lo - b**j / (factorial(j) * (j if divide else 1)), hi

    c, d = series(0, False)
    s, t = series(1, False)
    i, j = series(1, True)
    p, q = series(0, True)
    low = 2 * ((1 - d) * G + c * p + s * (pl / 2 - j))
    high = 2 * ((1 - c) * H + d * q + t * (ph / 2 - i))
    assert Q(8, 5) < low < high < Q(42, 25)
    assert Q(4, 3) / sum((2 * g) ** k / factorial(k) for k in range(9)) < Q(423, 1000)
    assert Q(271, 100) * (Q(8, 5) - 1) > Q(8, 5)
    z, _ = logs(1 / (1 + 2 * Q(271, 100) * Q(423, 1000)))
    assert z * Q(271, 100) > Q(42, 25)
    return [[int(10**8 * u), int(10**8 * v) + 1] for u, v in ((g, h), (low, high))]


@cache
def nodes(n):
    z, w = np.polynomial.legendre.leggauss(n)
    return (z + 1) / 2, w / 2


@cache
def density(n):
    z, w = nodes(n)
    y = 48 * z**4
    return y * y, 96 * w * z**3 * np.exp(-y)


def psi(t, n=96):
    x, v = density(n)
    s = np.asarray(t)[..., None] * 0.75
    return np.euler_gamma + (v * np.log(x + s)).sum(axis=-1)


def law(t, name, n=96):
    t = np.asarray(t, dtype=float)
    u = int(name[-1])
    if name.startswith("gamma"):
        return (1 + t) ** (-u / 2)
    raw = np.exp(-u * psi(t, n))
    if name.startswith("original"):
        return raw
    x, v = density(n)
    inc = (v * np.log1p(0.75 / (x + 0.75 * t[..., None]))).sum(axis=-1)
    return raw * (-np.expm1(-u * inc)) / (-np.expm1(-u * psi(1, n)))


def hit(r, name, m=M, n=96):
    z, w = nodes(n)
    z = z * sqrt(-2 * log(r))
    s = np.expm1(z * z)
    b = m / 2
    return float(
        r**m
        * (
            1
            + b
            * (-4 * log(r))
            * sum(w * (z / sqrt(-2 * log(r))) * np.exp(b * z * z) * law(s, name, n))
        )
    )


def exact(r, v, m=M):
    if v == m:
        return r**m * (1 - m * log(r))
    return (v * r**m - m * r**v) / (v - m)


def bounds(x, h, Y, m=M):
    # Three probability intervals in increasing order.
    left, mid, right = Y
    a = x / h
    first = [(1 - a) * mid[1] + a * left[0], (1 + a) * mid[1] - a * right[0]]
    b = m / 2
    g = 1 - (x + h) ** (1 / b)
    p = (2 + 1 / b) / (b * exp(1) * g)
    q = 4 / (b * b * exp(2) * g * g)
    scale = x * h * h / (6 * (x - h) ** 3)
    # F=J-xJ'. The centred estimate differs from F by
    # minus a nonnegative kernel applied to J'''.
    second = [
        mid[0] + a / 2 * (left[0] - right[1]) - scale * q,
        mid[1] + a / 2 * (left[1] - right[0]) + scale * p,
    ]
    return first, second


def design(r):
    x = r**M
    h = [v * min(x, 1 - x) for v in FRAC]
    return [x - s for s in h] + [x] + [x + s for s in reversed(h)]


def ordinary():
    errors = []
    for v in (3, 5, 7):
        a = []
        for r in R:
            x = r**M
            B = design(r)
            value = [hit(j ** (1 / M), "gamma" + str(v)) for j in B]
            assert (
                max(
                    abs(u - exact(j ** (1 / M), v))
                    for u, j in zip(value, B, strict=True)
                )
                < 2e-12
            )
            w = []
            for i in range(3):
                Y = [(value[k],) * 2 for k in (i, 3, 6 - i)]
                d = bounds(x, x - B[i], Y)
                assert all(l < r**v < h for l, h in d)
                assert abs(value[3] - exact(r, M, v)) < 2e-12
                w.append(d)
            a.append([r, r**v, value[3], w])
        errors.append(a)
    return errors


def precision():
    # Compare t times the relative error, including the first correction.
    high = []
    u = 3
    Z = float(-np.expm1(-u * psi(1)))
    C = (4 / 3) ** (u / 2) * exp(-u * np.euler_gamma)
    for t in (64.0, 1024.0, 16384.0, 262144.0):
        a = 1.5
        raw, selected, shifted = [float(law(t, name)) for name in CASES[3:]]
        assert raw > selected > shifted
        v = [
            t * (raw * t**a / C - 1),
            t * (selected * t ** (a + 1) * Z / (a * C) - 1),
            t
            * (
                shifted * t ** (a + 1) / ((4 / 3) ** (a + 1) * exp(-5 * np.euler_gamma))
                - 1
            ),
        ]
        high.append([int(t), raw, selected, shifted, v])
    logs = []
    for k in (1, 2, 4, 8, 12, 16, 24):
        r = 2.0**-k
        curves = []
        for name in CASES[3:]:
            a, b = [hit(r, name, n=n) for n in (64, 96)]
            assert abs(a / b - 1) < 5e-8
            curves.append(b / r**5)
        logs.append([k, *curves])

    # Difference in log-radius cancels the undetermined r^5 constant.
    def residue(k):
        r = 2.0**-k
        # Apply the integral only on the short annulus [r,2r].
        y, w = nodes(96)
        z = r * 2**y
        F = law(z**-2 - 1, "original3")
        G = law(z**-2 - 1, "selected3")
        A = 5 * sum(w * (F / z**3 - C) / z**2)
        B = 5 * sum(w * G / z**5)
        return [k, float(A), float(B), float(-0.6 * A / B)]

    return {
        "Z": Z,
        "C": C,
        "large": high,
        "scaled": logs,
        "annuli": [residue(k) for k in (3, 5, 7, 9, 11, 13)],
    }


def sticks(u):
    return {3: 96, 5: 160}[u]


def tail(u):
    a = u / 2
    p = 0.25
    return a * gamma(p) * 0.75**p * gamma(1 - 2 * p) * (a / (a + p)) ** sticks(u)


def bias(name, t):
    if name.startswith("gamma"):
        return 0.0
    B = tail(int(name[-1]))
    return B * (2 + t**0.25) / 0.90 if name.startswith("selected") else B * t**0.25


def draw(name, rng):
    # Finite positive approximants as in poly_complex Theory 364.
    # Each batch is a fresh independent proposal list. Count only the
    # prefix needed through the last accepted trial.
    u = int(name[-1])
    a = u / 2
    G = []
    used = 0
    left = N
    while left:
        k = min(512, left if not name.startswith("selected") else left + 32)
        X = rng.gamma(a, size=k)
        if not name.startswith("gamma"):
            expo = rng.exponential(size=(k, sticks(u)))
            rem = np.exp(-np.cumsum(expo, axis=1) / a)
            w = np.empty_like(rem)
            w[:, 0] = 1 - rem[:, 0]
            w[:, 1:] = rem[:, :-1] - rem[:, 1:]
            Xi = rng.exponential(size=w.shape)
            X *= np.sum(0.75 * w / (Xi * Xi), axis=1)
        if name.startswith("selected"):
            eligible = np.flatnonzero(rng.exponential(size=k) <= X)
        else:
            eligible = np.arange(k)
        accepted = min(len(eligible), left)
        G.append(X[eligible[:accepted]])
        used += k if accepted < left else int(eligible[left - 1]) + 1
        left -= accepted
    X = np.concatenate(G)
    assert len(X) == N and np.all(X > 0)
    T = (X / (X + rng.exponential(size=N))) ** (M / 2)
    return used, np.sort(T * rng.random(N)), np.sort(T)


def interval(k, eps=0.0, family=FAMILY):
    # Simultaneous fixed-sample Chernoff intervals.
    q = k / N
    b = log(2 * family / FAIL) / N

    def solve(x):
        if x == 0:
            return 0.0
        l = 0.0
        h = x
        for _ in range(52):
            p = (l + h) / 2
            d = x * log(x / p)
            if x != 1:
                d += (1 - x) * log((1 - x) / (1 - p))
            if d > b:
                l = p
            else:
                h = p
        return l

    return max(0.0, solve(q) - eps), min(1.0, 1 - solve(1 - q) + eps)


def game(name, rng):
    used, V, T = draw(name, rng)
    rows = []
    for r in R:
        grid = design(r)
        x = grid[3]
        counts = [int(v) for v in V.searchsorted(grid)]
        marked = int(T.searchsorted(x))
        H = [hit(v ** (1 / M), name) for v in grid]
        f = float(law(r**-2 - 1, name))
        errors = [bias(name, u ** (-2 / M) - 1) for u in grid]
        sample = [interval(y, b) for y, b in zip(counts, errors, strict=True)]
        direct = interval(marked, errors[3])
        costs = []
        for i in range(3):
            h = x - grid[i]
            order = [i, 3, 6 - i]
            base = bounds(x, h, [(H[j], H[j]) for j in order])
            assert all(l < f < u for l, u in base)
            noisy = bounds(x, h, [sample[j] for j in order])
            # Uniform equal deterministic uncertainty. The stated padding
            # works for any common error bound.
            tol = 1e-4
            padding = tol * (1 + 2 * x / h)
            costs.append([h, base, noisy, padding])
        lower = max(0.0, *(pair[0] for c in costs for pair in c[2]))
        upper = min(sample[3][1], *(pair[1] for c in costs for pair in c[2]))
        obs = [lower, upper]
        rows.append(
            {
                "r": r,
                "F": f,
                "H": H,
                "bias": errors,
                "counts": counts,
                "hit": sample,
                "trial": costs,
                "result": obs,
                "direct": [marked, direct],
                "covered": direct[0] <= f <= direct[1]
                and lower <= f <= upper
                and all(l <= v <= h for (l, h), v in zip(sample, H, strict=True)),
            }
        )
    return {"name": name, "attempts": used, "rows": rows}


def run(times=None, inputs=None):
    control = ordinary()
    cert = certificate()
    slopes = precision()
    streams = np.random.SeedSequence(SEED).spawn(len(CASES))
    samples = [
        game(v, np.random.default_rng(s)) for v, s in zip(CASES, streams, strict=True)
    ]
    return {
        "ordinary": control,
        "rational_e8": cert,
        "limits": slopes,
        "clock_tail": [[u, sticks(u), tail(u)] for u in (3, 5)],
        "trials": N,
        "seed": SEED,
        "coverage": [FAMILY, FAIL],
        "samples": samples,
        "nested": nested(samples),
        "upper": endpoint(),
    }


def nested(samples):
    # A separate confidence family for merging and differencing nested
    # cell counts. Each count is a sum of independent Bernoulli trials.
    family = len(samples) * len(R) * 10
    rows = []
    for case in samples:
        work = []
        for row in case["rows"]:
            k = row["counts"]
            e = row["bias"]
            x = row["r"] ** M
            v, w = interval(k[3], e[3], family)
            candidates = [[0.0, w]]
            for i, rec in enumerate(row["trial"]):
                h = rec[0]
                z = 6 - i
                _, neg = interval(k[3] - k[i], e[3] + e[i], family)
                pos, _ = interval(k[z] - k[3], e[z] + e[3], family)
                candidates.append([v - x / h * neg, w - x / h * pos])
                lo, hi = interval(k[z] - k[i], e[z] + e[i], family)
                l, r = bounds(x, h, [(0, 0)] * 3)[1]
                candidates.append([v - x / (2 * h) * hi + l, w - x / (2 * h) * lo + r])
            work.append([max(i for i, j in candidates), min(j for i, j in candidates)])
        rows.append(work)
    return [family, rows]


def endpoint():
    """Independent special-function check near the upper endpoint."""
    from math import comb

    import mpmath as mp

    c = mp.mp.clone()
    c.dps = 58
    a = c.sqrt(3) / 2
    A, B, D = c.pi * a / 2, a * a / 4, a * a * (c.log(a) + c.euler - c.mpf("1.5")) / 2

    def phi(t):
        if not t:
            return c.zero
        v = c.j * a * c.sqrt(t)
        return c.re(c.log(v) + c.euler + c.exp(v) * c.e1(v))

    def coefficient(k, u):
        def power(t):
            return c.exp(-u * phi(t))

        Z = c.fsum((-1) ** j * comb(k, j) * power(j) for j in range(k + 1))
        d = c.fsum((-1) ** j * comb(k, j) * c.diff(power, j) for j in range(1, k + 1))
        return Z, d

    # The generator uses q=1. The reader sees five hit probabilities.
    s = 3
    beta = c.mpf("2.5")
    z = 1 - c.exp(-s * phi(1))
    v, w = nodes(32)
    quad = [
        (c.mpf(float(x)) ** 8, 8 * c.mpf(float(x)) ** 7 * float(y))
        for x, y in zip(v, w, strict=True)
    ]

    def produce(t):
        def integrand(r):
            return (z - c.exp(-s * phi(r)) + c.exp(-s * phi(1 + r))) * (1 + r) ** (
                beta - 1
            )

        return (
            beta
            * t
            / (1 + t) ** beta
            / z
            * c.fsum(wt * integrand(t * v) for v, wt in quad)
        )

    report = []
    for k in (8, 24, 44):
        t = [c.mpf(2) ** (-k - 2 * j) for j in range(5)]
        observed = [produce(v) for v in t]
        # Include the undetermined smooth t^(5/2) term in the fit.
        design = c.matrix(
            [
                [
                    v * c.sqrt(v),
                    v**2 * c.log(v),
                    v**2,
                    v**2 * c.sqrt(v) * c.log(v),
                    v**2 * c.sqrt(v),
                ]
                for v in t
            ]
        )
        C = c.lu_solve(design, c.matrix(observed))
        u = -5 * C[3] / (3 * B * C[0])
        mark = 2 * u * (D / 2 - B / 4 - u * A * A / 4 - 2 * A * C[2] / (3 * C[0]))
        if u > 0:
            choices = [coefficient(j, u) for j in range(3)]
            q = min(range(3), key=lambda j: abs(choices[j][1] - mark))
            m = 3 * C[0] * choices[q][0] / (u * A)
        else:
            q, m = -1, 0
        report.append(
            [k, [c.nstr(y, 34) for y in observed], float(u), float(mark), q, float(m)]
        )
    assert (
        abs(report[-1][2] - 3) < 0.001
        and report[-1][4] == 1
        and abs(report[-1][5] - 5) < 0.004
    )
    return report
