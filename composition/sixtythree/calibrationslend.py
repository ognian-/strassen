"""Two all-horizon lower envelopes with a loaned root."""

from itertools import product

from ..sixtyone.calibrations import old
from ._write import emit
from .calibrationsphase import books

RATES = (0, 5, 50, 101, 150, 200, 233, 238, 500, 5000)


def bound(F, V, K):
    for j in (0, 1):
        if all(r[j] >= 20 for r in F + V):
            return [j]
    for a, b in product(RATES, repeat=2):

        def minimum(T, a=a, b=b):
            return min(c + (x - 20) * a + (y - 20) * b for x, y, c in T)

        m = minimum(V)
        q = minimum(F) + 7 * m + a + b
        if m >= 1435 and q >= 1435 * 8 + K:
            return [a, b, m, q]
    raise AssertionError((F, V, K))


def run():
    work = old(55, "latebank")["fronts"]
    cases = old(53, "overlaps")["cases"]
    out = []
    for i, k, mark in ((349, 0, (21, 1)), (726, 2, (0, 0))):
        w = work[i]
        W = books(cases[w[0]], w, k)
        assert len(W) == 78
        R = []
        for m, j, F, E, D in W:
            R.append(
                [
                    m,
                    j,
                    F,
                    E,
                    D,
                    bound(F, E, 238 if (m, j) == mark else 398),
                    bound(F, D, 398),
                ]
            )
        out.append([i, k, mark, R])
    return out


if __name__ == "__main__":
    emit(run)
