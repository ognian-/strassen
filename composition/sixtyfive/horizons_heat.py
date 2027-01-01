"""Finite shifts under a time error on the upstream subtraction."""

from itertools import product
from math import exp, pi, sin, sqrt

from ..sixtyfour import horizons_bank as H
from ._write import emit


def bias(d, l):
    from scipy.special import gamma, gammaincc

    c = 8 * sin(pi * l / 5) ** 2
    p = 1 / (2 * d)
    K = 16 * sqrt(pi) / (2 * pi * l * sqrt(13) / 5)
    _, _, fixed, free = H.roots(d, l)
    x, y = fixed[0], free[0]

    def f(i, t):
        return p * gamma(p) * (c * t) ** (-p) * gammaincc(p, c * t * i)

    def g(i, t):
        return -p * (f(i, t) + i * exp(-c * t)) / t

    def u(t):
        return K / (2 * t**1.5)

    known = [(1, 1 - x, 1), (0, 4 + x, -1)]
    unknown = [(1, 4 + y, 1), (1, 5 - y, -1), (0, 1 - y, -1), (0, 5 + y, 1)]
    out = []
    for controls, N, scale, sign in [
        (fixed, known, False, -1),
        (free, unknown, True, 1),
    ]:

        def weight(i, t, scale=scale):
            return 1 / f(i, t) if scale else 1

        Hprime = sign * sum(g(i, t) * weight(i, t) for i, t, s in N)
        B = sum(s * u(t) * weight(i, t) for i, t, s in N)
        price = sum(u(t) * weight(i, t) for i, t, s in N)
        move = -B / Hprime
        adverse = -price / abs(Hprime)
        assert controls[2] < 0 and adverse < move < 0
        out.append([controls, move, adverse, -controls[2] / move])
    return [d, l, out]


def run():
    return [bias(d, l) for d, l in product((2, 3), (1, 2))]


if __name__ == "__main__":
    emit(run)
