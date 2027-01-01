"""LXV. Signed product trace, fixed Kummer periods and degree-seven tests."""

import json
from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path

from ..sixtyfour.strata import L, S, approximation, steps
from ._write import emit

H = (1, 0, 0, 0)
U = (0, 1, 0, 0)
P = ((0, 0, 1, 0), (0, 0, 0, 1), (1, -1, -1, 0), (1, 1, 0, -1))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def pair(a, b):
    return tuple(x * y for x in a for y in b)


def orbit(a, b):
    value = pair(H, H)
    for j in (0, 2):
        value = sub(value, pair(P[(a + j) % 4], P[(b + j) % 4]))
        value = sub(value, pair(sub(H, P[(-a + j) % 4]), sub(H, P[(-b + j) % 4])))
    return value


def traces():
    rows = []
    for a, b in product(range(4), repeat=2):
        v = orbit(a, b)
        assert (v == pair(U, U)) == bool((a - b) % 2)
        rows.append([a, b, v])
    return rows


def brackets(x, tol):
    a, b, c, d = 0, 1, 1, 1
    while True:
        y = Fraction(a + c, b + d)
        if y < x - tol:
            a, b = a + c, b + d
        elif y > x + tol:
            c, d = a + c, b + d
        else:
            break
    assert b * c - a * d == 1
    return [a, b, c, d, b + d - 1]


def first(x, eps, tol):
    a, b, c, d = 0, 1, 1, 1
    while True:
        assert b * (x - eps) - a > (b % 2) * tol and c - d * (x + eps) > (d % 2) * tol
        m, n = a + c, b + d
        if n % 2 and abs(n * x - m) + n * eps < tol:
            return [a, b, c, d, m, n]
        if n * x > m:
            a, b = m, n
        else:
            c, d = m, n


def period():
    path = Path(__file__).resolve().parents[2] / "artifacts/campaign64/strata.json"
    old = json.loads(path.read_text())["holomorphic"]
    q = Fraction(old["approx_times_10to60"], 10**60)
    assert old["residual_times_10to62"] <= 26442
    tol = Fraction(6, 10**56)
    p = [(1025, 0), (0, 0), (6142, -256), (0, 0), (1025, 0)]
    A = B = 0
    for i in range(steps):
        a, b, e, size = approximation(p, i)
        assert size < 13 and e < Fraction(27, 10**59)
        A += sum(t * (L // k) for k, t in enumerate(a, 1))
        B += sum(t * (L // k) for k, t in enumerate(b, 1))
    assert 2 * S * steps * L < 8 * A < 9 * S * steps * L
    r = Fraction(
        abs(64 * A * B - A * A + B * B) * 10**65,
        (A * A + B * B) * isqrt(1025 * 10**130),
    )
    eps = Fraction(1, 10**52)
    labels = []
    for j in (3, 6, 9, 12, 15, 18, 21):
        labels.append([1, j, first(r, eps, Fraction(1, 10**j))])
    return {
        "even": brackets(q / 2, tol / 2),
        "integer": brackets(q, tol),
        "angle_times_10to48": int(r * 10**48),
        "positive": 64 * A * B > A * A - B * B,
        "odd": labels,
    }


def slopes():
    out = []
    for p in (2, 3, 7, 13, 709):
        # Exclude bad slopes for the first continuation; at seven
        # all slopes incur the common scalar 7 before normalization.
        bad = [s for s in range(p) if (1 - 7 * s * s) % p == 0]
        menu = [(0, 1)] + [(1, t) for t in range(p)]
        assert all((a * d - b * c) % p for (a, b), (c, d) in combinations(menu, 2))
        out.append([p, bad, len(menu)])
    return out


def run():
    return {"trace": traces(), "period": period(), "degree_seven": slopes()}


if __name__ == "__main__":
    emit(run)
