"""Whole-interval feasibility, exclusion and transition checks."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fiftythree._bounds import D, band
from ._parametric import (
    EVENTS,
    Dual,
    active,
    along,
    alpha,
    beta,
    evaluate,
    num,
    other,
    project,
    switch,
    test,
    width,
)


class Refine(Exception):
    pass


@cache
def at(m, n, kind):
    return evaluate(m, n, kind, 55)


def verify(m, kind, low, high, event=None):
    """Cover both sides of each isolated switch conservatively.

    On the tiny event box only the prescribed changing sign is exempt.
    The separate uniqueness and drift checks identify its legal side.
    """
    if high - low > Q(1, 2):
        raise Refine("origin span")
    left = width(m, low, kind)
    right = width(m, high, kind)
    n = band(low, high)
    w = band(min(left[0], right[0]), max(left[1], right[1]))
    V = active(m, Dual(n, 1), Dual(w, 0, 1), kind)
    root = V["root"]
    gaps = {}

    def positive(name, z):
        if z.l <= 0:
            raise Refine(name)
        gaps[name] = min(gaps.get(name, z.l), z.l)

    positive("width", -root.w)
    positive("origin", -root.n)
    assert root.a.l <= 0 <= root.a.h
    # The unique decreasing width curve across this tile stays in w.
    monotone = []

    def side(key, sign):
        h = sign * V[key].a
        if key == event:
            assert h.l <= 0 <= h.h
            return
        if h.l > 0:
            return
        slope = sign * along(V, key)
        if slope.l * slope.h <= 0:
            raise Refine(key)
        j = low if slope.l > 0 else high
        # The appropriate endpoint is inside the branch's legal region.
        assert (sign * at(m, j, kind)[key]).l > 0, (m, j, kind, key)
        monotone.append(key)

    side("endpoint", 1 if kind == "I" else -1)
    side("delta", 1 if kind in "IE" else -1)
    if kind in "JH":
        side("opposite", 1)
    if kind == "I":
        positive("far", w - V["endpoint"].a)
    # Exact active points use incidence and the contact equation.
    x, t, c = [u.a for u in V["T"]]
    xa, ta, ca = [u.a for u in V["A"]]
    xb, tb, cb = [u.a for u in V["B"]]
    U = [(a.a, g.a) for a, g in V["U"]]
    Z, P, R, S, H, J, L = U
    z, p, r, s, _h, _j, l = map(alpha, U)
    q = m + w
    for v in (
        x,
        t - x,
        c - t,
        1 - c,
        xa - xb,
        tb - r,
        s - ta,
        xb,
        z - xa,
        cb - p,
        1 - ca,
        p - s,
        r - z,
        r - l,
    ):
        positive("order", v)
    # Localization in the lens, before knowing the vertices are curved.
    lo, hi = other(p, S), other(z, R)
    for v in (
        lo - z,
        s - hi,
        lo * z - beta(Z),
        p + hi * (p - 1) - beta(P),
        other(num(0), P) - other(r, S),
    ):
        positive("lens", v)
    # Three concave quadratics covering the entire possible middle range.
    for T, W in ((L, P), (R, P), (R, Z)):
        f, b = alpha(T), alpha(W)
        positive("concavity", f * s - b * (f + s) + beta(W))
    positive("left", test(other(r, L), other(r, S), P))
    positive("right", other(s, R) - z)
    # Upper bounds on the two zero-height arcs.
    d = (x + t) / (1 - x * t)
    e = (t + c) / (1 - t * c)

    def ratio(a, b):
        return ((2 * b + 1) / (2 * a + 1)).sqrt()

    positive("first", ratio(q, 0) - d / 3)
    if kind in "IE":
        positive("H", test(x, t, H))
    if (
        kind in "IE"
        and ((1 + x * t) ** 2 - ((1 - x * t) ** 2 + (x + t) ** 2 / 3)).l > 0
    ):
        zero = "ellipse"
    else:
        positive("second", d / 3 - ratio(m + n, 0))
        if kind in "IE":
            positive("J", test(x, t, J))
        zero = "corner"
    positive("low_arc", e / 3 - ratio(num(m), 0))
    positive("low_arc", test(t, c, project(num(m), 0)))
    # All positive b lie below the q=a-b enclosing ellipse.
    positive("R", ratio(q + n, n) - d * (q + 1) / (q - 1))
    # For delta one the maximum on the right is the m,n+w corner.
    positive("upper_shift", e / (1 + 2 / (2 * n + 1)) - ratio(m + n + w, n + w))
    positive("upper_shift", test(t, c, project(m + n + w, n + w)))
    # Lower chord minima over the ten arcs are attained at corners.
    for d0, i, k in product(range(2), repeat=3):
        v = n + k * w
        a = m + i * w + d0 * v
        for b in range(2):
            if (d0, i, k, b) == (0, 0, 1, 1) or (
                kind in "IE" and (d0, i, k, b) == (1, 1, 1, 0)
            ):
                continue
            positive("lower", -test(x, c, project(a, b * v)))
    positive(
        "fails_larger",
        1 - x * c - (x + c) * ratio(num(m), n + w) * (2 * m + 3) / (2 * (n + w) + 1),
    )
    return gaps, monotone, zero


def segments(m):
    lo = Q(15)
    for row in EVENTS[m]:
        kind, b, key, _ = row
        (a, d), _proof = switch(m, *row)
        yield kind, lo, a, None
        yield kind, a, d, key
        yield b, a, d, key
        lo = d
    yield "H", lo, Q(32), None


def tile(m, k, a, b, event=None):
    counts = Counter()
    cuts = Counter()
    worst = Counter()
    guards = {}

    def walk(l, h, depth):
        try:
            gaps, signs, mode = verify(m, k, l, h, event)
        except Refine as e:
            if depth >= 22 or event is not None:
                raise
            reason = str(e)
            cuts[reason] += 1
            q = (l + h) / 2
            walk(l, q, depth + 1)
            walk(q, h, depth + 1)
            return
        counts[mode] += 1
        counts.update(signs)
        worst[depth] += 1
        for key, x in gaps.items():
            guards[key] = min(guards.get(key, x), x)

    walk(a, b, 0)
    return {
        "m": m,
        "kind": k,
        "a": str(a),
        "b": str(b),
        "event": event,
        "leaves": sum(worst.values()),
        "depth": sorted(worst.items()),
        "reasons": dict(cuts),
        "modes": dict(counts),
        "gaps": {key: x * 10**24 // D for key, x in guards.items()},
    }
