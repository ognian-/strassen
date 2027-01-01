"""Global pricing for First at 233, including both endpoint policies."""

from fractions import Fraction as Q
from itertools import product

from ..sixtyone.observations_starts import value
from ._write import emit


def formula(k, p, f, w=1):
    m = (k + 1) // 2
    terms = [max(m * p, w - f + (m - 1) * p), max(f - 2 * w, w - f, 0)]
    if m >= 3:
        i = max(2, min(m - 1, int((f - w) // (2 * w + p))))
        terms += [max(f - 2 * z * w, w + z * p) for z in {i, min(m - 1, i + 1)}]
    return 6 + 2 * f + k * w + p + min(terms)


def run():
    T = []
    for k, p, f, w in product(
        [5, 6, 9, 12],
        [0, Q(1, 3), 1, 3, 200],
        [0, 1, 2, 3, 4, 5, 8, 11, 16, 24, 201],
        [1, 3],
    ):
        q = value(k, p, f, 3, w)
        assert q == formula(k, p, f, w)
        T.append([k, str(p), f, w, str(q)])
    W = []
    N = 64
    for A, k, offset, s in [
        (7 * N // 2, 48 * N, Q(2, N), 1 + round(4 * N / 7)),
        (2 * N * N, 8 * N, Q(1), 2),
    ]:
        f = 1 + A
        p0 = Q(A, N) - 2
        D = formula(k, p0, f) + Q(1, 4) - s * p0 - (5 + f)
        assert D >= 0
        for j, h in product(range(N, N + 3), range(2)):
            p = Q(A, j) - 2 + h * offset
            q = value(k, p, f, 3)
            assert q == formula(k, p, f)
            delta = 5 + f + min((k + 1) * p, D + s * p) - q
            assert delta > 0 if h == 0 else delta < 0
            W.append([A, k, s, str(D), j, h, str(p), str(q), str(delta)])
    return {"prices": T, "windows": W}


if __name__ == "__main__":
    emit(run)
