"""Test full tensor equations on the residual rank-seven components."""

from .common import get
from ..thirtyeight.wires import line
from collections import Counter, defaultdict
from itertools import product
from functools import cache
from math import gcd


def pairings(group, g):
    if not group:
        yield ()
        return
    i, *tail = group
    yield from pairings(tail, g)
    for k, j in enumerate(tail):
        if g[i] == g[j]:
            continue
        for r in pairings(tail[:k] + tail[k + 1 :], g):
            yield ((i, j), *r)


def reduce(a, b, k):
    if not a[k]:
        return a
    v = tuple(x * b[k] - y * a[k] for x, y in zip(a, b))
    d = gcd(*v)
    return tuple(x // d for x in v) if d > 1 else v


@cache
def sparse(rows):
    # A representation of the sum by <=5 nonzero-address rows
    # would force rank at most six including the singleton.
    target = tuple(map(sum, zip(*rows)))

    def search(G, T, budget):
        if not any(T):
            return []
        if not budget:
            return
        j = next(i for i, t in enumerate(T) if t)
        rest = list(G)
        for i, b in G:
            if not b[j]:
                continue
            rest.remove((i, b))
            d = reduce(T, b, j)
            if not any(d):
                return [i]
            if budget > 1:
                fresh = {}
                for k, r in rest:
                    v = reduce(r, b, j)
                    if any(v):
                        fresh.setdefault(line(v), k)
                h = search([(k, r) for r, k in fresh.items()], d, budget - 1)
                if h is not None:
                    return [i, *h]

    return search(list(enumerate(rows, 1)), target, 5)


def shapes(params):
    a, b, c, d = params
    g = {
        y: (a * (y & 1) + b * (y >> 1 & 1), c * (y >> 2 & 1) + d * (y >> 3 & 1))
        for y in range(1, 16)
    }
    bins = defaultdict(list)
    for i, t in g.items():
        assert any(t)
        bins[line(t)].append(i)
    choices = [list(pairings(group, g)) for group in bins.values()]
    stats = Counter()
    examples = {}
    proofs = []
    for match in product(*choices):
        pairs = sum(match, ())
        if len(pairs) < 4:
            stats["span"] += 1
            continue

        def col(i):
            return next(j for j in (0, 1) if g[i][j])

        def basis(x):
            def sign(y):
                return 1 - 2 * ((x & y).bit_count() % 2)

            return tuple(
                sum(sign(y) * v[j] for y, v in g.items()) for j in range(2)
            ) + tuple(sign(i) * g[i][col(i)] + sign(j) * g[j][col(i)] for i, j in pairs)

        forms = tuple(map(basis, range(1, 16)))
        q = sparse(forms)
        status = "open" if q is None else "compressed"
        stats[status] += 1
        proofs.append([pairs, q])
        examples.setdefault(status, [pairs, forms, q])
    return dict(
        lines=sorted(map(len, bins.values())),
        records=proofs,
        counts=stats,
        examples=examples,
    )


def run(times, inputs):
    hist = Counter()
    for A, t in get("wires"):
        for circuit, (a, b, c, d), obs in t:
            for mu, ids, _, n, _, passing in obs:
                if not passing or len(ids) != 1:
                    continue
                assert not circuit and A == [1, 2, 4, 8]
                y = ids[0]
                u, v, w, z = [1 - 2 * ((y & i).bit_count() % 2) for i in A]
                assert [b * u + a * v, d * w + c * z] == mu
                hist[line((b * u, a * v)) + line((d * w, c * z))] += 1
    return [[key, n, shapes(key)] for key, n in sorted(hist.items())]
