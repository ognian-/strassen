"""Prescribe the protected failures, then match the remaining ordinary jobs."""

from itertools import combinations as choose

from ..sixty.observations_lifts import match, prices, verify
from ._write import emit


def minimum(k, t):
    v = 5 * k * k + 3 * k - 8 * k * t - t * t + t
    return max(0, -((-v) // (2 * k - 2)))


def proof(k, t, h):
    n = 9 * k + t
    G = range(k)
    F = range(3 * k, n - k)
    sites = [
        (
            [
                2 if j // 3 == i else -2 if j in F or j < 3 * k and j % 3 == 0 else -4
                for j in range(n)
            ],
            0,
        )
        for i in G
    ]
    links = list(choose(G, 2))
    jobs = []
    fixed = {}
    # A directed four-cycle between each pair leaves no uncharged high pair.
    for i in G:
        for j in G:
            if i == j:
                continue
            for b in (1, 2):
                v = 3 * i + b
                fixed[((i, v, 3 * j),)] = (v, 3 * j + (b if i < j else 3 - b))
    for x in F:
        if x < 3 * k + h:
            jobs.append(tuple((i, 3 * i + 1, x) for i in G))
        for i in G:
            for b in range(3):
                g = ((i, 3 * i + b, x),)
                if x >= 8 * k:
                    if b == 0:
                        fixed[g] = (3 * ((i + 1) % k) + 2, x)
                    if b == 1:
                        jobs.append(g)
                elif b == 0 and x == 3 * k + i:
                    fixed[g] = (3 * i, n - k + i)
                elif b != 1 or x >= 3 * k + h:
                    jobs.append(g)
    domains = {
        g: [tuple(sorted((x, g[0][2]))) for x in F if x != g[0][2]] for g in jobs
    }
    fixed.update(match(domains))
    assert len(fixed) == len(jobs) + 2 * k * (k - 1) + k * t + k
    records = []
    for group, top in fixed.items():
        edges = []
        for i, u, v in group:
            links.append((i, len(sites)))
            edges.append((u, v))
        sites.append(prices(n, top, edges))
        records.append([group, top])
    check = verify(n, sites, links)
    assert check["degrees"][:k] == [2 * n - 3] * k and check["extra"] == 2 * k
    fail = [p for C in check["cells"] for p in C]
    assert all([p for p in fail if n - k + i in p] == [(3 * i, n - k + i)] for i in G)
    return [k, n, h, len(fail), check["empty"], records]


def run():
    return [
        proof(k, t, minimum(k, t))
        for k, t in [(3, 0), (4, 0), (4, 1), (4, 2), (4, 3), (5, 0)]
    ]


if __name__ == "__main__":
    emit(run)
