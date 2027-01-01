"""First common angular law under per-sample displacement. Exact quadratic arithmetic."""

from fractions import Fraction as Q
from functools import cmp_to_key
from math import acos, degrees, sqrt

from ._write import emit


# Vectors in Z[sqrt(3)]^2. All vectors in a shell have squared length 16p.
def sign(a, b):
    if a * b >= 0:
        return (a + b > 0) - (a + b < 0)
    return (1 if a > 0 else -1) * (1 if a * a > 3 * b * b else -1)


def rotate(v):
    a, b, c, d = v
    w = (a - 3 * d, b - c, c + 3 * b, d + a)
    assert all(t % 2 == 0 for t in w)
    return tuple(t // 2 for t in w)


def product(v, w):
    # v * conjugate(w)
    a, b, c, d = v
    e, f, g, h = w
    return (
        a * e + 3 * b * f + c * g + 3 * d * h,
        a * f + b * e + c * h + d * g,
        c * e + 3 * d * f - a * g - 3 * b * h,
        c * f + d * e - a * h - b * g,
    )


def negative(w):
    return tuple(-t for t in w)


def shell(p):
    (a, c), (b, d) = {13: ((12, 8), (14, 2)), 37: ((24, 4), (22, 6))}[p]
    points = []
    for s in (-1, 1):
        points.extend([(a, 0, s * c, 0), (-s * c, 0, a, 0)])
    for s in (-1, 1):
        v = (b, 0, 0, s * d)
        for _ in range(3):
            points.append(v)
            v = rotate(v)
    assert {product(x, x) for x in points} == {(16 * p, 0, 0, 0)}
    return points


def canonical(w):
    if sign(*w[2:]) < 0 or (w[2:] == (0, 0) and sign(*w[:2]) < 0):
        return negative(w)
    return w


def angles(p, q):
    # Projective angles in [0,pi), sorted by exact determinant.
    labels = {}
    for i, x in enumerate(shell(p)):
        for j, y in enumerate(shell(q)):
            w = canonical(product(x, y))
            labels.setdefault(w, [0] * 10)[i] |= 1 << j

    def compare(u, v):
        return sign(*product(u, v)[2:])

    return sorted(labels.items(), key=lambda z: cmp_to_key(compare)(z[0]))


def clip(poly, a, b, c):
    out = []
    for (x, y), (u, v) in zip(poly, poly[1:] + poly[:1]):
        l = a * x + b * y + c
        r = a * u + b * v + c
        if l >= 0:
            out.append((x, y))
        if l * r < 0:
            s = Q(l, l - r)
            out.append((x + (u - x) * s, y + (v - y) * s))
    return out


def masses(m):
    t = (m >> 4).bit_count() * 2
    return 3 * (m & 15).bit_count() - t, t


def fits(graph, mode, *, polygon=False):
    if mode == "pure":
        poly = [(0, 1)]
    elif mode == "change":
        poly = [(0, 0), (0, 1), (1, 1)]
    else:
        poly = [(0, 0), (0, 1), (1, 1), (1, 0)]
    clipped = set()
    seen = [0] * 1024
    for m in range(1, 1024):
        bit = m & -m
        seen[m] = seen[m - bit] | graph[bit.bit_length() - 1]
        a, c = masses(m)
        b, d = masses(seen[m])
        h = (-a, b, d - c)
        if h in clipped:
            continue
        clipped.add(h)
        if any(-a * x + b * y + d - c < 0 for x, y in poly):
            poly = clip(poly, *h)
            if not poly or (mode == "change" and all(x == y for x, y in poly)):
                return None
    if polygon:
        return sorted(set(poly))
    return max(poly, key=lambda pt: pt[1] - pt[0])


def cmp(u, v):
    return sign(u[0] - v[0], u[1] - v[1])


def first(p, q, mode, free):
    ordered = angles(p, q)
    scale = 256 * p * q
    if not free:
        steps = {}
        for w, g in ordered:
            cosine = w[:2] if sign(*w[:2]) >= 0 else negative(w[:2])
            steps.setdefault(cosine, []).append(g)
        graph = [0] * 10
        for c in sorted(steps, key=cmp_to_key(cmp), reverse=True):
            for g in steps[c]:
                graph = [a | b for a, b in zip(graph, g)]
            point = fits(graph, mode)
            if point:
                break
        assert point
        den = sqrt(scale)
        div = 2
    else:
        best = None
        n = len(ordered)
        for i, (l, _) in enumerate(ordered):
            graph = [0] * 10
            for j in range(i, i + n):
                r, g = ordered[j % n]
                width = product(r if j < n else negative(r), l)[:2]
                if best and cmp(width, best) <= 0:
                    break
                graph = [a | b for a, b in zip(graph, g)]
                ok = fits(graph, mode)
                if ok:
                    best, point = width, ok
                    break
        assert best
        c = best
        den = scale
        div = 4
    return {
        "p": p,
        "q": q,
        "test": mode,
        "independent_zeroes": free,
        "weights": list(map(str, point)),
        "cosine": c,
        "degrees": f"{degrees(acos((c[0] + c[1] * sqrt(3)) / den)) / div:.8f}",
    }


def run():
    return [
        first(p, q, mode, free)
        for p, q in [(13, 13), (37, 37), (13, 37)]
        for mode in (("pure", "change") if p == q else ("norm",))
        for free in [False, True]
    ]


if __name__ == "__main__":
    emit(run)
