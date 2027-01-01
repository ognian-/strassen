"""Both ends of every service period on 232."""

from fractions import Fraction as Q
from itertools import product

from ..sixtyone.observations_starts import value
from ._write import emit


def tails(p, f, k):
    a, b, c, d, e = 0, 0, -f, 0, 0
    L = []
    for _ in range(k):
        v = min(2 + a, max(2 - f, 1 + e))
        a, b, c, d, e = (
            max(2 + 2 * p, 1 + p + b),
            min(max(2 - f, 1 + a), 2 + d),
            min(2 + 2 * p + e, max(2 + 2 * p, 1 + p + d)),
            min(max(0, 2 - 2 * f, 1 + c), 2 + b),
            max(0, 2 + c),
        )
        L.append((a, b, c, d, e, v))
    return L


def formula(k, p, f, w=1):
    p, f = Q(p, w), Q(f, w)
    L = tails(p, f, k)
    a, b, c, d, e, v = L[-1]
    T = [max(f, 1), max(f - Q(2, w), v) - k, a - k - p, b - k, c - k - p, d - k, e - k]
    T += [max(f, row[-1]) - i for i, row in enumerate(L[:-1], 1)]
    u = max(0, 1 - f)
    for j, (A, B, C, D, E, V) in enumerate(L, 1):
        if p <= 2 and j >= 9:
            assert all(y - x == 2 + p for x, y in zip(L[j - 3], L[j - 1], strict=True))
        if p >= 2:
            assert (B, D) == (
                2 * j - 2 + (1 + u if j % 2 else 2 * u),
                2 * j - 2 + (2 * u if j % 2 else 1 + u),
            )
            if j >= 4:
                z = L[j - 4][3]
                assert V == min(max(4 + 2 * p, 5 + p + z), max(5 + 2 * p, 4 + p + z))
    return 6 + w * (2 * f + k + p + min(T))


def run():
    T = []
    for k, p, f, w in product(
        [2, 4, 8, 11, 15],
        [0, Q(1, 3), 1, Q(5, 3), 2, Q(5, 2), 8, 200],
        [0, Q(1, 3), Q(3, 4), 1, 2, 4, 11, 88],
        [1, 3],
    ):
        q = formula(k, p, f, w)
        assert q == value(k, p, f, 2, w)
        T.append([k, str(p), str(f), w, str(q)])
    W = []
    N = 64
    k = 4 * N
    for p in (12, 14, 16):
        q = value(k, p, N, 2, 1)
        assert q == formula(k, p, N)
        old = 5 + N
        D = 1 + N + k + Q(N, 2) - 2 + Q(1, 2)
        delta = old + min((k + 1) * p, D + Q(3, 2) * p) - q
        assert delta == Q(1, 2) * (1 if p % 4 == 0 else -1)
        W.append([p, str(q), str(delta)])
    return {"periods": T, "half": W}


if __name__ == "__main__":
    emit(run)
