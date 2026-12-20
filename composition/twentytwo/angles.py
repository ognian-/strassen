"""Gamma moments from actual clade uses in the recovered trees."""

import json
from fractions import Fraction
from functools import cache

from ..six.geometry import GammaLaw, rising
from .rotations import extra, jobs

Z = {(0, 1): 1, (1, 2): 1, (0, 2): -1}
W = {(0, 1): 1, (1, 3): 1, (0, 3): -1}


def counts(clades, path):
    wires = {0: {"root"}}
    for x, y, m in path:
        assert m in clades
        # The root and each signed clade sum have their subclade expansions.
        wires[y] = wires[x] | {(x, y, m)} | {v for v in clades if not v & ~m}
    return wires


@cache
def pair(a, b, c):
    law = GammaLaw(a, b, c)
    polys = [law.degree_terms(u, v) for u, v in [(Z, Z), (W, W), (Z, W)]]
    out = []
    for pad in [0, 3, 9]:
        for height in [2, 4, 8]:
            xx, yy, xy = [
                sum(v * rising(law.total + pad + d, 2 * height - 4) for d, v in enumerate(poly, 2))
                for poly in polys
            ]
            val = xy * xy / (xx * yy) if xx and yy else None
            assert val is None or 0 <= val <= 1
            out.append(str(val) if val is not None else None)
    return out


def run(times, inputs):
    r = json.loads((inputs / "rotations.json").read_text())
    samples = []
    groups = {}
    keys = {}
    for i, ((_, p, q, l, s, _), row) in enumerate(
        zip([*jobs(), *extra()], r["records"], strict=True)
    ):
        for k, entry in enumerate(row[-1]):
            if not entry:
                continue
            z, ref, left, right = entry
            v, w = counts(l, left), counts(s, right)

            def cone(h, clades, x):
                return h[x] | set(clades)  # full precomputed root

            cones = [(cone(v, l, x), cone(w, s, x)) for x in [0, p, q, z]]
            a, b, c = tuple(zip(*[(len(x), len(y), len(x & y)) for x, y in cones]))
            key = (a, b, c)
            if key not in keys:
                keys[key] = len(keys)
                equal = (max(a + b),) * 4
                groups[keys[key]] = [
                    *key,
                    pair(a, b, c),
                    pair(a, b, (0,) * 4),
                    pair(equal, equal, (0,) * 4),
                    pair(equal, equal, equal),
                ]
            samples.append([i, k, keys[key], int(set(map(tuple, left)) == set(map(tuple, right)))])

    def describe(col):
        values = [Fraction(x) for x in col if x is not None]
        return [len(col) - len(values), float(sum(values) / len(values)) if values else None]

    tab = []
    for k in range(3):
        s = [groups[j][3:] for i, t, j, x in samples if k == t]
        tab.append(
            [
                len(s),
                sum(x for i, t, j, x in samples if k == t),
                [describe(col) for col in zip(*(sum(row, []) for row in s))],
            ]
        )
    return dict(samples=samples, groups=groups, by_class=tab)
