"""LX. Uniform precision price at all calibrated origins on the ten-layer board."""

from fractions import Fraction as Q
from itertools import pairwise
from math import atan2, gcd, isqrt

from .measured import SPLIT, save
from .measured_angles import layers, power


def cover():
    z = []
    for p, (u, v) in SPLIT.items():
        for j in range(1, 5):
            a, b = power(u, v, 8 * j * 22)
            z.extend((a, s * b, p ** (4 * j * 22)) for s in (-1, 1))
    z.sort(key=lambda t: atan2(t[1] / t[2], t[0] / t[2]))
    # Validate cyclic order by the half-plane cuts and integer determinants.
    assert (
        sum(1 for a, b, n in z[:24] if b < 0)
        == sum(1 for a, b, n in z[24:] if b > 0)
        == 24
    )
    dot = []
    for (a, b, N), (c, d, M) in pairwise([*z, z[0]]):
        assert a * d > b * c
        dot.append(Q(a * c + b * d, N * M))
    base = min(dot)

    def root(x):
        S = 10**30
        l = Q(isqrt(int(x * S * S)), S)
        assert l * l <= x < (l + Q(1, S)) ** 2
        return l

    upper = root((1 - root((1 + base) / 2)) / 2) + Q(1, 10**30)
    bound = 9 * upper / 16**11 + Q(36, 16**22 - 1)
    return z, bound


def best_origin(z):
    best = []
    for i in range(1, 17):
        for j in range(1, i + 1):
            if gcd(i, j) > 1:
                continue
            x, y = power(i, j, 44)
            score = min(Q(x * a - y * b, (i * i + j * j) ** 22 * N) for a, b, N in z)
            best.append((score, i, j))
    return max(best)[1:]


def price():
    z, bound = cover()
    i, j = best_origin(z)
    a, b = i * i - j * j, 2 * i * j
    K = 22
    board = [tuple(row[0]) for row in layers()["classes"]]
    records = []
    for p, (u, v) in SPLIT.items():
        for h in range(1, 5):
            r, t = power(u, v, 8 * h)
            D = p ** (4 * h) * (i * i + j * j)
            for s in (-1, 1):
                g, k = a * r - s * b * t, b * r + s * a * t
                assert g * g + k * k == D * D
                re = [Q(-power(g, k, m)[0], m * (16 * D) ** m) for m in range(1, K + 1)]
                for x, y in board:

                    def signal(n, m):
                        out = 1
                        for q in (2, 3, 5, 7, 11):
                            if n % q == 0:
                                out *= q - 1 if m % q == 0 else -1
                        return out

                    val = sum(
                        E * signal(x, m) * signal(y, m)
                        for m, E in enumerate(re, start=1)
                    )
                    records.append((val, [p, h, s, x, y]))
    records.sort()
    assert len(records) == 1680
    gap, first, second = min((M - l, v, w) for (l, v), (M, w) in pairwise(records))
    tail = Q(15 * K + 16, 225 * 16**K)
    assert gap > 2 * tail
    bits = next(b for b in range(200) if Q(2, 2**b) < gap - 2 * tail)
    assert Q(2, 2 ** (bits - 1)) > bound
    return {
        "direction": [i, j],
        "calibration": [a, b, i * i + j * j],
        "universal_upper": float(bound),
        "bits": bits,
        "gap": [float(gap - 2 * tail), float(gap + 2 * tail)],
        "pair": [first, second],
    }


if __name__ == "__main__":
    save(price())
