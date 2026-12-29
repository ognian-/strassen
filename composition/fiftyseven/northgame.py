"""Literal service after removal of north at six and one delayed seam."""

from fractions import Fraction as Q
from functools import reduce
from itertools import product
from operator import or_

from ..fiftyfive.contingent import difference
from ..fiftysix.raystrip import profile, strip
from ..fiftysix.returnface import minimal, probes
from ..fortyseven.common import past

NORTH = 6


def side(F, i, x):
    b = 1 << i
    K = {v & ~b for v in F if x or not v & b}
    return tuple(sorted(v for v in K if not any(z != v and z & v == z for z in K)))


def prices(F):
    d, s, wd, wm = probes(F)
    q = Q(s, 1 << reduce(or_, F, 0).bit_count())
    return d, q, wd, wm


def first(F, i):
    a, b = (prices(side(F, i, x)) for x in (False, True))
    return [1 + max(a[0], b[0]), 1 + (a[1] + b[1]) / 2]


def solve(cuts, old):
    points = strip(cuts)
    assert [r[3] for r in points] == old["labels"]
    F = tuple(old["triggers"])
    original = [int(any(t & k == k for k in F)) for t in range(1024)]
    for t, b in enumerate(original):
        add = [r for i, r in enumerate(points) if t >> i & 1]
        assert int(profile(add, True) is None) == b
    answers = []
    for removed in (False, True):
        T = side(F, NORTH, False) if removed else F
        V = (
            original
            if not removed
            else [original[i & ~(1 << NORTH)] for i in range(1024)]
        )
        assert T == minimal(V)
        k = reduce(or_, T, 0)
        terms = difference(V)
        degree = max(i.bit_count() for i, v in enumerate(terms) if v)
        d, s, x, y = prices(T)
        assert degree <= d <= k.bit_count()
        if not removed:
            assert list(probes(F)) == old["depth"]
        choices = {i: first(T, i) for i in range(10) if not removed or i != NORTH}
        answers.append(
            {
                "cuts": cuts,
                "triggers": T,
                "support": k,
                "degree": degree,
                "top": terms[k],
                "price": [d, str(s), x, y],
                "roots": choices,
            }
        )
    residual = [
        i
        for i in range(1024)
        if not i >> NORTH & 1 and original[i] != original[i | 1 << NORTH]
    ]
    return answers, [len(residual), min(residual, default=None)]


def common(records):
    a = len(records)
    trees = {}
    for i in records[0]["roots"]:
        K = [v["roots"][i] for v in records]
        prices = [s for _, s in K]
        losses = [v - Q(q["price"][1]) for q, v in zip(records, prices, strict=True)]
        trees[i] = [
            max(t[0] for t in K),
            max(prices),
            sum(prices) / a,
            max(losses),
            sum(bool(d) for d in losses),
        ]
    best = []
    for k in range(5):
        minimum = min(v[k] for v in trees.values())
        best.append([str(minimum), [i for i, v in trees.items() if v[k] == minimum]])
    prior = [
        max(q["price"][0] for q in records),
        max(Q(q["price"][1]) for q in records),
        sum(Q(q["price"][1]) for q in records) / a,
    ]
    return {
        "disclosed": list(map(str, prior)),
        "best": best,
        "first": {i: list(map(str, z)) for i, z in trees.items()},
    }


def run(times, inputs):
    old = past(56, "returnface")["ten"]
    grid = [
        solve(cuts, row)
        for cuts, row in zip(product(range(5), repeat=2), old, strict=True)
    ]
    games = {}
    for i in (0, 1):
        U = [q[i] for q, _ in grid]
        views = [common(U)] + [common(U[j : j + 5]) for j in range(0, 25, 5)]
        for row in U:
            for v in row["roots"].values():
                v[1] = str(v[1])
        games[i] = {"rows": U, "unknown": views}
    probes.cache_clear()
    return {"games": games, "unread": [v for _, v in grid]}
