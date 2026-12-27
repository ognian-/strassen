"""Fourth coefficient of the pressure for moving quadratic maps."""

from fractions import Fraction as F
from itertools import product
from math import log

from ..lv_pilot.holonomy import FIRST, SECOND


def steps(word, close=True):
    v = []
    for c in word:
        s = -1 if c == "A" else 1
        v.extend((1, 1 + s + 2j, 1 - s - 2j, 1))
    if close:
        v.append(-4 * len(word))
    return v


def coefficients(w):
    n = len(w)
    e = [int(abs(complex(x).real) ** 2 + abs(complex(x).imag) ** 2) for x in w]
    A = sum(e)
    B = sum(x * x * w[(j + 1) % n].conjugate() for j, x in enumerate(w))
    C = sum(
        x * x * w[(j + 1) % n] * w[(j + 2) % n].conjugate() for j, x in enumerate(w)
    )
    lags = [sum(v * e[(j + k) % n] for j, v in enumerate(e)) for k in range(n)]
    avg = F(7 * lags[0], 64)
    for h in (2, 4):
        avg += F(
            sum(lags[k % n] * h ** (n - k) for k in range(1, n + 1)), 4 * (h**n - 1)
        )
    return A, B, C, avg


def text(x):
    return [int(x.real), int(x.imag)]


def info(word, close=True):
    w = steps(word, close)
    A, B, C, D = coefficients(w)
    t = D + F(9, 16) * int(C.real)
    g = len(w) * log(2)
    return {
        "word": word,
        "close": close,
        "energy": A,
        "cubic": text(B),
        "angular_fourth": text(C),
        "quartic_log": str(t),
        "mean_quartic_log": str(D),
        "quartic_dimension": (float(t) + A * A / (8 * g)) / g,
    }


def census(k, close):
    d = {}
    for letters in product("AB", repeat=k):
        w = "".join(letters)
        A, B, C, D = coefficients(steps(w, close))
        d.setdefault(w.count("B"), set()).add((A, B, C, D))
    groups = []
    for n, g in d.items():
        assert len({(a, b) for a, b, c, t in g}) == 1
        groups.append(
            [
                n,
                len({c for a, b, c, t in g}),
                len({t for a, b, c, t in g}),
                len({t + F(9, 16) * int(c.real) for a, b, c, t in g}),
            ]
        )
    return {"k": k, "closed": close, "groups": groups}


def run(times, inputs):
    panel = [
        info(w, close)
        for w in ("AB", "BA", "AABB", "ABAB", FIRST, SECOND)
        for close in (True, False)
    ]
    return {
        "chosen": panel,
        "counts": [census(k, b) for k in range(1, 9) for b in (True, False)],
    }
