"""Finite levels and formal restrictions on consecutive marked shells."""

from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from ..fiftyfive.rayjoins import SITES, SLOPES
from ..liv_pilot.shells import index

AVOID = (0, 2, 4, 2, 4)


def strip(cuts, start=5):
    rows = []
    for r, c in enumerate(cuts, start):
        for i, ((u, v), a) in enumerate(zip(SITES, SLOPES, strict=True)):
            x, y = r * u, r * v
            n = 1 + 4 * r * r + (a + 8 * (i < c)) * r
            assert n == index(x, y) + 8 * (i < c) * r
            assert max(abs(x), abs(y)) == r
            rows.append((r, c, i, n, x * x * y))
    return rows


def digits(x):
    return sum(int(x % q == 0) for q in (5, 25, 125, 625))


def profile(rows, outputs=False):
    """Truncated Newton reduction, valid also on repeated nodes."""
    by_label = {}
    for _, _, _, n, y in rows:
        a = n % 625
        b = y % 625 if outputs else 0
        if by_label.setdefault(a, b) != b:
            return None
    work = {a: (b, 1) for a, b in by_label.items()}
    length = 0
    while work:
        k = min(work, key=lambda i: digits(work[i][1]))
        v, f = work.pop(k)
        mult = 5 ** digits(f)
        if v % mult:
            return None
        if mult == 625:
            return length if all(z[0] == 0 for z in work.values()) else None
        length += 4 - digits(f)
        u = (v // mult) * pow(f // mult, -1, 625 // mult)
        work = {
            i: ((w - u * g) % 625, (g * (i - k)) % 625) for i, (w, g) in work.items()
        }
    return length


def conduct(cuts):
    rows = strip(cuts)
    h = profile(rows)
    exponents = [4 - h + profile(rows[:j] + rows[j + 1 :]) for j in range(len(rows))]
    return [
        h,
        sorted([k, v] for k, v in Counter(exponents).items()),
        [j for j, v in enumerate(exponents) if v < 4],
    ]


def menu(row, mixed):
    r, c, i, _n, y = row
    if i != 2 or y % 625 == 0:
        return 0
    if c >= 3:
        if r % 5 == 4:
            return 1 + (r % 625) // 5
        if r % 5 in [0, 3]:
            return 1 + int(r % 5 == 3)
        return r % 5
    if not r % 5:
        if mixed:
            return 3 + (r % 625) // 5
        return 1 + int((r // 5) % 5 > 2)
    if r % 5 in (1, 4):
        return 1 + int(r % 5 == 4)
    return (126 if mixed else 1) + int(r % 5 == 3)


def classes(cuts, mixed):
    rows = strip(cuts)
    groups = defaultdict(list)
    for row in rows:
        groups[menu(row, mixed)].append(row)
    assert all(profile(g, True) is not None for g in groups.values())
    endpoints = {}
    for row in rows:
        if row[3] % 5 == 2:
            endpoints.setdefault(menu(row, mixed), row)
    assert len(endpoints) == len(groups)
    assert all(
        (u[4] - v[4]) % (5 ** digits(u[3] - v[3]))
        for u, v in combinations(endpoints.values(), 2)
    )
    return [len(groups), min(map(len, groups.values())), max(map(len, groups.values()))]


def germ(c):
    reps = defaultdict(list)
    spatial = defaultdict(list)
    for h in range(5):
        for i, (a, (x, y)) in enumerate(zip(SLOPES, SITES, strict=True)):
            b = a + 8 * (i < c)
            n = (1 + 4 * h * h + b * h) % 5
            g = (n, (8 * h + b) % 5)
            reps[g].append([h, i])
            spatial[x * h % 5, y * h % 5].append(n)
    assert len(reps) == 15
    nodes = Counter(g[0] for g in reps)
    contact = sum(d * (d - 1) // 2 for d in nodes.values())
    conductor = Counter(nodes[n] - 1 for n, _ in reps)
    edges = [v for point, v in spatial.items() if point != (0, 0) and len(v) == 2]
    assert len(edges) == 8
    components = list(range(5))
    for u, v in edges:
        p, q = components[u], components[v]
        components = [p if k == q else k for k in components]
    gain = 1 + 5 - len(set(components))
    return {
        "seam": c,
        "constant_counts": sorted([u, v] for u, v in nodes.items()),
        "label_length": contact,
        "distinct_conductors": sorted([u, v] for u, v in conductor.items()),
        "outer_edges": edges,
        "sum_missing": 14 - gain,
        "intersection_constant": contact + gain,
    }


def run(times, inputs):
    t = perf_counter()
    changed = list(AVOID * 5)
    changed[1] = 0
    levels = [conduct([c] * 25) for c in range(5)] + [
        conduct(AVOID * 5),
        conduct(changed),
    ]
    costs = [classes([c] * 625, False) for c in range(5)]
    costs.append(classes([c for c in range(5) for _ in range(625)], True))
    times["strip"] = perf_counter() - t
    return {
        "twentyfive": levels,
        "classes": costs,
        "formal": [germ(c) for c in range(5)],
    }
