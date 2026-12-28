"""Surviving gaps, surviving displacements, and one common incoming endpoint."""

from collections import Counter
from itertools import combinations


def profile(n, sites):
    g = [0] * n
    for a, b in zip(sites[-1:] + sites[:-1], sites, strict=True):
        length = (b - a) % n or n
        for j in range(length):
            g[(b - j) % n] = length
    assert min(g) > 0
    q = sum(g)
    return g, [q + n * n - 2 * n * d for d in g]


def residue(sites):
    return sum(2**t * 3**j for j, t in enumerate(reversed(sites))) % 3 ** len(sites)


def trail(n, sites, y):
    v = y
    steps = [v]
    for i in reversed(range(n)):
        v = 2 * v
        if i in sites:
            v, u = divmod(v - 1, 3)
            assert not u
        assert v > 0
        steps.append(v)
    steps.reverse()
    for i, v in enumerate(steps[:-1]):
        assert v % 2 == int(i in sites)
        assert steps[i + 1] == (3 * v + 1) // 2 if v % 2 else steps[i + 1] == v // 2
    return steps


def family(k):
    holes = [1 + 6 * i for i in range(k)]
    n = holes[-1] + 1
    y = next(y for y in range(1, 10) if 2**n * y % 9 == 5)
    common = set()
    out = []
    for i in holes:
        sites = [i - 1, i]
        assert residue(sites) == 5
        g, r = profile(n, sites)
        visible = [t for t in range(n) if t not in holes]
        common.add(tuple((g[t], r[t]) for t in visible))
        stems = [[t, n - g[t] + g[(t + 1) % n]] for t in visible if t in sites]
        assert stems == [[i - 1, 2]]
        out.append([i, trail(n, sites, y), stems])
    assert len(common) == 1
    return {"deleted": holes, "endpoint": y, "candidates": out}


def census(n):
    stats = Counter()
    maxima = [0] * 4
    first = [None] * 4
    for s in range(2, n):
        data = []
        for sites in combinations(range(n), s):
            g, r = profile(n, sites)
            if min(g) == max(g):
                continue
            data.append((sites, tuple(g), tuple(r), residue(sites)))
        for keep in combinations(range(n), n - 4):
            groups = [{} for _ in maxima]
            for t, g, r, z in data:
                G = tuple(g[j] for j in keep)
                R = tuple(r[j] for j in keep)
                for d, key in enumerate((G, (G, z), R, (R, z))):
                    groups[d].setdefault(key, []).append(t)
            for d, lookup in enumerate(groups):
                for block in lookup.values():
                    k = len(block)
                    stats[d, k] += 1
                    if k > maxima[d]:
                        maxima[d] = k
                        first[d] = [keep, block]
    assert all(v <= u for v, u in zip(maxima, [5, 4, 4, 4], strict=True))
    return {
        "n": n,
        "max": maxima,
        "first": first,
        "census": [[*k, v] for k, v in sorted(stats.items())],
    }


def shift(n):
    out = []
    for s in range(2, n):
        data = [profile(n, t) for t in combinations(range(n), s)]
        for paths in combinations(data, 2):
            (a, b), (c, d) = paths
            if a == c or sum(a) == sum(c):
                continue
            cnt = sum(x == y for x, y in zip(b, d, strict=True))
            if cnt:
                assert n - cnt >= 7
                out.append(n - cnt)
    return [n, min(out, default=None)]


def run(times, inputs):
    panel = [census(n) for n in range(5, 10)]
    assert panel[2]["max"][0] == 5
    return {
        "finite": panel,
        "common": [family(i) for i in (2, 3, 4)],
        "loss_for_shift": [shift(n) for n in range(5, 11)],
    }
