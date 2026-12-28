"""Commuting swaps under four readings of exactly the same physical path."""

import json
from collections import Counter
from functools import cache
from pathlib import Path

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftyfive import oddmotion as om
from ._signed import setup


def lattice(rows):
    H = hermite_normal_form(Matrix(rows).T)
    return tuple(tuple(map(int, x)) for x in H.T.tolist())


def trace(m, emission, word, k=0):
    p = list(range(2 * m))
    data = []
    for i in word:
        p[i], p[i + 1] = p[i + 1], p[i]
        t = (i + 1 + k) % (2 * m)
        data.append(emission(om.mask((p + p)[t : t + m])))
    return tuple(data), p


def squares(m, emission, r, word):
    counts = Counter()
    first = {}

    def note(name, prefix, x, y, a, b):
        counts[name] += 1
        if name not in first:
            first[name] = [prefix, x, y, a, b]

    direct = list(word)
    for k in range(len(direct) - 1):
        p = direct[:k]
        x, y = direct[k : k + 2]
        if abs(x - y) <= 1:
            continue
        a, pa = trace(m, emission, p + [x, y])
        b, pb = trace(m, emission, p + [y, x])
        assert pa == pb
        if (
            max(
                sum(z > w for j, w in enumerate(order) for z in order[:j])
                for order in [trace(m, emission, p + [i])[1] for i in (x, y)]
            )
            > r
        ):
            continue
        note("order", p, x, y, a, b)
        distinct = (x - y) % m != 0
        if distinct:
            assert a[-2:] == b[-2:][::-1]
        if a != b:
            note("dated", p, x, y, a, b)
        if not distinct and lattice(a) != lattice(b):
            note("module", p, x, y, a, b)
        if lattice(a[:-2] + a[-1:]) != lattice(b[:-2] + b[-1:]):
            note("lost_penultimate", p, x, y, a, b)
        if lattice(a[:-1]) != lattice(b[:-1]):
            note("lost_last", p, x, y, a, b)
    return dict(counts), first


def fresh():
    m = 9
    costs = om.geometric(m)
    inds = [i for i, (r, w) in enumerate(costs) if r <= 3]
    orbits = [om.sectors(m)[i] for i in inds]

    @cache
    def emission(w):
        return tuple(
            sum(
                s * (-1) ** sum((w >> b) & 1 for a, b in M)
                for M, s in o.items()
                if all((w >> a ^ w >> b) & 1 for a, b in M)
            )
            for o in orbits
        )

    first = []
    for j in inds:
        r, t = costs[j]
        if r == 3:
            _, _, word = om.arrange(t)
            raw, p = trace(m, emission, word)
            assert raw[-1][inds.index(j)] in (-1, 1)
            first.append([j, t, word, raw[-1]])
    assert len(first) >= 2
    marks = [x[0] for x in first[:2]]
    # Every cap-three path has at most one top acquisition by the
    # shortest date. Verify the entire set of ordered length-three prefixes.
    from itertools import product

    count = 0
    census = Counter()
    for word in product(range(2 * m - 1), repeat=3):
        data, p = trace(m, emission, word)
        found = tuple(j for j in marks if any(a[inds.index(j)] for a in data))
        assert len(found) <= 1
        census[found] += 1
    failure = {}
    for k in range(4):
        for prefix in product(range(2 * m - 1), repeat=k):
            _base, p = trace(m, emission, prefix)
            for x in range(m - 1):
                y = x + m
                a, pa = trace(m, emission, (*prefix, x, y))
                b, pb = trace(m, emission, (*prefix, y, x))
                assert pa == pb
                # Project the two acquired lattices. Any separation in
                # this projection certifies separation on the whole lattice.
                if lattice(a) != lattice(b):
                    count += 1
                    if not failure:
                        failure = {
                            "prefix": prefix,
                            "pair": [x, y],
                            "left": a,
                            "right": b,
                            "lattices": [lattice(a), lattice(b)],
                        }
        if failure:
            break
    # Complete positive representatives, with the physical clock starting
    # before the complementary half of the acquired window.
    H = om.offset_map(m)
    physical = []
    for j, t, word, row in first[:2]:
        A = Counter()
        for M, s in om.sectors(m)[j].items():
            for z, c in om.expand(M).items():
                A[z] += s * c
        _, p = trace(m, emission, word)
        h = word[-1] + 1
        start = (h + m) % (2 * m)
        index = {v: (i - start) % (2 * m) for i, v in enumerate(p)}
        beta = sum(
            u * H[tuple(sorted(index[i] for i in range(2 * m) if w >> i & 1))]
            for w, u in A.items()
            if u
        )
        assert beta == row[inds.index(j)] * 4 ** (m - 1) and sum(A.values()) == 0
        physical.append([j, start, sum(v for v in A.values() if v > 0), beta])
    return {
        "columns": inds,
        "births": first,
        "addresses": physical,
        "prefixes": sorted(census.items()),
        "squares_at_first": count,
        "failure": failure,
    }


def run(times, inputs):
    result = []
    menu = json.loads(Path(__file__).with_name("_itinerary.json").read_text())
    for m, r, u, v, parts in menu:
        X = setup(m)[3]
        counts, first = squares(m, X.__getitem__, r, u)
        profiles = []
        coords = [j for j, (c, w) in enumerate(om.geometric(m)) if c <= r]
        for k in range(m):
            data, _p = trace(m, X.__getitem__, u, k)
            H = Matrix([[a[j] for j in coords] for a in data])
            profiles.append(H.rank())
            dual, _ = trace(m, X.__getitem__, u, k + m)
            assert dual == tuple(tuple((-1) ** m * x for x in row) for row in data)
        result.append(
            {"m": m, "r": r, "pairs": counts, "first": first, "shift_ranks": profiles}
        )
    return {"fresh": fresh(), "archive": result}
