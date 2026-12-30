"""Replay both LV centres after averaging in logarithmic time.

Use numpy with extended long double and one BLAS thread. The optional
validation against mpfr arithmetic is executed on each full run.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
from sympy import sieve

from ...lv_pilot import waves as w

OLD = Path(__file__).resolve().parents[3] / "artifacts/campaign55_pilot/waves.json"
DIGEST = "4ebcaa635dfad7d8097c628753dcf88310348c1b0b57eb56f6b267b5f08bc967"
R = np.longdouble
EULER = "0.57721566490153286060651209008240243104215933593992"
LOG2PI = "1.8378770664093454835606594728112352797227949472756"


def source():
    data = OLD.read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGEST
    roots = json.loads(data)["gamma"]
    assert len(roots) == 33
    return roots


def events(n):
    p = np.fromiter(sieve.primerange(2, n + 1), dtype=np.int64)
    a = np.zeros(n + 1, dtype=R)
    a[p] = np.log(p.astype(R))
    for j in p[p * p <= n].tolist():
        i = j * j
        while i <= n:
            a[i] = a[j]
            i *= j
    return a, p


def control_sums(p, keys):
    """Independent 160-bit enumeration of powers at the selected half-integers."""
    import gmpy2 as g

    keys = sorted(keys)
    with g.context(precision=160):
        P, L = g.mpfr(0), g.mpfr(0)
        out = {}
        e = []  # filled only for exponents at least two
        for a in p[p * p <= keys[-1]].tolist():
            j = a * a
            while j <= keys[-1]:
                e.append((j, a))
                j *= a
        e.sort(reverse=True)
        s = 0
        for n in keys:
            while s < len(p) and p[s] <= n:
                a = int(p[s])
                v = g.log(a)
                P += v
                L += v / a
                s += 1
            while e and e[-1][0] <= n:
                j, a = e.pop()
                v = g.log(a)
                P += v
                L += v / j
            x = g.mpfr(n) + g.mpfr(".5")
            z = 1 / x
            j = (1 + z) * g.log(1 + z) - (1 - z) * g.log(1 - z) - 2 * z
            B = g.sqrt(x) * (
                1
                + g.const_euler()
                + L
                - g.log(x)
                - (P + g.log(2 * g.const_pi())) / x
                - j / 2
            )
            out[n] = float(B)
    return out


def series_j(z):
    # J(z) = integral of log(1-u²) from 0 to z. Only x>=3970.
    return -(z**3) * (R(1) / 3 + z * z * (R(1) / 10 + z * z / 21))


def arithmetic(x, P, L):
    return np.sqrt(x) * (
        1 + R(EULER) + L - np.log(x) - (P + R(LOG2PI)) / x - series_j(1 / x) / 2
    )


def windows(g):
    return g[:-1], (g[1:] + g[:-1]) / 2


def models(t, g):
    for window in windows(g):
        z = np.zeros_like(t)
        for i, v in enumerate(window, 1):
            z += 2 * np.cos(v * t) / (0.25 + v * v)
            if i in (8, 32):
                yield z.copy()


def smooth_part(n):
    """n times the second difference of x log x + x J(1/x)/2, stable for large n."""
    u = 1 / n
    y = n * np.log1p(-u * u) + np.log1p(u) - np.log1p(-u)

    def f(a):
        return a * series_j(1 / a) / 2

    return n * (y + f(n - 1) - 2 * f(n) + f(n + 1))


def integer_predictions(n, g):
    """Stable even binomial expansion of the second difference at integers."""
    assert n.min() >= 3970 and np.max(np.abs(g)) < 120
    u = 1 / n**2
    l = np.log(n)
    s = smooth_part(n.astype(R)).astype(float)
    scale = -2 / np.sqrt(n)
    for window in windows(g):
        z = np.zeros_like(n)
        for i, v in enumerate(window, 1):
            rho = 0.5 + 1j * v
            # 2(ρ choose 2r)/(ρ(ρ-1)), r=1..5
            p = [1 + 0j]
            for j in (2, 4, 6, 8):
                p.append(p[-1] * (rho - j) * (rho - j - 1) / ((j + 2) * (j + 1)))
            re = 1 + u * (p[1].real + u * (p[2].real + u * (p[3].real + u * p[4].real)))
            im = u * (p[1].imag + u * (p[2].imag + u * (p[3].imag + u * p[4].imag)))
            t = v * l
            z += np.cos(t) * re - np.sin(t) * im
            if i in (8, 32):
                yield s + scale * z


def ratios(row):
    u, v, e = row
    return {
        "energy": float(f"{u[0]:.10g}"),
        "score": (1 - e / u).round(7).tolist(),
        "prediction_energy_ratio": (v / u).round(7).tolist(),
    }


def band(a, b, weights, g, control, start):
    total = np.zeros((2, len(w.KEYS) + 1, 3, 4))
    indices = np.arange(a, b + 1)
    radial = np.array(list(models(np.log(2.0 * indices) * 2, g)))
    half = np.array(list(models(np.log(2.0 * indices), g)))
    P0, L0 = start
    checks = {}
    for j, r in enumerate(range(a, b + 1)):
        lo = (2 * r - 1) ** 2 + 1
        hi = lo + 8 * r + 1
        n = np.arange(lo, hi, dtype=R)
        lam = weights[lo:hi]
        P = np.cumsum(lam) + P0
        L = np.cumsum(lam / n) + L0
        P0, L0 = P[-2], L[-2]
        x = n + R(".5")
        B = arithmetic(x, P, L).astype(float)
        for i in (lo, hi - 1):
            if i in control:
                v = B[i - lo]
                assert abs(v - control[i]) < 3e-10, (i, v, control[i])
                checks[str(i)] = round(control[i], 12)
        W = w.probes(r)
        if r in (a, b):
            w.check_coordinates(r, W)
        Z = np.array(list(models(np.log(x.astype(float)), g)))
        A = np.array(list(integer_predictions(n.astype(float), g)))
        for c in range(2):
            sl = slice(c, c + 8 * r)
            total[c, :-1] += w.observe(B[sl], Z[:, sl], W, r, radial[:, j], half[:, j])
            T = lam[sl].astype(float)
            U = A[:, sl]
            total[c, -1, 0] += w.energy(T)
            total[c, -1, 1] += w.energy(U)
            total[c, -1, 2] += w.energy(U - T)
    results = {}
    for i, T in enumerate(total, 1):
        assert np.allclose(T[0], T[1] + T[2], rtol=1e-10)
        results[str(i)] = {
            name: ratios(row) for name, row in zip([*w.KEYS, "integer"], T, strict=True)
        }
    return {
        "radii": [a, b],
        "sites": (2 * b + 1) ** 2 - (2 * a - 1) ** 2,
        "centres": results,
        "control": checks,
    }, (P0, L0)


def run():
    assert np.finfo(R).eps < 2e-19
    g = np.array(source(), dtype=float)
    a, p = events((2 * w.BANDS[-1][1] + 1) ** 2 + 1)
    selected = {
        n
        for r in sum(w.BANDS, ())
        for n in ((2 * r - 1) ** 2 + 1, (2 * r + 1) ** 2 + 1)
    }
    control = control_sums(p, selected)
    first = (2 * w.BANDS[0][0] - 1) ** 2 + 1
    state = np.sum(a[:first]), np.sum(a[1:first] / np.arange(1, first))
    out = []
    for lo, hi in w.BANDS:
        r, state = band(lo, hi, a, g, control, state)
        out.append(r)
        print("radii", lo, hi, "verified", len(r["control"]), flush=True)
    assert {int(k) for item in out for k in item["control"]} == selected
    return {
        "reference": DIGEST,
        "columns": ["zeros8", "zeros32", "midpoints8", "midpoints32"],
        "bands": out,
    }
