"""Exact winding panels for triangles with one marked vertex at zero."""

import json
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, pairwise
from math import gcd
from pathlib import Path

CERTIFICATES = Path(__file__).with_name("_tripleprobe.json")


def line(a, b):
    """Primitive equation p x + q y = r, with a consistent sign."""
    x, y = a
    u, v = b
    p, q = y - v, u - x
    g = gcd(p, q)
    if p < 0 or (not p and q < 0):
        g = -g
    return p // g, q // g, (p * x + q * y) // g


def supports(triangles):
    return {line(a, b) for z in triangles for a, b in combinations(z, 2) if a != b}


def perturbation(lines):
    k = 1 + max(abs(a) for a, b, t in lines)
    d = 1 + max(abs(a + k * b) for a, b, t in lines)
    return k, d


def samples(triangles, offset):
    """Represent every informative open cell, including narrow slivers.

    Collect cuts only on active segments. Group collinear ones to include
    overlap endpoints. Extra samples between disjoint segments are harmless.
    """
    edges = sorted(
        {
            tuple(sorted((a, b)))
            for z in triangles
            for a, b in combinations(z, 2)
            if a != b
        }
    )
    lines = [line(a, b) for a, b in edges]
    cuts = defaultdict(set)
    for i, ((p, q, r), (a, b)) in enumerate(zip(lines, edges)):
        cuts[lines[i]].update((a + (1,), b + (1,)))
        for j in range(i):
            u, v, w = lines[j]
            d = p * v - q * u
            if d == 0:
                continue
            x, y = r * v - q * w, p * w - r * u
            if d < 0:
                x, y, d = -x, -y, -d
            c, f = edges[j]
            h, s = (0, x) if q else (1, y)
            if not a[h] * d <= s <= b[h] * d:
                continue
            h, s = (0, x) if v else (1, y)
            if not c[h] * d <= s <= f[h] * d:
                continue
            g = gcd(x, y, d)
            point = x // g, y // g, d // g
            cuts[lines[i]].add(point)
            cuts[lines[j]].add(point)
    k, m = offset
    for (_, q, _), points in sorted(cuts.items()):
        axis = 0 if q else 1
        ordered = sorted(points, key=lambda v: Fraction(v[axis], v[2]))
        for (x, y, z), (u, v, w) in pairwise(ordered):
            a, b, d = (x + u) * m, (y + v) * m, (z + w) * m
            yield a + 1, b + k, d
            yield a - 1, b - k, d


def read(z, site):
    """Strict interior signed winding at (x/d, y/d) off the boundary."""
    if not z:
        return 0
    x, y, d = site
    _, (a, b), (c, e) = z
    det = a * e - b * c
    p = a * y - b * x
    q = e * x - c * y
    if 0 < p and 0 < q and p + q < d * det:
        return 1
    if p < 0 and q < 0 and p + q > d * det:
        return -1
    return 0


def minimum_cover(count, columns):
    """Exact set cover with unit costs, bulk sites allowed."""
    whole = (1 << count) - 1
    actions = [set() for _ in range(count)]
    for bit, group in enumerate(actions):
        group.update(c for c in columns if c & (1 << bit))
    assert all(actions)

    @cache
    def solve(pending):
        if not pending:
            return 0
        # Branch on a required pair with few options. Equal or dominated
        # actions on the remaining pairs need only one representative.
        pivot = min(
            (i for i in range(count) if (pending >> i) & 1),
            key=lambda i: len(actions[i]),
        )
        best = count
        seen = []
        for residual in sorted(
            {pending & ~c for c in actions[pivot]}, key=int.bit_count
        ):
            if any(r & residual == r for r in seen):
                continue
            seen.append(residual)
            best = min(best, 1 + solve(residual))
        return best

    return solve(whole)


def signatures(pairs, offset):
    """Enumerate all nonempty cuts of the specified pairs by a single point."""
    triangles = sorted({z for pair in pairs for z in pair if z})
    columns = set()
    for site in samples(triangles, offset):
        answer = {z: read(z, site) for z in triangles}
        answer[()] = 0
        mask = sum(1 << j for j, (u, v) in enumerate(pairs) if answer[u] != answer[v])
        if mask:
            columns.add(mask)
    return columns


def verify(mode, key, rows, obligations, lines):
    """Verify both designs and exact lower bounds without the discovery MILP."""
    if not obligations:
        return {"sites": [0, 0], "required_pairs": 0}
    witness = json.loads(CERTIFICATES.read_text())[mode][key]
    sizes = []
    for multiplicity, tag in enumerate(("normal", "spare"), start=1):
        panel = witness[tag]
        for x, y, d in panel:
            assert d > 0 and all(p * x + q * y != r * d for p, q, r in lines)
        assert all(
            sum(read(u, s) != read(v, s) for s in panel) >= multiplicity
            for u, v in obligations
        )
        sizes.append(len(panel))

    def pair(a, b, h, c):
        assert a <= b < h <= c
        u, v = (rows[t] for t in ((a, b, c), (a, h, c)))
        assert u.public == v.public and getattr(u, key) == getattr(v, key)
        assert u.field != v.field
        return u.field, v.field

    # A weighted packing may certify two-hit optimality even if it is too
    # weak for one hit. For those cases verify a smaller integer obstruction.
    off = perturbation(lines)
    pairs = [pair(*r[:-1]) for r in witness["weights"]]
    weights = [r[-1] for r in witness["weights"]]
    assert all(t > 0 for t in weights)
    columns = signatures(pairs, off)
    capacity = max(
        sum(v for i, v in enumerate(weights) if (s >> i) & 1) for s in columns
    )
    weight = sum(weights)
    assert (sizes[1] - 1) * capacity < 2 * weight <= sizes[1] * capacity
    bound = {"weight": weight, "capacity": capacity, "weighted_pairs": len(pairs)}
    if "core" in witness:
        pairs = [pair(*r) for r in witness["core"]]
        columns = signatures(pairs, off)
        assert minimum_cover(len(pairs), columns) == sizes[0]
        bound.update(integer_pairs=len(pairs), integer_cuts=len(columns))
    else:
        assert (sizes[0] - 1) * capacity < weight <= sizes[0] * capacity
    return {"sites": sizes, "required_pairs": len(obligations), "bounds": bound}
