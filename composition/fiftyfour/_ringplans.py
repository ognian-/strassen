"""Stationary small-distance colourings and the first excess over a full shell."""

import json
from functools import cache
from pathlib import Path

from ..liv_pilot.shells import index, point
from ._ringgraph import mask


@cache
def tables():
    D = json.loads(Path(__file__).with_name("_ringtables.json").read_text())
    for k in ("two", "arms"):
        T = {tuple(a): v for *a, v in D[k]}
        assert len(T) == len(D[k])
        D[k] = T
    return D


def sign(x):
    return (x > 0) - (x < 0)


def fold(x, start, period):
    a = abs(x)
    return x if a < start else sign(x) * (start + (a - start) % period)


def small(r, x, y):
    if r == 1:
        return int(tables()["one"][6 + fold(x, 1, 6)][6 + fold(y, 1, 6)])
    assert r == 2
    a, b = abs(x), abs(y)
    return tables()["two"][
        x < 0, y < 0, int(b > a), fold(abs(a - b), 3, 7), fold(min(a, b), 1, 6)
    ]


def arm(r, x, y):
    quadrant = (x < 0) * 2 + (y < 0)
    vertical = int(abs(y) > abs(x))
    if vertical:
        x, y = y, x
    a, b = abs(x), abs(y)
    assert a <= r + 2
    if b > 2 and a - b < r - 4:
        # One name per signed quadrant and difference.
        return 36 + quadrant * (2 * r - 9) + (a - b) * (-1 if vertical else 1) + r - 5
    if a < r - 2:
        if 2 * a < r:
            return 0
        key = (vertical, 0, sign(x), 0, y)
    else:
        key = (vertical, 1, sign(x), a - r, y)
    return tables()["arms"][key]


def initial(r, i):
    if i == 1 or (r == 2 and i in (2, 4)):  # No earlier centre.
        return 0
    x, y = point(i)
    if r <= 2:
        return small(r, x, y)
    if r in (3, 4):
        return tables()["three" if r == 3 else "four"][i - 1]
    return arm(r, x, y)


def lower(r, t):
    """The original shell less its middle top, plus a triangular insertion."""
    assert 0 < t < r
    H = {(x, y) for x in (-r, r) for y in range(-r - t, r - t + 1)}
    H.update((x, -r - t) for x in range(-r, r + 1))
    H.update((x, r - t) for x in range(-r, r + 1) if abs(x) > t)
    H.update((x, -r - j) for j in range(t) for x in range(-j, j + 1))
    assert len(H) == 8 * r - 2 * t - 1 + t * t
    return H


def beyond(R, r):
    """All radii at and above the board radius."""
    assert R <= r <= 2 * R
    a = r - R
    N = (2 * R + 1) ** 2
    outer = [point(i) for i in range((2 * R - 1) ** 2 + 1, N + 1)]
    if not a:
        C = outer

        def name(x, y):
            t = R - max(abs(x), abs(y))
            return (x + t * sign(x), y + t * sign(y)) if (x or y) else C[0]
    elif a == R:
        C = [(x, y) for x, y in outer if x == -R or y == -R]

        def name(x, y):
            return (x, y) if x == -R or y == -R else C[0]
    else:

        def drop(x, y):
            return (x == -R and abs(y) <= a) or (y == -R and -a < x <= a)

        C = [(x, y) for x, y in outer if not drop(x, y)]

        def name(x, y):
            if max(abs(x), abs(y)) < a:
                return C[0]
            if abs(y) < a:
                return R, y
            if abs(x) < a:
                return x, R
            t = R - max(abs(x), abs(y))
            x, y = x + t * sign(x), y + t * sign(y)
            if drop(x, y):
                if x == -R:
                    return R, y
                return x, R
            return x, y

    D = {p: i for i, p in enumerate(C)}
    assert len(D) == (
        8 * R if r == R else 4 * R + 1 if r == 2 * R else 12 * R - 4 * r - 1
    )
    return mask(index(*p) - 1 for p in C), [D[name(*point(i))] for i in range(1, N + 1)]


def check_board(r, R, assign):
    tests = 0
    P = [point(i) for i in range(1, (2 * R + 1) ** 2 + 1)]
    for i, (x, y) in enumerate(P):
        names = set()
        for u, v in P[i + 1 :]:
            if max(abs(x - u), abs(y - v)) != r:
                continue
            t = assign(r, u, v)
            assert 0 <= t < 8 * r and t not in names
            names.add(t)
            tests += 1
        if not i:
            assert len(names) == 8 * r
    return tests


def check_small(r):
    n = 0
    keys = set()
    # Includes the full reduced range of centres on the unbounded spiral.
    for x in range(-21, 22):
        for y in range(-21, 22):
            c = index(x, y)
            names = set()
            for u in range(x - r, x + r + 1):
                for v in range(y - r, y + r + 1):
                    if max(abs(x - u), abs(y - v)) != r or index(u, v) < c:
                        continue
                    a = small(r, u, v)
                    assert 0 <= a < 8 * r and a not in names
                    names.add(a)
                    keys.add(a)
                    n += 1
            if not x and not y:
                assert len(names) == 8 * r
    assert len(keys) == 8 * r
    return n


def global_name(r, x, y):
    # Lattice of equal-parity q-multiples. Consecutive sides differ by
    # (q-1,2), rotated with the first side's frame.
    h = max(abs(x), abs(y))
    if not h:
        return (0, 0)
    side = (index(x, y) - (2 * h - 1) ** 2 - 1) // (2 * h)
    q = r + 2
    a, b = ((0, 0), (q - 1, 2), (q - 3, q + 1), (-2, q - 1))[side]
    return (x - y + a - b) % (2 * q), (y + b) % q


def check_upper(r):
    totals = [0] * 3
    q = r + 2
    # Check every same-name displacement within Chebyshev distance 2r after putting
    # the first endpoint on the right. No bound on absolute spiral height.
    for h, (a, b) in enumerate(((0, 0), (q - 1, 2), (q - 3, q + 1))):
        for x in range(-2 * r, 2 * r + 1):
            for y in range(-2 * r, 2 * r + 1):
                if (x + a - y - b) % (2 * q) or (y + b) % q:
                    continue
                if h == 0:
                    assert abs(x) > r or x == y == 0
                elif h == 1:
                    if y > x:
                        assert (x, y) in ((-r - 1, -2), (1, r))
                else:
                    assert x >= 0 or abs(y) > -x
                totals[h] += 1
    return totals
