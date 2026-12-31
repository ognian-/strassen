"""Exact upper certificate for a last-gap spherical ambiguity."""

import argparse
import itertools
import json
from fractions import Fraction as Q
from math import comb, isqrt
from pathlib import Path

BASE = Q(227, 200)
RATE = Q(11499, 10000)


def profile(x, speed):
    a = (1 - x) ** 2
    b = 4 * x * (1 - x)
    return a * a + ((1 + speed) * b - 2 * a) ** 2 / (4 * speed)


def certify(a, b, speed=Q(256, 81), limit=BASE):
    # Recover the Bernstein coefficients from samples of the quartic.
    values = [profile(a + (b - a) * Q(i, 4), speed) for i in range(5)]
    # Gaussian elimination over Q in the Bernstein basis.
    V = []
    for i, x in enumerate(values):
        t = Q(i, 4)
        V.append([comb(4, j) * t**j * (1 - t) ** (4 - j) for j in range(5)] + [x])
    for j in range(5):
        d = V[j][j]
        V[j] = [x / d for x in V[j]]
        for k in range(5):
            if k != j:
                V[k] = [x - V[k][j] * y for x, y in zip(V[k], V[j], strict=True)]
    m = max(row[-1] for row in V)
    if m <= limit:
        yield [str(a), str(b), str(m)]
    else:
        mid = (a + b) / 2
        yield from certify(a, mid, speed, limit)
        yield from certify(mid, b, speed, limit)


def ball(t):
    return t**5 - Q(75, 8) * (t**6 / 12 - t**8 / 96 + t**10 / 1600)


def cap(k2, rate=RATE):
    z = 1 - k2 / rate**2
    if z <= 0:
        return Q(1)
    # Downward square root, then an integral lower bound on omitted mass.
    a = Q(isqrt((z.numerator * 10**12) // z.denominator), 10**6)
    return Q(1, 2) - Q(7, 11) * (a - a**3 / 3)


def integrate(n, rate=RATE):
    F = [ball(Q(i, n)) for i in range(2 * n + 1)]
    assert F[0] == 0 and F[-1] == 1 and all(x < y for x, y in itertools.pairwise(F))
    v = Q(0)
    for i in range(1, 2 * n + 1):
        for j in range(2 * n):
            h = Q(i, 2 * n + j)
            mass = (F[i] - F[i - 1]) * Q(min(2 * j + 1, 4 * n - 2 * j - 1), 2 * n * n)
            v += mass * cap(BASE + Q(64, 81) * h * h, rate)
    return v


def run():
    parts = list(certify(Q(81, 755), Q(1)))
    censored = list(certify(Q(1, 7), Q(1), Q(2), Q(1)))
    assert all(Q(t[2]) < BASE for t in parts)
    results = [integrate(n) for n in (16, 32, 64)]
    assert results[-1] < Q(247, 500)
    return {
        "pieces": parts,
        "without_time": censored,
        "prelimit": str(RATE),
        "integrals": list(map(str, results)),
        "upper_ppm": [1 + 10**6 * x.numerator // x.denominator for x in results],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
