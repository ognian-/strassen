"""LXI. All angular incidences admitting six equal reports. Exact calibration price."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import gcd, lcm

from .aperture import angular, determinant, mandatory, matching, output, slope
from .aperture_angles import BASE, ERR, count
from .aperture_moves import coefficients


def cross(u, v, w):
    x, y = u
    return (v[0] - x) * (w[1] - y) - (v[1] - y) * (w[0] - x)


def hull(block):
    points = sorted({(Q(z[5], sum(z[1:5])), Q(z[10], sum(z[1:5]))) for z in block})

    def chain(pts):
        part = []
        for t in pts:
            while len(part) > 1 and cross(*part[-2:], t) <= 0:
                part.pop()
            part.append(t)
        return tuple(part[:-1])

    return chain(points) + chain(points[::-1])


def polygons():
    shapes = {}
    bases = 0
    for i, j, block in matching(mandatory(6, -1), mandatory(6, 1)):
        mu = slope(block)
        if not mu:
            continue
        lower = lcm(
            *[(t * k / 15625).denominator for k, t in zip((2, 1, 1), mu, strict=True)]
        )
        for tri in combinations(block, 3):
            if not any(z[0] > 0 for z in tri):
                continue
            u, v, w = map(angular, tri)
            d = abs(determinant(u, v, w))
            if not d:
                continue
            inv = coefficients(tri)
            g = d
            for line in zip(*tri, strict=True):
                for row, b in zip(inv, (2, 1, 1), strict=True):
                    g = gcd(g, b * sum(k * u for k, u in zip(line, row, strict=True)))
            assert lower == d // g
            bases += 1
        shapes[hull(block)] = (i, j, mu, lower)
    assert len(shapes) == 205
    return shapes, bases


def events(shapes):
    walls = defaultdict(list)
    for polygon, (_, _, mu, den) in shapes.items():
        for forward in (True, False):
            labels = (forward, mu, den)
            vertices = (
                polygon if forward else tuple((y, x) for x, y in reversed(polygon))
            )
            for u, v in pairwise(vertices + vertices[:1]):
                if u[0] == v[0]:
                    continue
                a = (v[1] - u[1]) / (v[0] - u[0])
                b = u[1] - a * u[0]
                d = lcm(a.denominator, b.denominator)
                line = (int(a * d), int(b * d), d)
                l, r = sorted((u[0], v[0]))
                walls[l, r, line].append((labels, 1 if u[0] < v[0] else -1))
    return walls


def at(line, t):
    a, b, c = line
    return Q(a * t.numerator + b * t.denominator, c * t.denominator)


def endpoints(walls):
    ends = {x for u, v, line in walls for x in (u, v)}
    edges = sorted(walls)
    for i, (l, r, (a, b, c)) in enumerate(edges):
        for j in range(i + 1, len(edges)):
            x, y, (p, q, s) = edges[j]
            if x >= r:
                break
            d = a * s - p * c
            if d:
                w = Q(q * c - b * s, d)
                if x < w < r and w < y:
                    ends.add(w)
    return sorted(ends)


def split(sample, n, cost):
    top = n.numerator * BASE
    lo = bisect_right(sample, (top - cost * n.denominator) // n.denominator)
    hi = bisect_right(sample, (top + cost * n.denominator) // n.denominator)
    assert lo == hi
    return lo


def smaller(sample, i, line):
    a, b, c = line
    raw = a * sample[i] + b * BASE
    cost = ERR * (abs(a) + c)
    lo = bisect_right(sample, (raw - cost - 1) // c)
    hi = bisect_right(sample, (raw + cost) // c)
    lo -= int(i < lo)
    hi -= int(i < hi)
    assert lo == hi
    return lo


def slices(walls, sample):
    starts = defaultdict(set)
    stops = defaultdict(set)
    for edge in walls:
        starts[edge[0]].add(edge)
        stops[edge[1]].add(edge)
    live = set()
    for x, y in pairwise(endpoints(walls)):
        live -= stops[x]
        live |= starts[x]
        point = (x + y) / 2
        changes = defaultdict(list)
        for line in live:
            changes[line[-1]].extend(walls[line])
        levels = sorted((at(line, point), line) for line in changes)
        i, j = split(sample, x, ERR), split(sample, y, ERR)
        active = Counter()
        old = None
        low = prior = None
        for h, line in levels:
            if active:
                f = {den for (forward, mu, den) in active if forward}
                b = {den for (forward, mu, den) in active if not forward}
                nf = sum(forward for forward, mu, den in active)
                nb = len(active) - nf
                cls = (tuple(sorted(f)), tuple(sorted(b)), nf, nb)
                area = (y - x) * (h - low)
                assert area > 0
                lowcount = (
                    prior
                    if prior is not None
                    else sum(smaller(sample, u, old) for u in range(i, j))
                )
                highcount = sum(smaller(sample, u, line) for u in range(i, j))
                yield (
                    cls,
                    area,
                    highcount - lowcount,
                    (point, (h + low) / 2),
                    tuple(sorted(active)),
                )
                prior = highcount
            else:
                prior = None
            for label, v in changes[line]:
                active[label] += v
                if not active[label]:
                    del active[label]
            assert all(t > 0 for t in active.values())
            old, low = line, h
        assert not active


def run():
    shapes, bases = polygons()
    sample = count(10**6)
    walls = events(shapes)
    records = defaultdict(lambda: [Q(0), 0])
    cases = []
    for cls, area, n, pt, labels in slices(walls, sample):
        assert n >= 0
        records[cls][0] += area * 4
        records[cls][1] += n
        cases.append((len(labels), n, pt, labels))
    pop = len(sample) * (len(sample) - 1)

    def total(predicate):
        mass = Q(0)
        observed = 0
        for data, (w, c) in records.items():
            if predicate(*data):
                mass += w
                observed += c
        # Exact computation above. Compact outward intervals avoid a huge denominator.
        z = 10**14
        return {"limit_1e14": [mass * z // 1, -((-mass * z) // 1)], "pairs": observed}

    den = Counter(v[-1] for v in shapes.values())
    forward = total(lambda f, b, n, m: bool(f))
    both = total(lambda f, b, n, m: bool(f and b))
    either = total(lambda f, b, n, m: True)
    assert either["pairs"] == 2 * forward["pairs"] - both["pairs"]
    assert sum(records[k][1] for k in records if k[0]) == sum(
        records[k][1] for k in records if k[1]
    )
    return {
        "rays_tested": bases,
        "shapes": len(shapes),
        "chamber_denominators": den,
        "vertical_cells": len(cases),
        "ordered_population": pop,
        "forward": forward,
        "both_orders": both,
        "either": either,
        "gap_forms_forward": {
            t: total(lambda f, b, n, m, t=t: n == t)
            for t in sorted({k[2] for k in records if k[2]})
        },
        "least_forward": {
            t: total(lambda f, b, n, m, t=t: f and f[0] == t) for t in sorted(den)
        },
        "allowed_precision": {
            t: total(lambda f, b, n, m, t=t: any(t % u == 0 for u in f))
            for t in sorted(den)
        },
        "most_forms": max(cases),
    }


if __name__ == "__main__":
    output(run)
