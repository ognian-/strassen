"""Paired supports and one-step signed neighbours of the four-row net."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from itertools import combinations

from ..thirtyone.net import check, extra, f, kernel, project
from .common import old, prev


def normalize(g):
    return tuple(sorted((min(a, b), max(a, b), s) for a, b, s in g))


def signs(edges):
    for i, (a, b, s) in enumerate(edges):
        yield normalize([*edges[:i], (a, b, -s), *edges[i + 1 :]])


def pair(v):
    if not v:
        yield ()
    for i in range(1, len(v)):
        if v[0] != v[i]:
            for z in pair(v[1:i] + v[i + 1 :]):
                yield normalize([(v[0], v[i], 1), *z])


def tolerance(bank):
    vals = []
    for i, row in enumerate(old("cones")["examples"]):
        q = row[-1][-1]
        z = sorted(
            ((abs(sum(a * b for a, b in zip(w, q))), j) for j, w in enumerate(bank)),
            reverse=True,
        )
        vals.append((F(z[4][0], z[0][0]), i, [j for x, j in z if x]))
    h, i, s = min(vals)
    return [str(h), i, s]


def audit(edges):
    bank = f.bank() + extra(edges)
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    errors = tolerance(bank)
    hist = Counter()
    left = []
    failure = None
    for cut in combinations(range(len(bank)), 4):
        rows = [r for i, r in enumerate(bank) if i not in cut]
        v = check(rows, 1000003)
        hist[tuple(v)] += 1
        if min(v) < 21:
            for i, j in [(0, 1), (1, 2), (0, 2)]:
                n, q = kernel(rows + [[int(t == k) for t in range(21)] for k in (i, j)])
                if n == 1 and all(
                    a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z
                ):
                    break
            d = sum(bool(z) for z in q or [])
            if (
                n == 1
                and d in (1, 2)
                and v == [21 - (3 - d) ** 2] * 3
                and all(a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z)
            ):
                left.append([cut, v, q, project(q, planes)])
            else:
                failure = [cut, v, n, q]
                break
    return dict(
        rows=edges, hist=sorted(hist.items()), left=left, open=failure, tolerance=errors
    )


def run(times, inputs):
    net = prev("net")
    original = normalize(net["rows"])
    menu = {
        w
        for i in range(21)
        for w in pair(net["mandatory"] + [i])
        if all(
            sum(a in g or b in g for a, b, s in w) >= n
            for g, n, _ in old("repairs")["proofs"]
        )
    }
    neighbors = sorted(menu)
    designs = sorted(set([*signs(original), *neighbors]))
    failure = []
    for i, (a, b, s) in enumerate(original):
        for x, y in [(a, b), (b, a)]:
            for z in range(21):
                if z in (x, y):
                    continue
                q = normalize([*original[:i], (x, z, s), *original[i + 1 :]])
                if q not in menu:
                    failure.append(
                        [
                            i,
                            y,
                            z,
                            next(
                                g
                                for g, n, _ in old("repairs")["proofs"]
                                if sum(c in g or d in g for c, d, _ in q) < n
                            ),
                        ]
                    )
    with ProcessPoolExecutor(7) as pool:
        rows = list(pool.map(audit, designs))
    return dict(supports=sorted(menu), proofs=rows, rejected=failure)
