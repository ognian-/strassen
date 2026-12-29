"""The response of two marked residues at every loop budget through eight."""

from itertools import combinations, combinations_with_replacement
from math import gcd
from subprocess import check_output
from tempfile import TemporaryDirectory

from .closing import compile_solver


def equations(values):
    index = {x: i for i, x in enumerate(values)}
    for j, x in enumerate(values):
        for i in range(j + 1):
            if values[i] + x in index:
                yield i, j, index[values[i] + x]


def det(A):
    if not A:
        return 1
    d = 1
    sign = 1
    for i in range(len(A) - 1):
        if not A[i][i]:
            j = next((x for x in range(i + 1, len(A)) if A[x][i]), None)
            if j is None:
                return 0
            A[i], A[j] = A[j], A[i]
            sign *= -1
        for x in range(i + 1, len(A)):
            for y in range(i + 1, len(A)):
                z = A[x][y] * A[i][i] - A[x][i] * A[i][y]
                assert not z % d
                A[x][y] = z // d
        d = A[i][i]
    return sign * A[-1][-1]


def matrix(L, n, skip):
    return [
        [(h == i) + (h == j) - (h == k) for h in range(n) if h != skip] for i, j, k in L
    ]


def certified(W):
    n = len(W)
    assert tuple(sorted(set(W))) == W and W[0] > 0 and gcd(*W) == 1
    for L in combinations(equations(W), n - 1):
        if abs(det(matrix(L, n, 0))) == W[0]:
            return L
    raise AssertionError(W)


def parse(data):
    census = {}
    edges = {}
    for line in data.splitlines():
        t, *A = line.split()
        if t == "size":
            n, visits, k, r = map(int, A)
            census[n - 1] = [visits, k, r]
            edges[n - 1] = {}
        else:
            assert t == "pair"
            a, b, *W = map(int, A)
            assert len(W) == n and gcd(a, b) == 1 and 0 < b < a
            edges[n - 1][a, b] = tuple(W)
    assert all(len(edges[i]) == v[-1] for i, v in census.items())
    return census, edges


def positive(limit):
    frontier = {(1,): (1,)}
    charts = {(1, 1): (1,)}
    scaled = {(1, 1): (1,)}
    for level in range(1, limit + 1):
        success = {}
        for w, order in frontier.items():
            items = {
                s
                for a, b in combinations_with_replacement(w, 2)
                for s in (a + b, b - a)
            }
            items.difference_update(w)
            items.discard(0)
            for x in sorted(items):
                new = (*order, x)
                for k in w:
                    a, b = (x, k) if x > k else (k, x)
                    m = gcd(a, b)
                    if m == 1:
                        charts.setdefault((a, b), new)
                    scaled.setdefault((a // m, b // m), new)
                if level < limit:
                    success.setdefault(tuple(sorted(new)), new)
        frontier = success
    return charts, scaled


def package(raw, cap):
    census, edges = parse(raw)
    assert set(census) == set(range(1, cap + 1))
    straight, scaled = positive(cap)
    paid = {(1, 1): 0}
    out = []
    for h in range(1, cap + 1):
        fresh = {}
        for k, w in sorted(edges[h].items()):
            if k not in paid:
                paid[k] = h
                fresh[k] = w
        assert all(k in paid for k, v in scaled.items() if len(v) <= h + 1)
        missed = [k for k in fresh if len(scaled.get(k, (0,) * (h + 2))) > h + 1]
        tables = {}
        for pair, W in fresh.items():
            assert set(pair) <= set(W)
            if W not in tables:
                tables[W] = certified(W)
        codes = {w: j for j, w in enumerate(tables)}
        out.append(
            {
                "budget": h,
                "search": census[h],
                "counts": [
                    len(paid),
                    sum(len(w) <= h + 1 for w in straight.values()),
                    sum(len(w) <= h + 1 for w in scaled.values()),
                ],
                "exclusive": missed,
                "scaled_first": sorted(k for k, v in scaled.items() if len(v) == h + 1),
                "systems": [[w, t] for w, t in tables.items()],
                "fresh": [
                    [a, b, codes[w], list(straight.get((a, b), ()))]
                    for (a, b), w in fresh.items()
                ],
            }
        )
    return out


def run(times, inputs):
    budget = 8
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_values")
        data = check_output(
            [f, "82000000", *[str(i) for i in range(2, budget + 2)]], text=True
        )
    return package(data, budget)
