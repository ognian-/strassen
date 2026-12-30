"""Exact delay filters and numerical checks of the prime-power covariance."""

from fractions import Fraction
from math import gcd, isqrt

import mpmath as mp
import numpy as np

from . import zeta_bands as zb


def rows(limit):
    """First-occurrence inversion of the complete polygon sums."""
    r = {}
    for m in range(1, limit + 1):
        previous = [r[d] for d in range(1, m) if not m % d]
        r[m] = tuple(
            (m if not j else 0) - sum(p[j % len(p)] for p in previous) for j in range(m)
        )
    return r


def at_root(c, q):
    """P(√q) as an exact integer or a pair of components."""
    a = b = 0
    for v in reversed(c):
        a, b = v + q * b, a
    s = isqrt(q)
    if s * s == q:
        return (a + s * b, 0)
    return (a, b)


def at(c, x):
    y = 0
    for v in reversed(c):
        y = v + x * y
    return y


def check_clocks():
    table = rows(240)
    zero = []
    for m, c in table.items():
        assert c[0] == sum(gcd(j, m) == 1 for j in range(m))
        for q in range(2, 129):
            if at_root(c, q) == (0, 0):
                zero.append([m, q])
    assert zero == [[6, 4], [12, 2]]
    for m, d in ((12, 2), (24, 4), (36, 6), (72, 12)):
        assert table[m] == tuple(0 if i % d else d * table[6][i // d] for i in range(m))
    # Compare every sampled power of two beyond the last shift.
    checks = []
    for e in range(12, 101):
        for m, a in ((12, 1), (6, 2)):
            assert all(e > a * j for j in range(m))
            checks.append(at_root(table[m], 2**a))
    assert set(checks) == {(0, 0)}
    assert at(table[6], -1) == at(table[6], 2) == 0
    assert at(table[6], Fraction(1, 2)) == Fraction(63, 32)
    return {
        "grid": [240, 128],
        "zero": zero,
        "late_powers": len(checks),
        "reverse": [str(at(table[6], x)) for x in [2, Fraction(1, 2)]],
        "layers": {
            str(m): {
                "row": c,
                "l1": str(Fraction(sum(map(abs, c)), m)),
                "at_sqrt2": at_root(c, 2),
            }
            for m, c in table.items()
            if m in (1, 2, 6, 12, 24, 36, 60, 70)
        },
    }


def jfun(t):
    return (
        (1 + t) * mp.log(1 + t) - (1 - t) * mp.log(1 - t) - 2 * t
        if t != 1
        else 2 * mp.log(2) - 2
    )


def weights(limit):
    ret = [0] * (limit + 1)
    for n in range(2, limit + 1):
        if not any(n % d == 0 for d in range(2, isqrt(n) + 1)):
            a = n
            while a <= limit:
                ret[a] = n
                a *= n
    return ret


def old_points(data):
    """Use two direct forms of (1). Split integrals at the actual jumps."""
    C = 2 + mp.euler - mp.log(4 * mp.pi)
    lx = mp.log(2 * mp.pi)
    v = weights(257)

    def E(x):
        return -mp.log(x) + lx * (1 - 1 / x) + (jfun(1) - jfun(1 / x)) / 2

    P = L = I = 0
    A = [mp.mpf(0)]
    comparison = []
    for j in range(1, 258):
        x = mp.mpf(j)
        if j > 1:
            I += P / (x * (x - 1))
        if v[j]:
            d = mp.log(v[j])
            P += d
            L += d / x
        B = mp.sqrt(x) * (C + E(x) + I)
        raw = mp.sqrt(x) * (
            1 + mp.euler + L - mp.log(x) - (P + lx) / x - jfun(1 / x) / 2
        )
        assert abs(raw - B) < mp.mpf("1e-49")
        A.append(mp.sqrt(x) * B + x * (mp.log(x) + jfun(1 / x) / 2))
        if j in (1, 2, 3, 4, 6, 12, 16, 24, 36, 60, 70, 128, 210, 256):
            partial = [
                sum(
                    2 * mp.cos(t * mp.log(x)) / (mp.mpf(".25") + t * t)
                    for t in data[:m]
                )
                for m in (8, 32)
            ]
            comparison.append([j, *[mp.nstr(d, 16) for d in (B, *partial)]])
    residual = [
        abs(j * (A[j + 1] - 2 * A[j] + A[j - 1]) - (mp.log(v[j]) if v[j] else 0))
        for j in range(2, 257)
    ]
    assert max(residual) < mp.mpf("1e-44")
    return {
        "columns": ["integer", "arithmetic", "8", "32"],
        "samples": comparison,
        "bends_checked": len(residual),
        "nonzero": sum(x > 0 for x in v[2:257]),
        "bend_tolerance": "1e-44",
        "formula_tolerance": "1e-49",
    }


def spectrum():
    g = np.array(zb.source(), dtype=float)
    t = np.log(np.array([1.5, 53.5, 73.5, 1024.5, 2049.5, 31828.5, 4194304.5]))
    expected = dict(zb.w.models(t, g))
    G = list(zb.models(t, g))
    i = 0
    for group, gammas in zip(("zeros", "midpoints"), zb.windows(g), strict=True):
        for r in (8, 32):
            # Apply (d/dt - 1/2) before the observation.
            v = (
                sum(-2 * h * np.sin(t * h) / (0.25 + h * h) for h in gammas[:r])
                - 0.5 * G[i]
            )
            assert np.max(np.abs(v - expected[group + str(r)])) < 3e-13
            i += 1
    with mp.workdps(55):
        roots = list(map(mp.mpf, zb.source()))
        C = 2 + mp.euler - mp.log(4 * mp.pi)
        report = {
            "mass": mp.nstr(C, 18),
            "prices": {},
            "lv_samples": t.size,
            "columns": list(expected),
        }
        for r in (8, 32):
            u = [mp.mpf(".25") + t * t for t in roots[:r]]
            cost = sum(1 / x for x in u)
            report["prices"][r] = {
                "integrated": mp.nstr(cost, 16),
                "original": mp.nstr(sum(1 / mp.sqrt(x) for x in u), 16),
                "mass_fraction": mp.nstr(2 * cost / C, 16),
            }
        report["spatial"] = old_points(roots)
        return report


def run():
    return {"filters": check_clocks(), "spectral": spectrum(), "LV": zb.DIGEST}
