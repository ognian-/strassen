"""Prescribe the protected failures, then match the remaining ordinary jobs."""

from itertools import combinations as choose

from ..sixty.observations_lifts import match, prices, verify
from ._write import emit


def minimum(k, t, s):
    v = 5 * k * k + 3 * k - 8 * k * t - t * t + t
    return max(0, -((-v) // (2 * s - 2)))


def proof(k, t, s, pins, g=1):
    assert not t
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
        Q = {(i, 3 * i + b, x) for b in range(3) for i in G}
        p = 0
        for i in G:
            if x == pins[i]:
                v = (i, 3 * i, x)
                fixed[(v,)] = (x, n - k + i)
                Q.remove(v)
        for b in (1, 2, 0):
            if b == 0 and x < 4 * k:
                continue
            for j in range(g):
                if not h or p >= 2 * k // (s - 1):
                    break
                group = tuple((i, 3 * i + b, x) for i in range(s * j, s * (j + 1)))
                assert set(group) <= Q
                Q.difference_update(group)
                jobs.append(group)
                h -= 1
                p += 1
        jobs.extend((q,) for q in sorted(Q))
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
        proof(k, 0, s, [3 * k + i % l for i in range(k)], g)
        for k, s, l, g in [
            (4, 2, 1, 1),
            (4, 2, 4, 1),
            (4, 3, 1, 1),
            (4, 4, 1, 1),
            (5, 2, 1, 1),
            (7, 2, 1, 2),
        ]
    ]


if __name__ == "__main__":
    emit(run)
