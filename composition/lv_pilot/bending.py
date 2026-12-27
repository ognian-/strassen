"""Annular transfer coefficients for the perturbed cyclic quadratic maps."""

import json
from collections import defaultdict
from itertools import product
from math import factorial, prod

import numpy as np

from .marked import moment, path


def poch(a, n):
    return prod(a + i for i in range(n)) / factorial(n)


def pull(series, w):
    """Normalized inverse transfer conjugated by |z|^-1 through order three.

    Key (m,a,b) represents eps^m z^-a conjugate(z)^-b. a-b is integral.
    All operations are dyadic on the integer tests at the chosen lengths.
    """
    out = defaultdict(complex)
    for (m, a, b), value in series.items():
        assert (a - b) % 1 == 0
        if (a - b) % 2:
            continue
        for p in range(4 - m):
            for q in range(4 - m - p):
                out[m + p + q, a / 2 + p, b / 2 + q] += (
                    value
                    * poch((1 + a) / 2, p)
                    * poch((1 + b) / 2, q)
                    * w**p
                    * w.conjugate() ** q
                )
    return dict(out)


def mean_coefficients(word):
    series = {(0, 0, 0): 1}
    for v in word:
        series = pull(series, v)
    return [
        sum(c for (m, a, b), c in series.items() if m == i and a == b) for i in range(4)
    ]


def new_period(w):
    # Subtract the first period to include exactly one copy of the cyclic seam.
    w = list(w)
    first, second = mean_coefficients(w), mean_coefficients(w + w)
    return np.subtract(second, first)


def census(k):
    sums = set()
    for signs in product((-1, 1), repeat=k):
        _, v = path(signs)
        w = [complex(x) for x in v]
        e = sum(x.real * x.real + x.imag * x.imag for x in w)
        b = moment(v)
        assert e == 16 * k * k + 14 * k
        assert b.real == 16 * k * k - 16 * k - 1 - 5 * sum(signs)
        assert b.imag == -10 * k + 8 * sum(signs)
        if k <= 2:
            assert np.array_equal(new_period(w), [0, 0, e / 4, 3 * b.real / 8])
        sums.add(int(b.real))
    return {"k": k, "words": 2**k, "energy": int(e), "real_cubics": sorted(sums)}


def run():
    base = []
    for s in (-1, 1):
        _, v = path([s])
        w = list(map(complex, v))
        base.append(
            {
                "sign": s,
                "first": [x.real for x in mean_coefficients(w)],
                "subsequent": new_period(w).real.tolist(),
            }
        )
    return {"cyclic": base, "schedules": [census(k) for k in range(1, 9)]}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
