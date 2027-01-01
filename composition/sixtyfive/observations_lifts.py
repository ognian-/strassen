"""Prescribe the protected failures, then match the remaining ordinary jobs."""

from itertools import combinations as choose

from ..sixty.observations_lifts import match, prices, verify
from ._write import emit


def minimum(k, t, s):
    v = 5 * k * k + 3 * k - 8 * k * t - t * t + t
    return max(0, -((-v) // (2 * s - 2)))


def proof(k, t, s, pins):
    assert set(pins) <= set(range(3 * k, 4 * k)) and len(pins) == k
    h = minimum(k, t, s)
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
        if x >= 8 * k:
            for i in G:
                fixed[((i, 3 * i, x),)] = (3 * ((i + 1) % k) + 2, x)
                jobs.append(((i, 3 * i + 1, x),))
            continue
        for i in G:
            g = ((i, 3 * i, x),)
            if x == pins[i]:
                fixed[g] = (x, n - k + i)
            else:
                jobs.append(g)
        Q = [(i, 3 * i + b, x) for b in (1, 2) for i in G]
        if x >= 4 * k:
            while len(Q) >= s and h:
                jobs.append(tuple(Q[:s]))
                del Q[:s]
                h -= 1
        jobs.extend((q,) for q in Q)
    assert h == 0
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
    assert all([p for p in fail if n - k + i in p] == [(pins[i], n - k + i)] for i in G)
    assert all(
        len({a[0] for a in group}) == len(group) and len(group) in (1, s)
        for group in fixed
    )
    return [k, n, s, pins, minimum(k, t, s), len(fail), check["empty"], records]


def run():
    return [
        proof(k, t, s, [3 * k + i % l for i in range(k)])
        for k, t, s, l in (
            [(4, t, s, 1 if t % 2 else 4) for s in (2, 3, 4) for t in range(4)]
            + [(4, 0, 2, 1), (3, 0, 2, 1), (5, 0, 3, 2)]
        )
    ]


if __name__ == "__main__":
    emit(run)
