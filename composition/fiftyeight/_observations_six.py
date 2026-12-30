"""Exact supporting regions for six-bit costs using homogeneous vertices."""

from functools import cache
from itertools import combinations, product
from math import gcd

from ..fiftyfive.booleans import cap
from ..fiftysix.firstballs import capacity


def dot(v, b):
    return sum(x * y for x, y in zip(v, b, strict=True))


def clip(vertices, faces, h):
    values = [dot(x, h) for x in vertices]
    if min(values) >= 0:
        return vertices, faces
    if max(values) < 0:
        return (), ()
    points = {x for x, v in zip(vertices, values, strict=True) if v >= 0}
    edges = [
        sum(1 << j for j, q in enumerate(faces) if not dot(v, q)) for v in vertices
    ]
    for i, j in combinations(range(len(vertices)), 2):
        a, b = values[i], values[j]
        if a * b >= 0 or (edges[i] & edges[j]).bit_count() < 2:
            continue
        z = tuple(
            abs(a) * y + abs(b) * x
            for x, y in zip(vertices[i], vertices[j], strict=True)
        )
        points.add(tuple(v // gcd(*z) for v in z))
    return tuple(sorted(points)), (*faces, h)


@cache
def permit(v):
    P, U, A, Z = v
    return tuple((Z - i * P - j * U - 1) // A for i in range(6) for j in range(10))


@cache
def bound(seq):
    a = [cap(6, d) if d >= 0 else 0 for d in seq]
    return len(capacity([a[j : j + 10] for j in range(0, 60, 10)], True)) - 1


def pieces(protect, supplement=()):
    P, A = map(int, (protect, not protect))
    offers = [
        ((0, 9, 0), (0, 5, 2)),
        ((1, 7, 0), (3, 1, 2)),
        ((1, 4, 2), (3, 1, 2), (3, 4, 0), (4, 2, 0)),
        ((0, 6, 2),),
        ((0, 9, 0), (2 * P, 6, 2 * A)),
        ((0, 9, 0), (3 * P, 4, 3 * A)),
        ((0, 8, 0), (5 * P, 2, 5 * A)),
        ((P, 9, A),),
        ((P, 8, A), (2 * P, 6, 2 * A)),
        ((P + 2, 1, 2 + A), (P + 1, 6, A), (3 * P + 1, 3, 3 * A)),
        *supplement,
    ]
    edges = tuple((v, 0, 0, -1) if v > 0 else (v, 0, 0, 1) for v in (6, -1)) + (
        (0, 10, 0, -1),
        (0, -1, 0, 1),
        (0, 0, 6, -1),
        (0, 0, -1, 1),
    )
    start = tuple(
        (30 // a, 30 // b, 30 // c, 30) for a, b, c in product((1, 6), (1, 10), (1, 6))
    )
    begin = clip(start, edges, (A - P, 0, P - A, 0))
    done = []
    miss = []

    def visit(V, H, t=0):
        if not V:
            return
        z = tuple(map(permit, V))
        upper = tuple(map(max, zip(*z)))
        n = bound(upper)
        if n < 64:
            done.append([n, V])
            return
        while t < len(offers):
            spec = [(*x, -1) for x in offers[t]]
            t += 1
            if any(min(dot(v, h) for v in V) >= 0 for h in spec):
                continue
            for q in spec:
                visit(*clip(V, H, q), t)
            return
        for v in V:
            if bound(permit(v)) >= 64:
                miss.append([v, bound(permit(v))])
                return
        # A cross-section through the admissible diameter changes.
        other = tuple(map(min, zip(*z)))
        for k, (a, b) in enumerate(zip(upper, other, strict=True)):
            if a <= b or a < 0:
                continue
            h = (*divmod(k, 10), a, -1)
            if min(dot(v, h) for v in V) < 0 < max(dot(v, h) for v in V):
                visit(*clip(V, H, h), t)
                visit(*clip(V, H, tuple(-v for v in h)), t)
                return
        miss.append([V, n])

    visit(*begin)
    return done, miss


def run():
    done, miss = pieces(True)
    assert not miss and max(n for n, v in done) < 64
    upper, fail = pieces(False)
    # A revealed residual face. At p=18,u=12,a=17 finite
    # clipping gives the first abstract price of 3 clean, 8 spent.
    prices = []
    for z in range(35, 52):
        seq = permit((18, 12, 17, z + 1))
        M = [cap(6, d) if d >= 0 else 0 for d in seq]
        profile = capacity([M[j : j + 10] for j in range(0, 60, 10)], True)
        prices.append([z, profile])
    return {"low": done, "higher": len(upper), "defects": fail, "local": prices}
