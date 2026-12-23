"""From the strassen root: python -B /path/to/verify.py > check.json
No floating point calculations are used to accept a witness.
"""

import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import isqrt, sqrt
from pathlib import Path

root = Path("artifacts")
scale = 10**17


def box(t):
    x, y = t

    def interval(u):
        m = isqrt((2 * u + 1) * scale**2 // (2 * (2 + x + y)))
        return Q(m, scale), Q(m + 1, scale)

    return interval(x), interval(y)


@cache
def corners(rect):
    return tuple(product(*rect))


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def turn(a, b, c):
    return min(cross(*p) for p in product(corners(a), corners(b), corners(c)))


def convex(poly):
    a, b, c, d = poly
    return min(turn(a, b, c), turn(b, c, d), turn(c, d, a), turn(d, a, b))


def inside(a, b, c, x):
    return min(turn(a, b, x), turn(b, c, x), turn(c, a, x))


def xy(p):
    a, b = p
    return (sqrt((a + 0.5) / (2 + a + b)), sqrt((b + 0.5) / (2 + a + b)))


def boundary(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def screen(poly):
    a, b, c, d = map(xy, poly)
    x, y = a

    def score(k):
        e = boundary(k / 256)
        u, v = e
        r = (1 - x * x - y * y) / ((u - x) ** 2 + (v - y) ** 2)
        f = x + r * (x - u), y + r * (y - v)
        if min(f) < -1e-10:
            return -1
        return min(-cross(a, b, e), -cross(b, c, e), -cross(c, d, f), -cross(d, a, f))

    return max(range(257), key=score)


def endpoints(anchor, k):
    e = boundary(Q(k, 256))
    E = tuple((z, z) for z in e)
    if anchor == (0, 0):
        assert k == 0
        return E, ((Q(0), Q(0)), (Q(1), Q(1)))
    A = box(anchor)
    # F = A + r(A-E), r=(1-|A|^2)/|A-E|^2.
    dist2 = []
    for (lo, hi), z in zip(A, e):
        dist2.append(
            (
                0 if lo <= z <= hi else min((lo - z) ** 2, (hi - z) ** 2),
                max((lo - z) ** 2, (hi - z) ** 2),
            )
        )
    assert sum(x[0] for x in dist2) > 0
    rg = [Q(1, 2 + sum(anchor)) / sum(x[i] for x in dist2) for i in [0, 1]]

    def coord(interval, z):
        cand = [x + r * (x - z) for x, r in product(interval, rg)]
        assert min(cand) > 0
        return min(cand), max(cand)

    return E, tuple(coord(t, z) for t, z in zip(A, e))


def chord(poly, k):
    a, b, c, d = map(box, poly)
    e, f = endpoints(poly[0], k)
    return min(convex([a, b, c, d]), inside(a, e, c, b), inside(a, c, f, d))


def certify():
    assert chord([(0, 0), (1, 0), (1, 1), (0, 1)], 0) > 0
    rows = json.loads((root / "campaign42/diameter.json").read_text())
    old = {tuple(r[:4]) for r in rows if r[4] == 2 or r[5]}
    old.update(
        (i, j, i, j)
        for i, j in json.loads((root / "campaign44/boundary.json").read_text())[
            "pascal"
        ]["additional"]
    )
    assert len(rows) == len({tuple(r[:4]) for r in rows}) == 405 and len(old) == 90
    lifts = {
        (2, 5): (3, 7),
        (2, 6): (6, 14),
        (3, 4): (8, 12),
        (3, 5): (8, 12),
        (3, 6): (18, 32),
        (4, 4): (10, 10),
        (4, 5): (22, 28),
        (4, 6): (43, 57),
        (5, 5): (50, 50),
    }
    negative = {(5, 6), (6, 5), (6, 6)}
    cert = []
    direct = moved = 0
    least = Q(1)
    for u, v, i, j, *_ in rows:
        key = (u, v, i, j)
        points = [(u - i, v - j), (u, v - j), (u, v), (u - i, v)]
        a, b, c, d = map(box, points)
        assert convex([a, b, c, d]) > 0
        if points[0] == (0, 0) and (i, j) in negative:
            assert key not in old
            continue
        extra = None
        if points[0] == (0, 0) and (min(i, j), max(i, j)) in lifts:
            extra = lifts[min(i, j), max(i, j)]
            if i > j:
                extra = extra[::-1]
            margin = inside(b, box(extra), d, c)
            assert margin > 0 and key not in old
            least = min(least, margin)
            points[2] = extra
            moved += 1
        else:
            direct += 1
        k = 0 if points[0] == (0, 0) else screen(points)
        m = chord(points, k)
        assert m > 0, (key, k)
        least = min(least, m)
        cert.append([key, k, extra])
    assert (direct, moved) == (386, 16)
    return dict(
        previous=len(old),
        direct=direct,
        via_neighbour=moved,
        forced=len(cert),
        least_turn=str(least),
        certificates=cert,
    )


def barriers():
    # Open half-planes ax+by>c. All comparisons have a positive uniform margin.
    H = [
        ("R", -Q("0.5"), -1, -Q("0.73")),
        ("L", -1, -Q("0.5"), -Q("0.73")),
        ("N", 1, 1, Q("1.30")),
        ("E", -1, -Q("1.00001"), -Q("1.0000051")),
        ("F", -Q("1.00001"), -1, -Q("1.0000051")),
        ("U", 1, Q("0.426"), Q("1.00005")),
        ("V", Q("0.395"), 1, Q("1.00005")),
    ]
    tol = Q(1, 10**9)
    # The incompatible pairs cannot occur even with thresholds relaxed by tol.
    # x+y>=1, x,y<=1. R implies x>.54-2tol and x+y<1.23+tol, likewise L.
    assert 2 * (Q(".73") + tol) < Q("1.5")
    assert Q("1.23") + tol < Q("1.30") - tol
    assert 1 + Q("0.00001") * (Q(".54") - 2 * tol) > Q("1.0000051") + tol
    assert Q("1.0000051") + tol < Q("1.00005") - tol
    a, b = Q(".426"), Q(".395")
    # weights 1-b and 1-a give (1-ab)(x+y) on the left.
    assert ((2 - a - b) * (Q("1.00005") - tol)) ** 2 > 2 * (1 - a * b) ** 2
    bad = [
        *map(
            frozenset,
            ["RL", "RN", "LN", "EL", "FR", "EN", "FN", "EU", "EV", "FU", "FV", "UV"],
        )
    ]
    labels = [t[0] for t in H]
    possible = [
        frozenset(c)
        for i in range(8)
        for c in combinations(labels, i)
        if not any(k <= set(c) for k in bad)
    ]
    assert not any(len(a | b | c) == 7 for a, b, c in product(possible, repeat=3))
    margins = []
    # Common perturbation discounts both 5x6 and 6x6. Its transpose handles 6x5.
    for i, j in [(5, 6), (6, 6)]:
        pts = [(0, 0), (i, 0), (i, j), (0, j)]
        for label, a, b, c in H:
            assert c * c < a * a + b * b
            margin = max(
                min(a * x + b * y - c for x, y in corners(box(p))) for p in pts
            )
            assert margin > tol
            margins.append(margin)
    return dict(
        obstructions=[[5, 6], [6, 5], [6, 6]],
        tol=str(tol),
        minimum_hit=str(min(margins)),
        possible_single_hit_sets=len(possible),
        permitted_triples=len(possible) ** 3,
    )


if __name__ == "__main__":
    print(json.dumps(dict(**barriers(), **certify()), indent=1))
