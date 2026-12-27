"""Direct physical integer masks and finite ring domains shared by LV panels."""

from math import isqrt

import numpy as np


def primes(maximum):
    p = np.ones(maximum + 1, dtype=bool)
    p[:2] = False
    for j in range(2, isqrt(maximum) + 1):
        if p[j]:
            p[j * j :: j] = False
    return p


def rings(a, b, m):
    """Complete perimeter groups at all radii divisible by m."""
    for r in range(((a + m - 1) // m) * m, b + 1, m):
        yield r, r * 4 // m


def counts(bits):
    n = len(bits)
    return np.bincount((1 << np.arange(n)) @ (bits & 1), minlength=1 << n)


def pcg(seed):
    return np.random.Generator(np.random.PCG64(seed))


def rounded(x):
    return float(f"{x:.12g}")
