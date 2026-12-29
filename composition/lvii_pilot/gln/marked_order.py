"""The complete joint order on the 24 crossed parameters, in two independent ways.

A Weyl action on a group element must be carried out before reducing the angular
representatives. All characters are true root-lattice weights.
"""

from collections import Counter
from functools import cache
from itertools import product

from . import integral as i
from . import parity as p
from . import selectors as s
from . import triality as t

RADII = (2, 4, 6, 8)
SIGNS = ((0, 0, 0, 0), (0, 0, 1, 1), (1, 0, 1, 0), (1, 0, 0, 1))


def first(x):
    return -x[1], x[0], x[3], -x[2]


def w(x):
    return -x[1], x[0], -x[3], x[2]


def act(g, x):
    perm, a = g
    return tuple(x[j] * v for j, v in zip(perm, a, strict=True))


def inverse(k, e, x):
    a = t.orbit(x)[-k]
    return (*a[:3], a[3] * (-1) ** e)


def frame(k, e):
    y = p.rep(k, e, first(inverse(k, e, RADII)))
    for a in i.SLOTS:
        g = a, (1, 1, 1, 1)
        if w(act(g, RADII)) == act(g, y):
            return g
    raise AssertionError


@cache
def central():
    ops = [g for g in product(i.SLOTS, i.SIGNS) if w(act(g, RADII)) == act(g, w(RADII))]
    assert len(ops) == 16
    return ops


def normalized():
    """Simultaneously move the two torus elements into the slice with fixed R."""
    frames = {(k, e): frame(k, e) for k, e in product(range(3), range(2))}
    for (k, e), g in frames.items():
        for j in range(4):
            x = tuple(2 * int(j == h) for h in range(4))
            assert inverse(k, e, p.rep(k, e, x)) == x
            assert act(g, p.rep(k, e, first(x))) == w(act(g, p.rep(k, e, x)))
    out = []
    for k, r, e in s.POINTS:
        g = frames[k, e]
        x, y, b = [act(g, p.rep(k, e, a)) for a in (p.V, p.W, p.B[r])]
        assert w(x) == y
        assert all(t % 4 == 0 for t in b)
        assert all(
            len({(q - r) % 8 for q, r in zip(act(h, b), b, strict=True)}) == 1
            for h in central()
        )
        if k == 0:
            assert x == (2, 0, 2, 2 * (-1) ** e)
        out.append((x, b))
    return out


def evaluate(orbit, inputs):
    # Simultaneous half-turn negates all weights. Imaginary terms vanish in pairs.
    return tuple(
        sum((1, 0, -1, 0)[(i.dot(a, x) + i.dot(d, b)) % 4] for a, d in orbit)
        for x, b in inputs
    )


def orbit(a, d):
    return {(act(g, a), act(g, d)) for g in central()}


def full(inputs):
    values = [(0, 0)]
    for x, y in product(range(5), range(2)):
        if x or y:
            values.extend([(x, y), (-x, -y)])
    assert len(values) == 19
    cache = {}
    counts = Counter()
    for z in product(values, repeat=4):
        a, b = zip(*z, strict=True)
        if sum(a) % 2 or sum(b) % 2:
            continue
        key = i.key(a), tuple(t % 2 for t in b)
        if key not in cache:
            cache[key] = evaluate([(act(g, a), act(g, b)) for g in central()], inputs)
        # Stabilizer in the actual weight orbit, before any reduction.
        h = 16 // len(orbit(a, b))
        assert all(v % h == 0 for v in cache[key])
        counts[tuple(v // h for v in cache[key])] += 1
    assert sum(counts.values()) == 32601 and len(counts) == 78
    return counts


def formulas(inputs):
    """Three small weight templates. Transport their entire tables by triality."""
    short = []
    data = []
    for j, a in enumerate([(0, 0, 0, 2), (0, 2, 2, 2), (0, 2, 1, 3)]):
        for d in SIGNS[: 2 if j == 0 else 4]:
            ans = evaluate(orbit(a, d), inputs)
            ref = []
            for (k, r, e), (_, b) in zip(s.POINTS, inputs, strict=True):
                x = (-4, 8, 8 * (-1) ** e)[j]
                ref.append(
                    int(k == 0)
                    * x
                    * (-1) ** (sum(m * n for m, n in zip(d, b, strict=True)) // 4)
                )
            assert ans == tuple(ref)
            data.append([a, d, ans])
            for i0 in range(3):
                short.append(ans[8 * i0 :] + ans[: 8 * i0])
    return s.basis([s.ONE, *short]), data


def run():
    points = normalized()
    H, data = formulas(points)
    counts = full(points)
    assert H == s.basis(counts)
    rec = s.profile(H)
    assert rec["smith"] == [1, 4, 4] + [8] * 3 + [16] * 6 + [32] * 9 + [64] * 3
    assert rec["index"] == 2**100 and rec["prices"] == [64] * 24
    return {
        "normalized": points,
        "signed_group": central(),
        "point_order": s.POINTS,
        "reading": rec,
        "templates": data,
        "full": sorted(counts.items()),
        "basis": s.rows(H),
    }
