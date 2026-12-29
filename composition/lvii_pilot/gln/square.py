"""Angular label recovery with the actual arc and mod-30 centring of the spiral."""

from collections import defaultdict
from math import gcd

BANDS = (
    (2048, 2303),
    (3072, 3327),
    (4096, 4351),
    (5120, 5375),
    (5632, 5887),
    (6400, 6655),
)


def lower(t, radius, centre):
    # Odd labels in the LV square parametrization, all four sides.
    return not centre or (t + radius + centre) % 2 == 1


def cell(t):
    return int(t > 0) * 30 + t % 30


def partners(r):
    # Positive t and nonpositive u have equal T exactly at a 45-degree angle.
    for t in range(1, r + 1):
        a, b = divmod(r * (r - t), r + t)
        if b == 0:
            yield -a, t


def normal(r, t, level=3):
    a, b = r, t
    for _ in range(level):
        a, b = a * a - b * b, 2 * a * b
    c = gcd(a, b)
    return a // c, b // c


def parity(r, t):
    x = r * r + t * t
    return ((x & -x).bit_length() - 1) % 2


def direct(r):
    groups = defaultdict(list)
    fourth = set()
    for t in range(1 - r, r + 1):
        groups[normal(r, t)].append(t)
        fourth.add(normal(r, t, 2))
    assert len(fourth) == 2 * r
    pairs = []
    for group in groups.values():
        if len(group) > 1:
            a, b = group
            assert parity(r, a) != parity(r, b)
            pairs.append((a, b))
    assert sorted(pairs) == sorted(partners(r))
    return len(pairs)


def cycles(pairs):
    """First unforced endpoint on each cycle, with fundamental cycle witnesses."""
    tree = defaultdict(list)
    chords = []
    paths = []
    for i, (u, v) in enumerate(pairs):
        a, b = cell(u), cell(v)
        queue = [(a, [])]
        seen = {a}
        for z, path in queue:
            if z == b:
                chords.append(i)
                paths.append([(i, -1), *path])
                break
            for y, j, sign in tree[z]:
                if y not in seen:
                    queue.append((y, [*path, (j, sign)]))
                    seen.add(y)
        else:
            tree[a].append((b, i, 1))
            tree[b].append((a, i, -1))
    for walk in paths:
        values = defaultdict(int)
        for j, s in walk:
            a, b = pairs[j]
            values[a] += s
            values[b] -= s
        assert all(values[u] + values[v] == 0 for u, v in pairs)
        sums = defaultdict(int)
        for t, x in values.items():
            sums[cell(t)] += x
        assert not any(sums.values())
        assert sum(bool(values[pairs[j][0]]) for j in chords) == 1
    return chords, paths


def graph(r, centre, pairs=None):
    if pairs is None:
        pairs = list(partners(r))
    pairs = [(u, v) for u, v in pairs if lower(u, r, centre) and lower(v, r, centre)]
    if centre == 2:
        assert not pairs
    chords, paths = cycles(pairs)
    return {
        "radius": r,
        "centre": centre,
        "pairs": pairs,
        "chords": chords,
        "paths": paths,
    }


def summary(a, b):
    active = []
    for r in range(a, b + 1):
        pairs = list(partners(r))
        active.append(pairs)
    out = {}
    for c in range(3):
        data = [graph(r, c, pairs) for r, pairs in enumerate(active, a)]
        best = max(data, key=lambda d: len(d["chords"]))
        beta = sum(len(d["chords"]) for d in data)
        cells = 60 if c == 0 else 30
        l = sum((2 * r if not c else r) - cells for r in range(a, b + 1))
        out[str(c)] = {
            "pairs": sum(len(d["pairs"]) for d in data),
            "affected": sum(bool(d["chords"]) for d in data),
            "loss": beta,
            "worst": (best["radius"], len(best["chords"])) if beta else None,
            "ranks": {
                "ambient": 4 * l,
                "angular": l - beta,
                "four_sides": 4 * (l - beta),
            },
        }
    return out


def run():
    hits = 0
    for radius in (*range(1, 201), 5670, 5850, 6552, 6600):
        hits += direct(radius)
    return {
        "first": next(graph(r, 0) for r in range(30, 181) if graph(r, 0)["chords"]),
        "later": [graph(5850, 1), graph(6552, 1), graph(6600, 0)],
        "independent_pairs": hits,
        "bands": {str(a): summary(a, b) for a, b in BANDS},
    }
