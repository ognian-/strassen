"""LX. Acquisition costs on the original radius bands under hidden locks and gains."""

import argparse
import json
from fractions import Fraction as Q
from itertools import product
from math import log
from pathlib import Path

import mpmath as mp
import numpy as np

from ..fiftynine.shortbands import LIMITS, recover

ROOT = Path("artifacts/campaign59")
A = 2.5


def solve(b, h, z, clock_ratio=None):
    """Four-threshold R/(J-T), after the known local scaling."""
    t = np.array([1.0, 2.0, 3.0, 4.0])
    partial, offset = (1.0, 0.0) if clock_ratio is None else (clock_ratio, A)
    if b == A:
        B = np.stack([np.ones(4), np.log(t), t, t * np.log(t)], axis=1)
        u, v, w, _ = np.linalg.solve(B, z)
        return (w / h + offset * (5 / 3) * partial * u) / (5 / 3 * partial * u - v)
    if b == 2:
        z = np.sqrt(t) * z
    u, _, w, _ = np.linalg.solve(np.stack([np.ones(4), t**0.5, t, t**1.5], axis=1), z)
    tau = (3 if b == 2 else 1.4) * partial
    return (w / h / u + offset * tau) / (tau + int(b == 3))


def issued(b, h, c):
    """Probability curve for F=(s^alpha/2)(1-cs) through 1/16, frozen to the unit atom."""
    s = 1 / 16

    def integ(e, y):
        return log(s / y) if e == 0 else (s**e - y**e) / e

    def one(y):
        return y**b * (
            1
            + 0.5 * s**A * (1 - c * s) * (s ** (-b) - 1)
            + b * 0.5 * (integ(A - b, y) - c * integ(A + 1 - b, y))
        )

    return np.array([one(j * h) for j in (1, 2, 3, 4)])


def local():
    table = []
    for b in (2, 2.5, 3):
        for name, c in LIMITS.items():
            for n in (12, 16, 20):
                h = 2.0**-n
                R = issued(b, h, c)
                K = issued(2 * b, h, c)
                Z = R / (K - R * R)
                expected = solve(b, h, Z)
                for rho in [1.0, 0.1, h**0.5]:
                    G = np.array([0.95, 0.37, 0.31, 0.25])
                    F = G * R**2
                    J = G * (rho * K + (1 - rho) * R**2)
                    estimate = solve(b, h, G * R / (J - F))
                    assert abs(estimate - expected) < 1e-5
                table.append([2 * b, name, n, float(expected)])
    return table


def best(x):
    return min(LIMITS, key=lambda key: abs(x - LIMITS[key]))


def interior(y, b, law, n):
    from ..fiftyeight import radial

    ell = -log(y)
    z, w = radial.nodes(n)
    v = ell * z * z
    samples = radial.law(
        np.expm1(v), {"time": "original5", "selected": "selected3"}[law], n
    )
    return y**b * (1 + b * ell * ((samples * np.exp(b * v)) @ (2 * z * w)))


def archive():
    p = json.loads((ROOT / "shortbands.json").read_text())["bands"]
    q = json.loads((ROOT / "doubleball.json").read_text())
    out = []
    for (m, name, k, single, *_), pair in zip(p, q, strict=True):
        assert (m, name, k) == (pair["dimension"], pair["law"], pair["k"])
        h = 2.0**-k
        G = np.array([0.73, 0.7300073, 0.73])
        H = np.array(single)
        F = G * np.array(pair["independent"])
        R = G * H
        assert np.allclose(F / R, H, rtol=1e-13, atol=0.0)
        lock = np.array(pair["paired"])
        assert abs(recover(h, m, G * lock / (R * R / F)) - pair["coefficient"]) < 1e-6
        raw = recover(h, m, G * lock)
        record = {
            "d": m,
            "law": name,
            "k": k,
            "raw": raw,
            "corrected": pair["coefficient"],
            "opposite": recover(h, m, lock * np.array([1.0, 1 - 0.00001, 1.0])),
        }
        for rho in (1.0, 1 / 256):
            mixed = G * (rho * lock + (1 - rho) * H**2)
            v = recover(h, m, (mixed - F) / (R**2 / F))
            record[str(rho)] = v

        # The first decision threshold in ppm when a clean decision was correct.
        def shift(ppm, h=h, m=m, lock=lock):
            return recover(h, m, lock * np.array([1.0, 1 + ppm / 1.0e6, 1.0]))

        if best(shift(0)) == name:
            for sign in (-1, 1):
                hi = 1.0
                while hi <= 10000 and best(shift(sign * hi)) == name:
                    hi *= 2
                if hi > 10000:
                    continue
                lo = 0.0
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if best(shift(sign * mid)) == name:
                        lo = mid
                    else:
                        hi = mid
                record["ppm_" + str(sign)] = round(sign * hi, 6)
        if name != "weight":
            for order in (64, 96):
                if m == 5 and k == 16 and name == "time":
                    y = 2 * h * (1 + 1e-5)
                    wrong_h = H.copy()
                    wrong_k = lock.copy()
                    wrong_h[1] = interior(y, m / 2, name, order)
                    wrong_k[1] = interior(y, m, name, order)
                    wrong_r = G * wrong_h
                    wrong_t = G * wrong_h**2
                    wrong_gain = wrong_r**2 / wrong_t
                    record["actuator_" + str(order)] = float(
                        recover(h, m, G * wrong_k / wrong_gain)
                    )
                y = 3 * h
                R4 = np.insert(H, 2, interior(y, m / 2, name, order))
                J4 = np.insert(lock, 2, interior(y, m, name, order))
                record["four_" + str(order)] = float(solve(m / 2, h, R4 / (J4 - R4**2)))
        out.append(record)
    return out


def clock():
    out = []
    with mp.workdps(30):
        for b in (mp.mpf(2), mp.mpf("2.5"), mp.mpf(3)):
            # Use min/max angular variable after ordering the two uniform placements.
            def I(k, b=b):
                return mp.quad(lambda u: u ** (b - 1) / (1 + u) ** k, [0, 1])

            r = I(A + 1) / I(A)
            z = mp.mpf(1) / 2

            def integrate(t, b=b):
                return mp.quad(
                    lambda u: (
                        u ** (b - 1) * ((1 / t + u) ** (-A) + (u / t + 1) ** (-A))
                    ),
                    [0, 1],
                )

            tilted = integrate(z) / integrate(1)
            B = 2 * b / (2 * b - A)
            plain = (
                z**b + (b / B) * (z**A - z**b) / (b - A)
                if b != A
                else z**b * (1 - b / B * mp.log(z))
            )
            assert 0 < plain < tilted < 1
            t = np.arange(1.0, 5.0)
            h = 1 / 256.0
            c = LIMITS["selected"]
            v = (c - A) * float(r)
            zcase = {
                2: (1 + 3 * v * h * t) / np.sqrt(t),
                2.5: 9.0 - np.log(t) + (c + 5 / 3 * v * (9.0 - np.log(t))) * h * t,
                3: 1.0 + (c + 1.4 * v) * h * t,
            }
            assert abs(solve(float(b), h, zcase[float(b)], float(r)) - c) < 1e-9
            out.append(
                {
                    "d": int(2 * b),
                    "conversion": float(r),
                    "clock": float(tilted),
                    "full": float(plain),
                    "limits": {
                        k: float((v - A) * r)
                        for k, v in LIMITS.items()
                        if k != "weight"
                    },
                }
            )
    return out


def examples():
    # The five-site row gains can cancel a whole interior family.
    def table(sign):
        D = [[Q(1, 25) for _ in range(5)] for _ in range(5)]
        for i, j in product(range(2), repeat=2):
            D[i][j] += sign * (-1) ** (i + j) * Q(1, 400)
        return D

    a, b = table(0), table(1)

    def prob(M, x, y):
        return sum(
            M[i][j] * x ** (i + 1) * y ** (j + 1)
            for i, j in product(range(5), repeat=2)
        )

    gains = []
    for x, y in product([Q(i, 16) for i in [1, 5, 11, 15]], repeat=2):
        u, v = prob(a, x, y), prob(b, x, y)
        ref = sum(x**k for k in range(1, 6)) / 5
        g = Q(3, 4) * u / v
        assert Q(2, 3) < g < 1 and g * v == Q(3, 4) * u and g * v * ref / (g * ref) == v
        gains.append(str(g))
    return gains


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    arg = cli.parse_args()
    arg.out.write_text(
        json.dumps(
            {
                "local": local(),
                "archive": archive(),
                "clock": clock(),
                "green": examples(),
            },
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    )
