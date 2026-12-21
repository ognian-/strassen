"""Homogeneous recursion, compressed signed readings and degree-four transport."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import factorial, prod

from ..pascal_routes import (
    CENTRE,
    contract,
    gadget_triangles,
    rising,
    work2_loops,
)


def sites(n, k):
    if k == 1:
        yield (n,)
        return
    for i in range(n + 1):
        for y in sites(n - i, k - 1):
            yield (i, *y)


def integral(shapes, n):
    k = len(shapes)

    def moment(v):
        return F(
            prod(rising(a, x) for a, x in zip(shapes, v, strict=True)),
            rising(sum(shapes), sum(v)),
        )

    def obs(v):
        # Distinguish labels even on symmetric contents.
        return sum((-1) ** i * (i + 1) * x * x for i, x in enumerate(v))

    def nexts(v):
        return [v[:i] + (v[i] + 1,) + v[i + 1 :] for i in range(k)]

    @cache
    def blend(v):
        if sum(v) == n:
            return moment(v) * obs(v), moment(v)
        raw, den = zip(*(blend(u) for u in nexts(v)), strict=True)
        return sum(raw) / k, sum(den) / k

    @cache
    def predict(v):
        if sum(v) == n:
            return obs(v)
        r = sum(shapes) + sum(v)
        return sum((shapes[j] + v[j]) * predict(w) for j, w in enumerate(nexts(v))) / r

    root = (0,) * k
    raw, den = blend(root)
    assert den == F(1, k**n)
    direct = sum(
        F(factorial(n), prod(map(factorial, v))) * moment(v) * obs(v)
        for v in sites(n, k)
    )
    assert raw / den == direct == predict(root)
    return [k, n, blend.cache_info().currsize, str(direct), str(den)]


def path(loop, k, half=True, content=()):
    scale = 2 if half else 1
    mass = tuple(1 + scale * (content[i] if content else 0) for i in range(k))
    s = sum(mass)
    # Exact integer coordinates, in units of 1/((s+scale)(s+2scale)).
    points = []
    for i, j in zip(loop, loop[1:] + loop[:1], strict=True):
        for letters in ((i,), (i, j)):
            points.append(
                tuple(
                    (a + scale * letters.count(h)) * (s + (3 - len(letters)) * scale)
                    for h, a in enumerate(mass)
                )
            )
    return points, s, scale


def area(points, i, j):
    return F(
        sum(
            x[i] * y[j] - x[j] * y[i]
            for x, y in zip(points, points[1:] + points[:1], strict=True)
        ),
        2,
    )


def steps(points):
    return [
        tuple(y - x for x, y in zip(u, v, strict=True))
        for u, v in zip(points, points[1:] + points[:1], strict=True)
    ]


def signature(edges, word):
    # Coefficient in a product of truncated tensor exponentials, scaled by d!.
    from math import comb

    out = [1] + [0] * len(word)
    for edge in edges:
        for j in reversed(range(1, len(out))):
            term = 1
            for i in reversed(range(j)):
                term *= edge[word[i]]
                out[j] += comb(j, i) * out[i] * term
    return out[-1]


def bracket(x, y):
    def back(g):
        return [tuple(-a for a in v) for v in reversed(g)]

    return [x, y, back(x), back(y)]


def run(times, inputs):
    net = [
        integral(shapes, n)
        for shapes in [(F(1, 2),) * 3, (F(1, 2), F(2), F(3, 2), F(1))]
        for n in (2, 4, 8, 16)
    ]
    records = []
    loops = work2_loops()
    for contracted in (False, True):
        k = 29 if contracted else 41
        root = 0 if contracted else CENTRE
        items = [(root, *contract(t)[1:3]) if contracted else t for t in loops.values()]
        private = [(15 + i, root) for i in range(14)]
        for bg in ((), tuple(j % 4 for j in range(k))):
            polys = []
            for loop in items:
                q, s, h = path(loop, k, content=bg)
                polys.append(q)
            unit = h * h * (s + h) * (s + 2 * h)
            matrix = [[area(p, i, j) for i, j in private] for p in polys]
            assert all(
                x == unit * (a == b)
                for a, row in enumerate(matrix)
                for b, x in enumerate(row)
            )
            # All loops are based by translating the start to zero.
            edges = list(map(steps, polys))
            records4 = []
            for i, j in combinations(range(14), 2):
                arcs = bracket(edges[i], edges[j])
                e = sum(arcs, [])
                word = private[i] + private[j]
                assert all(signature(e, word[:d]) == 0 for d in (1, 2, 3))
                assert signature(e, word) == 24 * unit**2
                assert signature(e, private[j] + private[i]) == -24 * unit**2
                for d in range(4):
                    miss = sum(arcs[:d] + arcs[d + 1 :], [])
                    assert any(signature(miss, c) for c in [private[i], private[j]])
                records4.append([i, j, signature(e, word)])
            records.append(dict(k=k, total=s, unit=unit, brackets=records4))
    gadgets = []
    for t in gadget_triangles():
        p, s, h = path(t.vertices, 4)
        i, j = t.vertices[:2]
        u = h * h * (s + h) * (s + 2 * h)
        assert area(p, i, j) == u and area(p[::-1], i, j) == -u
        gadgets.append([t.recipe, t.output, t.vertices, [i, j], len(p), u])
    assert len(gadgets) == 14
    return dict(net=net, loops=records, gadgets=gadgets)
