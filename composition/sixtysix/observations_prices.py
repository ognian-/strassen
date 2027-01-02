"""Simultaneous tangent prices and simultaneous affinity losses."""

from fractions import Fraction as Q
from math import cos, log2, pi, sqrt

from ..fiftyseven.choicesbase import past
from ..sixtyfive.observations_guard import affinity, cuts
from ._write import emit


def charges():
    N = 4096
    f = 7 * N // 2 + 6

    def dip(j):
        return Q(f - 6, j) - 2

    def E(p):
        return p + f - 4 - 2 * (f - 6) / (p + 2)

    def value(p):
        j = (f - 6) // (p + 2)
        return p + min(max(f - 4 - 2 * l, 2 + l * p) for l in (j, j + 1))

    def quote(j):
        p = dip(j)
        a = int(1 + 2 * (f - 6) / (p + 2) ** 2)
        for t in (a, a + 1):
            h = E(p) - p * t
            if Q(1, 40) < int(h) + 1 - h < Q(2, 3):
                return [j, t, int(h) + 1]
        raise ValueError

    L = [quote(j) for j in [N, N + 64, N + 128]]
    samples = []
    for j, _, _ in L:
        for v in range(j - 6, j + 7):
            X = []
            for i, p in enumerate((dip(v), dip(v) + Q(2, N))):
                a = value(p)
                b = min(t * p + h for _, t, h in L)
                if i == 0:
                    assert a == E(p) < b
                else:
                    assert E(p) < b < a
                X.append(str(b - a))
            samples.append([v, X])
    return [N, L, samples]


def run():
    L = log2(3)
    g = log2((1 + sqrt(5)) / 2)
    B = L - 1
    tau = cos(pi / 18)
    rows = []
    for t in [40, 50, 54, 60, 80]:
        M = max(3 * tau**t, 1 + 2 * (2 * tau - 1) ** t)
        eta = (L * g - log2(M)) / (2 * t * L)
        rows.append([t, M, eta, B + g * g + eta * (1 - g)])
    Y, _ = cuts(8)
    T = past(65, "observations_guard")
    return {
        "prices": charges(),
        "rates": rows,
        "affinity": affinity(Y, 5),
        "guard": [T["fees"], T["boundary"]],
    }


if __name__ == "__main__":
    emit(run)
