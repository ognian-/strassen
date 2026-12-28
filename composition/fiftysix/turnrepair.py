"""LVI. Weighted distant-turn certificate without a colouring ansatz."""

from collections import Counter
from itertools import product

from ..fiftyfive.distant import STRIP, differences, pos
from ..fiftyfive.turnchart import TABLES, chart, shell, uniform
from ..fiftyfour._cornercert import place
from ..fiftyfour._ringgraph import physical
from ..liv_pilot.shells import index

PROFILES = {
    3: (
        -9,
        280,
        [
            56,
            72,
            108,
            180,
            232,
            336,
            241,
            241,
            237,
            228,
            264,
            277,
            840,
            892,
            872,
            784,
            572,
            380,
            156,
            48,
            12,
        ],
    ),
    4: (
        -8,
        5,
        [2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 5, 15, 19, 21, 23, 22, 19, 16, 13, 8, 4, 2],
    ),
}


def windows(r, L, W):
    n = len(W)
    b = max(-L, L + n - 1)
    E = set(differences(r, b))
    Z = [(d, h) for h in range(r + 1) for d in range(L, L + n)]
    graph = [
        sum(
            1 << j
            for j, (b, y) in enumerate(Z)
            if (a, b, y - x) in E or (b, a, x - y) in E
        )
        for a, x in Z
    ]
    edges = []
    ids = {}
    top = (1 << (r * n)) - 1

    def visit(free, m=0, cost=0):
        a, b = m & top, m >> n
        x = ids.setdefault(a, len(ids))
        y = ids.setdefault(b, len(ids))
        edges.append((x, y, cost))
        while free:
            bit = free & -free
            free ^= bit
            j = bit.bit_length() - 1
            visit(free & ~graph[j], m | bit, cost + (W[j] if j < n else 0))

    visit((1 << len(Z)) - 1)
    return edges, len(ids), Z, graph


def inequalities(edges, size, cap):
    p = [0] * size
    rounds = 0
    for _ in range(size):
        changed = 0
        for a, b, w in edges:
            if w + p[a] - cap > p[b]:
                p[b] = w + p[a] - cap
                changed += 1
        if not changed:
            break
        rounds += 1
    assert all(w + p[a] <= cap + p[b] for a, b, w in edges)
    return rounds, p


def charts(Z, G, r):
    n = len(Z)
    data = []
    for j in range(4):
        pts = []
        for d, h in Z:
            a, b = place(*pos(d, h), 5 * r, j == 3)
            pts.append(((a, b), (-b, a), (-a, -b), (a, b))[j])
        _, A = physical(pts, r)
        assert A == G and len(pts) == n
        data.append(sum(x.bit_count() for x in A) // 2)
    return data


def pinned(r):
    # Failures retaining the actual LV phases, even on one added diagonal.
    m = {3: 25, 4: 39}[r]
    d = -r - 2 if r == 3 else 3 * r
    used = {}
    for i, j, t in differences(r, 4 * r):
        if i == d:
            a, b = j, t
        elif j == d:
            a, b = i, -t
        else:
            continue
        if -r - 1 <= a < 3 * r:
            used.setdefault((STRIP[r][a + r + 1] + b) % m, (a, b))
    assert len(used) == m
    return [d, [used[i] for i in range(m)]]


def collisions(r, H):
    # Single-name gluing control at the original LV patch and all overlaps.
    end = max(H, 4 * r + 2)
    n = 2 * r * r + 2 * r + 3
    labels = Counter()
    clipped = 0
    raw = 0
    for x, y in product(range(-end, end + 1), repeat=2):
        a = index(x, y)
        row = [(x + u, y + v) for u, v in shell(r) if index(x + u, y + v) > a]
        codes = [chart(r, *z) for z in row]
        assert len(set(codes)) == len(row) == len({uniform(r, *z) for z in row})
        labels.update(codes)
        clipped += len(row) - len({t % n for t in codes})
        raw += len(row) - len({chart(r, *z, patch=False) for z in row})
    return [H, len(labels), raw, clipped]


def run(times, inputs):
    result = []
    for r, (L, k, W) in PROFILES.items():
        edges, size, Z, G = windows(r, L, W)
        t, p = inequalities(edges, size, k)
        obs = charts(Z, G, r)
        previous = 25 if r == 3 else 39
        height = previous * max(p) // (sum(W) - previous * k) + 1
        assert height * sum(W) > previous * (height * k + max(p))
        result.append(
            {
                "jump": r,
                "profile": [L, k, W],
                "value": [sum(W), k],
                "witness": [height, height + 5 * r - 1, height + 5 * r],
                "graph": [size, len(edges), t, max(p)],
                "levels": sorted(Counter(p).items()),
                "charts": obs,
                "pinned": pinned(r),
                "patch": collisions(r, TABLES[r][0]),
            }
        )
    return {"turns": result}
