"""LXVI. Certified all-cap intervals from the archived all-pair unit slopes."""

from fractions import Fraction as Q
from itertools import pairwise

from ..sixtyone.calibrations import old
from ._write import emit


def intervals(archive):
    T = [(p, [(b, s) for b, s, _ in X]) for p, _, _, X, _ in archive if p >= 48]
    final = [(b, s) for b, s, _ in archive[-1][3]]
    T.append((1755, final))
    keep = []
    ties = []

    def add(a, b):
        if a < b:
            keep.append((a, b))

    for (p, U), (q, V) in pairwise(T):
        for j in (3, 4, 5):
            assert U[j][1] >= V[j][1]
        left = (
            U[3][0] + p * U[3][1] + U[5][0] + p * U[5][1] - 2 * (U[4][0] + p * U[4][1])
        )
        slope = U[3][1] + U[5][1] - 2 * U[4][1]
        if left == 0:
            ties.append((p, slope))
        X = []
        for (c, s), (d, t) in zip(U, V, strict=True):
            # Lower supports valid on [p,q]. Include the limit line
            # with slope t only if bytes are certified at the tail.
            if q == 1755:
                L = [(d, t), (c + p * (s - t - 1), t + 1)]
                if s == t:
                    L = [(c, s)]
            else:
                g = Q(d + t * q - c - s * p, q - p)
                L = [(c + p * (s - g), g)]
            X.append(L)
        # Compare with each of the two purchased five-stock schedules.
        for b, z in (U[4], V[4]):
            lo, hi = Q(p), Q(q)
            for i in range(1, 5):
                for j in range(5, 13):
                    for c, s in X[i - 1]:
                        for d, t in X[j - 1]:
                            if j == 5:
                                a, h = c - b, s - z
                            else:
                                a = (j - 5) * (c - b) + (5 - i) * (d - b)
                                h = (j - 5) * (s - z) + (5 - i) * (t - z)
                            if h > 0:
                                lo = max(lo, -Q(a, h))
                            elif h < 0:
                                hi = min(hi, -Q(a, h))
                            elif a <= 0:
                                hi = lo
            add(lo, hi)
        # A slope saving beyond the selected p slope requires at least
        # gcd(p,4) extra at p. All slopes here are >=t.
        if q < 1755:
            import math

            clip = min(
                [
                    Q(math.gcd(p, 4), s - t)
                    for (c, s), (d, t) in zip(U, V, strict=True)
                    if s > t
                ]
                or [q - p]
            )
            lo, hi = Q(p), min(Q(q), p + clip)
            for i in range(1, 5):
                c, s = U[i - 1]
                for j in range(5, 13):
                    b, z = U[4]
                    d, t = U[j - 1]
                    if j == 5:
                        a, h = c - b, s - z
                    else:
                        a = (j - 5) * (c - b) + (5 - i) * (d - b)
                        h = (j - 5) * (s - z) + (5 - i) * (t - z)
                    if h > 0:
                        lo = max(lo, -Q(a, h))
                    elif h < 0:
                        hi = min(hi, -Q(a, h))
                    elif a <= 0:
                        hi = lo
            add(lo, hi)
    out = []
    for a, b in sorted(keep):
        if out and (
            a < out[-1][1] or a == out[-1][1] and any(a == p for p, _ in T if p > 48)
        ):
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    print(out, ties, flush=True)
    return [[list(map(str, k)) for k in out], ties]


def run():
    return intervals(old(63, "calibrationsstock"))


if __name__ == "__main__":
    emit(run)
