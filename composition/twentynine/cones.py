"""Two-error coordinate additions and a uniform clock-face certificate."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..twentyeight import clocks as c
from ..twentyeight import fox as f
from .common import old


def clocks():
    data = c.get("clocks", c.XXV)["compressed"]
    rows = []
    for ids, q, *_ in data["five"]:
        M = max(abs(t) for r in q for t in r)
        a, b, d, e, h, g = q
        delta = c.discrim(e, h, g)[0]
        # With |u|,|v|<=1/K in x=-uy-vz, every coefficient changes
        # by at most 4M/K. Bound the total change of the discriminant.
        K = 1
        while min(map(abs, e)) * K <= 4 * M or delta * K * K <= M * M * (40 * K + 80):
            K *= 2
        assert e[0] * e[1] > 0 and delta > 0
        rows.append([ids, K, int(0 in ids)])
    return dict(
        cones=rows,
        uniform=max(t[1] for t in rows),
        punctures=old("clocks")["summary"]["five"],
    )


def fox():
    bank = f.bank()
    assert len(bank) == 18
    failures = {tuple(x[2:]) for x in old("fox")["failures"]}
    assert failures == {(0, 1), (8, 9)}
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    for i, j in failures:
        collision = f.projections(planes[0], planes[1], (i, j), bank)
        assert any("positive" in t for t in collision["real"])

    # Losing at most two old channels is certified by the previous
    # closed-cone result, conditional on one repair in the bad pairs.
    # At three or four old losses require full linear rank even off cone.
    @cache
    def check(hidden, d):
        rows = [[v[i] % 1009 for i in hidden] for v in bank]
        for gone in combinations(range(18), d):
            basis = {}
            for i, r in enumerate(rows):
                if i in gone:
                    continue
                for j in range(len(r)):
                    v = r[j]
                    if v:
                        if j not in basis:
                            u = pow(v, -1, 1009)
                            basis[j] = [x * u % 1009 for x in r]
                            break
                        r = [(a - v * b) % 1009 for a, b in zip(r, basis[j])]
                if len(basis) == len(hidden):
                    break
            if len(basis) < len(hidden):
                return gone
        return None

    def safe(copies):
        if copies[0] + copies[15] < 3:
            return False
        hidden = tuple(i for i, v in enumerate(copies) if not v)
        if check(hidden, 4) is not None:
            return False
        return all(
            check(tuple(sorted((*hidden, i))), 3) is None
            for i, v in enumerate(copies)
            if v == 1
        )

    results = []
    for order in [
        range(21),
        range(20, -1, -1),
        sorted(range(21), key=lambda j: -sum(bool(r[j]) for r in bank)),
    ]:
        copies = [2] * 21
        for i in order:
            while copies[i]:
                copies[i] -= 1
                if not safe(copies):
                    copies[i] += 1
                    break
        assert safe(copies)
        results.append([sum(copies), copies])
    # Test all remaining three-unit multisets at punctures with three
    # or four old losses on every full same-plane span (diagnostic).
    extensions = []
    for k in range(4):
        rows = bank + [
            [int(t == j) for t in range(21)] for j in [0] * k + [15] * (3 - k)
        ]
        summary = Counter()
        for plane in planes:
            image = []
            for v in plane:
                for i in range(6):
                    q = [
                        v[a - 1] * (b == i + 1) + v[b - 1] * (a == i + 1)
                        if a != b
                        else v[a - 1] * (a == i + 1)
                        for a, b in f.x.f.MONOMIALS
                    ]
                    image.append([f.x.x.dot(w, q) for w in rows])
            for gone in combinations(range(21), 4):
                rank = f.x.old.f.rank(
                    [[x for j, x in enumerate(r) if j not in gone] for r in image], 1009
                )
                summary[rank] += 1
        extensions.append([k, summary])
    return dict(
        lower=3,
        candidates=extensions,
        upper=sorted(results),
        tested=check.cache_info().currsize,
    )


def run(times, inputs):
    return dict(clocks=clocks(), fox=fox())
