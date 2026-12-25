"""One price sweep over all purchases by the arrangement of absolute readings."""

from collections import Counter
from itertools import combinations, product

from gmpy2 import mpq

from ._fox import bank, dot, primitive, tops


def sub(x, y):
    return x[0] - y[0], x[1] - y[1], x[2] - y[2]


def cross(x, y):
    a, b, c = x
    d, e, f = y
    return (b * f - c * e, c * d - a * f, a * e - b * d)


def orient(u):
    return u if u[0] >= 0 else (-u[0], -u[1], -u[2])


def cuts(K):
    signed = [(tuple(-x for x in f), f) for f in K]
    for i, j, k in combinations(range(len(K)), 3):
        a = K[i]
        for b, c in product(signed[j], signed[k]):
            yield orient(cross(sub(a, b), sub(a, c))), a


def vertices(K):
    # Every square corner or vertex of the common maximum, and every
    # crossing of two readings on any edge of that complex.
    edge = set()
    points = set()
    for i, s, f, P in tops():
        assert i < 0
        points.update(P)
        for j, u in enumerate(P):
            edge.add(tuple(sorted((P[j - 1], u))))
    for u, f in product(sorted(points), K):
        yield u, f
    for a, b in combinations(K, 2):
        for h in (sub(a, b), tuple(x + y for x, y in zip(a, b))):
            for u, v in sorted(edge):
                x, y = dot(h, u), dot(h, v)
                if x * y < 0:
                    yield tuple(abs(y) * s + abs(x) * t for s, t in zip(u, v)), a
    yield from cuts(K)


def spectrum():
    K, A, B = bank()
    C = Counter()
    best = {}
    D = [t for i, s, t, P in tops()]
    for u, f in vertices(K + A):
        w, x, y = u
        C["raw"] += 1
        if w <= 0 or not (0 <= x <= w and 0 <= y <= w):
            continue
        C["box"] += 1
        cost = abs(dot(f, u))
        b = 0
        for g in K:
            b += int(abs(dot(g, u)) > cost)
            if b == 5:
                break
        if b == 5:
            continue
        C["exposed"] += 1
        M = sum(1 << j for j, g in enumerate(A) if abs(dot(g, u)) > cost)
        if M.bit_count() >= 36 - 7 + 7 - b:
            continue
        C["optional"] += 1
        den = max(dot(g, u) for g in D)
        price = mpq(cost, den)
        key = b, M
        if key not in best or best[key][0] > price:
            best[key] = (price, primitive(u))
    rows = {}
    for (b, M), (p, u) in best.items():
        small = {}
        for i, S in enumerate(B):
            if (M & S).bit_count() >= 5 - b:
                continue
            val = M & S
            if any(not q & ~val for q in small):
                continue
            small = {k: v for k, v in small.items() if k & ~val}
            small[val] = i
        for val, i in small.items():
            bucket = (M & ~val, 7 - b - val.bit_count())
            if bucket not in rows or rows[bucket][0] > p:
                rows[bucket] = (p, u, i, b, M)
    C["signatures"] = len(best)
    C["distinct"] = len(rows)
    out = []
    for p, r, M, u, i, b, h in sorted(
        (p, -r, M, u, i, b, h) for (M, r), (p, u, i, b, h) in rows.items()
    ):
        r = -r
        if any(s - (m & ~M).bit_count() >= r for _, m, s, *_ in out):
            continue
        out.append((p, M, r, u, i, b, h))
    C["kept"] = len(out)
    return C, out
