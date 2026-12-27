"""Logarithmic waves at perimeter scale, with a shifted sixth address."""

import json
from itertools import permutations

import mpmath as mp
import sympy as sp

from .waveorders import MATCHINGS, D, conditioning

SHIFTED = D[:-1] + (4,)


def certificate(positions, indices):
    """Integer polynomial representative at X=exp(pi*i/8)."""
    x = sp.Symbol("x")

    def reduce(f):
        return sp.rem(f, x**8 + 1, x)

    def entry(j, m):
        return reduce(
            sp.prod(
                x ** (j * positions[a] % 16) - x ** (j * positions[b] % 16)
                for a, b in m
            )
        )

    A = [[entry(j, MATCHINGS[i]) for i in indices] for j in range(1, len(indices) + 1)]
    result = 0
    for p in permutations(range(len(indices))):
        inv = sum(v > u for i, v in enumerate(p) for u in p[i + 1 :])
        t = (-1) ** inv
        for i, j in enumerate(p):
            t = reduce(t * A[i][j])
        result += t
    return sp.expand(result)


def compare(k):
    eps = mp.mpf(2 * k) / ((6 * k - 1) ** 2 + 1 + 10 * k)
    exact = [j * mp.pi / (8 * eps) for j in range(1, 6)]
    with mp.workdps(26):
        indices = [int(mp.nzeros(x)) + 1 for x in exact]
        z = [mp.zetazero(j) for j in indices]
        assert all(
            w.real == mp.mpf("0.5") and abs(mp.zeta(w)) < mp.mpf("1e-20") for w in z
        )
        zeros = [w.imag for w in z]
        mid = [
            (y + mp.zetazero(j + 1).imag) / 2
            for y, j in zip(zeros, indices, strict=True)
        ]
    assert all(t < x for t, x in zip(exact, zeros, strict=True))
    return {
        "k": k,
        "index": indices,
        "gamma": [mp.nstr(g, 22) for g in zeros],
        "midpoints": [mp.nstr(g, 22) for g in mid],
        "panels": {
            name: {
                shape: conditioning(k, freq, 0, d)
                for shape, d in (("uniform", D), ("shifted", SHIFTED))
            }
            for name, freq in (("grid", exact), ("zeros", zeros), ("midpoints", mid))
        },
    }


def run():
    full = certificate(SHIFTED, range(5))
    minor = certificate(D, [0, 1, 3, 4])
    assert full != 0 and minor != 0 and certificate(D, range(5)) == 0
    with mp.workdps(60):
        return {
            "shifted_determinant": str(full),
            "uniform_minor": str(minor),
            "panels": [compare(k) for k in (11, 43, 171, 682)],
        }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
