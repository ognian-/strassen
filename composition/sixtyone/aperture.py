"""LXI. Exact polygon rays for two unknown circular intervals."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import gcd
from pathlib import Path

ZERO = (0, 0, 0, 0, 0)
ONE = (1, 1, 1, 1, 0)
STEP = (0, 0, 0, 0, 1)
IDLE = (((1, 0, 0, 0, 0), (1, 0, 1, 0, 0)), ((1, 1, 1, 0, 0), ONE))


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2] + u[3] * v[3] + u[4] * v[4]


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y, strict=True))


def prim(x):
    g = gcd(*x)
    return tuple(a // g for a in x) if g > 1 else x


def prism(two=True):
    """Vertex rays, each with a mask of the initial facet incidences."""
    ans = []
    for i, (p, q, r, s) in enumerate(
        [(2, 0, 0, 0), (0, 0, 2, 0)] + ([(1, 1, 0, 0), (0, 0, 1, 1)] if two else [])
    ):
        for f in (0, 1):
            ans.append(((p, q, r, s, f), ((15 ^ (1 << i)) | (16 << f))))
    return ans


def less(poly, x, y):
    """Closed subcells of x <= y and x >= y. Keep full-dimensional cells."""
    line = sub(x, y)
    pos, neg, zero = [], [], []
    for v, b in poly:
        d = dot(v, line)
        if d > 0:
            pos.append((v, b, d))
        elif d < 0:
            neg.append((v, b, -d))
        else:
            zero.append((v, b))
    if not pos:
        yield poly, True
        return
    if not neg:
        yield poly, False
        return
    cut = 1 << max(b.bit_length() for v, b in poly)
    new = [(v, b | cut) for v, b in zero]
    for v, b, d in pos:
        for u, a, e in neg:
            m = a & b
            if any(k & m == m and k != a and k != b for _, k in poly):
                continue
            new.append(
                (prim(tuple(e * i + d * j for i, j in zip(v, u, strict=True))), m | cut)
            )
    yield new + [(v, b) for v, b, d in neg], True
    yield new + [(v, b) for v, b, d in pos], False


def meet(poly, earlier, base):
    """Intersect the active complement with each shifted interval separately."""
    clips = []
    for l, r in earlier:
        for k in (STEP, sub(STEP, ONE)):
            x, y = sub(l, k), sub(r, k)
            for a, b in base:
                clips.append((x, y, a, b))

    def descend(p, i, have):
        while i < len(clips):
            x, y, a, b = clips[i]
            i += 1
            if all(dot(u, sub(y, a)) <= 0 for u, _ in p) or all(
                dot(u, sub(b, x)) <= 0 for u, _ in p
            ):
                continue
            for z, skip in less(p, y, a):
                if skip:
                    yield from descend(z, i, have)
                    continue
                for t, keep in less(z, x, b):
                    if not keep:
                        yield from descend(t, i, have)
                        continue
                    for w, left in less(t, x, a):
                        for h, right in less(w, y, b):
                            yield from descend(
                                h, i, have + [(a if left else x, y if right else b)]
                            )
            return
        yield p, have

    yield from descend(poly, 0, [])


def chambers(m, side, two=True, through=None):
    """A positive gap in L_0 requires positive odd returns on '-', even on '+'."""
    if through is None:
        through = range(1, m + 1)
    base = IDLE if two else IDLE[:1]

    def visitor(poly, intervals, L):
        length = tuple(sum(r[i] - l[i] for l, r in intervals) for i in range(5))
        L = L + [length]
        j = len(L) - 2
        if j in through and j % 2 == (side < 0):
            p = sub(sub(L[-3], L[-2]), sub(L[-2], L[-1]))
            if not any(dot(v, p) > 0 for v, b in poly):
                return
        if j == m:
            yield tuple(L), tuple(v for v, b in poly)
        elif any(dot(v, length) > 0 for v, b in poly):
            for region, kept in meet(poly, intervals, base):
                yield from visitor(region, kept, L)

    yield from visitor(prism(two), base, [ONE])


def reduce_pair(n, p):
    """Match two nonnegative ray spans under equality of their reported traces."""
    init = [(sub((0,) * len(w), w), v + ZERO) for w, v in n] + [
        (w, ZERO + v) for w, v in p
    ]
    rays = []
    for i, (w, v) in enumerate(init):
        eq = (w[0],) + tuple(2 * x + 5 * y for x, y in pairwise(w[1:]))
        rays.append((1 << i, eq + (w[1],) + v))
    while rays and len(rays[0][1]) > 11:
        neg = []
        pos = []
        new = []
        for mask, row in rays:
            if row[0] < 0:
                neg.append((mask, row))
            elif row[0] > 0:
                pos.append((mask, row))
            else:
                new.append((mask, row[1:]))
        for i, x in neg:
            for j, y in pos:
                m = i | j
                if any(k & m == k and k != i and k != j for k, z in rays):
                    continue
                new.append(
                    (
                        m,
                        prim(
                            tuple(
                                y[0] * u - x[0] * v
                                for u, v in zip(x[1:], y[1:], strict=True)
                            )
                        ),
                    )
                )
        rays = new
    return [w for mask, w in rays]


def direct(v, m):
    """Literal endpoint histogram without symbolic clipping. Includes L[-1]."""
    p, q, r, s, a = v
    n = p + q + r + s
    assert min(v) >= 0 and n > 0
    cuts = sorted(
        {n} | {(b - j * a) % n for j in range(m + 1) for b in (0, p, p + r, n - s)}
    )
    lengths = [0] * (m + 1)
    for x, y in pairwise(cuts):
        for j in range(m + 1):
            t = (x + j * a) % n
            if t < p or p + r <= t < n - s:
                break
            lengths[j] += y - x
    return (n, *lengths)


def chart_rays(m, side, two=True, through=None):
    """Check all kept extreme rays and one interior point per chamber."""
    for forms, vs in chambers(m, side, two, through):
        center = tuple(map(sum, zip(*vs, strict=True)))
        for v in (*vs, center):
            assert direct(v, m) == tuple(dot(v, z) for z in forms)
        yield [(tuple(dot(v, z) for z in forms), v) for v in vs]


def mandatory(m, side, two=True):
    return [
        c
        for c in chart_rays(m, side, two)
        if bool(m % 2) != (side < 0) or any(row[-1] for row, v in c)
    ]


def returns(lengths):
    return tuple(
        x - 2 * y + z
        for x, y, z in zip(lengths[:-2], lengths[1:-1], lengths[2:], strict=True)
    )


def traces(lengths):
    return [lengths[0] + 2 * u + 5 * v for u, v in pairwise(lengths[1:])]


def intercepts(readings):
    """Affine forms (slope, intercept) for L_j(x), starting with L[-1]=1."""
    terms = [(Q(0), Q(1)), (Q(1), Q(0))]
    for d in readings:
        a, b = terms[-1]
        terms.append((-2 * a / 5, (Q(d) - 1 - 2 * b) / 5))
    return terms


def decode(readings):
    """A stable extension to arbitrary rounded inputs, using the first seven."""
    lin = intercepts(readings)
    if len(lin) < 9:
        raise ValueError("seven readings required")
    g, h = zip(*lin[:9], strict=True)
    roots = [-b / a for a, b in zip(returns(g)[:6], returns(h)[:6], strict=True)]
    q0 = -(2 * h[-1] - h[-2]) / (2 * g[-1] - g[-2])
    q = min(min(roots[::2]), max(q0, max(roots[1::2])))
    return [a * q + b for a, b in lin[1:]]


def seven():
    census = {}
    for support in ((1, 3, 5), (2, 4, 6), (2, 4), (4, 6)):
        side = -1 if 1 in support else 1
        charts = list(chart_rays(7, side, through=support))
        stats = Counter()
        for c in charts:
            for w, v in c:
                assert side * (2 * w[-1] - w[-2]) >= 0
                ratio = str(Q(w[-1], w[-2])) if w[-2] else "no survivors"
                stats[ratio] += 1
        census["".join(map(str, support))] = {
            "cells": len(charts),
            "ratios_by_vertex_incidence": stats,
            "distinct_rays": sorted({v for c in charts for w, v in c}),
        }
    return census


def contrast():
    """Each sufficient condition has an explicit failed weakening."""
    shifts = [
        (4, 1, 20, 3, 11),
        (4, 1, 14, 9, 11),
        (4, 1, 11, 4, 7),
        (5, 4, 10, 5, 11),
        (1, 1, 7, 3, 1),
    ]
    out = []
    for v in shifts:
        w = direct(v, 7)
        out.append(
            {
                "parameters": v,
                "returns": returns(w),
                "twice_last_minus_previous": 2 * w[-1] - w[-2],
            }
        )
    for n, a, sites in [(19, 1, {0, 1, 4, 9}), (21, 2, {0, 3, 4, 5, 12})]:
        visits = sorted(i for i in range(n) if (a * i) % n in sites)
        spans = [t - u for u, t in pairwise([*visits, n])]
        assert sum(1 for i in sites if (i - 1) % n not in sites) == 3
        out.append(
            {
                "polygon": n,
                "step": a,
                "active": sorted(sites),
                "spans": spans,
                "twice_last_minus_previous": sum(
                    2 * max(h - 8, 0) - max(h - 7, 0) for h in spans
                ),
            }
        )
    return out


def unpack(z):
    return z[1:6], z[6:]


def population(v):
    lengths = direct(v, 12)
    p = returns(lengths)
    assert sum(i * u for i, u in enumerate(p, 1)) == lengths[0]
    assert decode([Q(t, lengths[0]) for t in traces(lengths)]) == [
        Q(l, lengths[0]) for l in lengths[1:]
    ]
    return {
        "parameters": v,
        "avoidance_counts": lengths[1:9],
        "trace_numerators": traces(lengths)[:7],
        "period": lengths[0] // gcd(lengths[0], v[4]),
        "first_returns": {i: x for i, x in enumerate(p, 1) if x},
    }


def example(z, m=6, sharp=False):
    a, b = unpack(z)
    n = sum(a[:4])
    assert n == sum(b[:4]) and b[2] + b[3] - a[2] - a[3] == z[0] > 0
    law = [population(v) for v in (a, b)]
    drift = [r - l for l, r in zip(*(x["trace_numerators"] for x in law), strict=True)]
    if not sharp:
        assert not any(drift[:m]) and drift[m]
    else:
        assert drift == [576 * (-1) ** j for j in range(7)] and Q(z[0], 576) == Q(
            77933, 576
        )
    return {"n": n, "pair": law, "difference": drift, "width_gap": Q(z[0], n)}


def pure(c, side):
    """Restrict to the face with only the three mandatory early return times."""
    return [(w, v) for w, v in c if not any(returns(w)[int(side < 0) :: 2])]


def tail_stats(z):
    # A single finite first return after six would make each mean an integer.
    out = []
    for v in unpack(z):
        u, w = direct(v, 6)[-2:]
        assert u > w
        out.append(7 + Q(w, u - w))
    return tuple(out)


def pure_cases(A, B):
    blocks = []
    for n in A:
        for p in B:
            cut = reduce_pair(pure(n, -1), pure(p, 1))
            if not any(z[0] > 0 for z in cut):
                continue
            assert min(z[0] for z in cut) >= 0
            strict = [tail_stats(z) for z in cut if z[0] > 0]
            flat = [tail_stats(z) for z in cut if z[0] == 0]
            k = int(strict[0][0])
            assert all(k < a < k + 1 and k < b < k + 1 for a, b in strict)
            assert all(k <= a <= k + 1 and k <= b <= k + 1 for a, b in flat)
            blocks.append((tuple(sorted(set(strict))), tuple(sorted(set(flat)))))
    return {"feasible_cell_pairs": len(blocks), "tail_mean_types": sorted(set(blocks))}


def determinant(x, y, z):
    return (
        x[0] * (y[1] * z[2] - y[2] * z[1])
        + x[1] * (y[2] * z[0] - y[0] * z[2])
        + x[2] * (y[0] * z[1] - y[1] * z[0])
    )


def angular(z):
    return sum(z[1:5]), z[5], z[10]


def slope(block):
    """Project to (mass, a, b). A full rank block determines the width gap."""
    for basis in combinations(block, 3):
        coords = list(map(angular, basis))
        d = determinant(*coords)
        if not d:
            continue
        x, y, z = zip(*coords, strict=True)
        q = tuple(r[0] for r in basis)
        mu = tuple(Q(determinant(*r), d) for r in ((q, y, z), (x, q, z), (x, y, q)))
        assert all(
            sum(a * b for a, b in zip(angular(r), mu, strict=True)) == r[0]
            for r in block
        )
        assert any(c % 15625 for c in mu[1:])
        return mu
    return None


def matching(A, B):
    for i, n in enumerate(A):
        for j, p in enumerate(B):
            rays = reduce_pair(n, p)
            if any(z[0] > 0 for z in rays):
                yield i, j, rays


def six():
    left, right = (mandatory(6, s) for s in (-1, 1))
    distinct = set()
    counts = Counter()
    slopes = Counter()
    for i, j, rays in matching(left, right):
        sign = next(1 if z[5] > z[10] else -1 for z in rays if z[0] > 0)
        counts[sign] += 1
        assert all(
            z[0] >= 0 and (z[5] - z[10]) * sign * 15625 >= 546 * z[0] for z in rays
        )
        for z in rays:
            if z[0] > 0:
                distinct.add(z)
        slopes[slope(rays)] += 1
    largest = max(distinct, key=lambda z: Q(z[0], angular(z)[0]))
    closest = min(distinct, key=lambda z: (Q(abs(z[5] - z[10]), z[0]), z))
    assert Q(abs(closest[5] - closest[10]), closest[0]) == Q(546, 15625)
    assert Q(largest[0], angular(largest)[0]) == Q(15625, 134877)
    return {
        "chambers": [len(left), len(right)],
        "matching_pairs_by_angle_order": dict(counts),
        "distinct_positive_rays": len(distinct),
        "max_width": example(largest),
        "closest_steps_per_gap": example(closest),
        "angle_rank_below_three": slopes.pop(None),
        "angle_rank_three": sum(slopes.values()),
        "width_forms": sorted(slopes),
        "support_4_plus_4": pure_cases(left, right),
    }


def run():
    control = {k: [len(mandatory(k, s, False)) for s in (-1, 1)] for k in (2, 3)}
    return {
        "one_component": control,
        "negative_controls": contrast(),
        "two_component_gate": seven(),
        "six": six(),
        "max_return_nine": example(
            (
                15625,
                83343,
                49750,
                225035,
                83599,
                179192,
                86059,
                31409,
                205943,
                118316,
                118284,
            )
        ),
        "nine_labels": example(
            (
                15625,
                40255,
                37500,
                109475,
                2280,
                40575,
                31505,
                30625,
                95683,
                31697,
                31601,
            )
        ),
        "same_angle": example(
            (3125, 7892, 7500, 19065, 536, 8036, 7780, 4487, 14434, 8292, 8036), 5
        ),
        "stability": example(
            (
                77933,
                248206,
                60482,
                232845,
                122564,
                61282,
                191588,
                39167,
                390895,
                42447,
                312433,
            ),
            sharp=True,
        ),
    }


def output(entry):
    parser = argparse.ArgumentParser(description=entry.__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(
        json.dumps(entry(), default=str, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    output(run)
