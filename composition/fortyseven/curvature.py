"""Intrinsic cells, edge transport, and an extrinsic triangulated disk control."""

from collections import Counter
from fractions import Fraction as F
from math import acos, exp, pi, sqrt

from .common import get


def transport(A, B, D):
    # Uniform measures scaled up by |A||B|. A shortest augmenting path
    # can cancel a previous assignment via a negative residual arc.
    n = len(A) + len(B) + 2
    cost = {}
    cap = Counter()

    def link(i, j, u, c):
        cost[i, j] = c
        cost[j, i] = -c
        cap[i, j] = u

    volume = len(A) * len(B)
    for i, x in enumerate(A, 1):
        link(0, i, len(B), 0)
        for j, y in enumerate(B, len(A) + 1):
            link(i, j, volume, D[x, y])
    for j in range(len(A) + 1, n - 1):
        link(j, n - 1, len(A), 0)
    total = 0
    left = volume
    while left:
        dist = [10**6] * n
        dist[0] = 0
        pred = {}
        for _ in range(n):
            change = False
            for (i, j), c in cost.items():
                if cap[i, j] and dist[i] + c < dist[j]:
                    dist[j] = dist[i] + c
                    pred[j] = i
                    change = True
            if not change:
                break
        else:
            raise AssertionError
        j = n - 1
        path = []
        while j:
            path.append((pred[j], j))
            j = pred[j]
        z = min(cap[e] for e in path)
        for i, j in path:
            cap[i, j] -= z
            cap[j, i] += z
        total += z * dist[-1]
        left -= z
    return F(total, volume)


def graph(data):
    label = {v: k for v, k, _ in data["labels"]}
    neighbors = {v: [] for v in label}
    edges = {}
    for v, m in data["cells"]:
        if m.bit_count() == 1:
            neighbors[v].append(v | m)
            neighbors[v | m].append(v)
            edges[v, v | m] = {
                (w, t)
                for w, t in data["cells"]
                if t.bit_count() == 2 and t & m and v & ~t == w
            }
    D = {}
    for x in label:
        Q = [x]
        D[x, x] = 0
        for y in Q:
            for z in neighbors[y]:
                if (x, z) not in D:
                    Q.append(z)
                    D[x, z] = D[x, y] + 1

    def hood(x):
        return sorted([x, *neighbors[x]])

    rows = []
    for e, g in edges.items():
        x, y = e
        parallel = sum(bool(set(e) & set(f)) ^ bool(g & h) for f, h in edges.items())
        k = 2 + len(g) - parallel
        r = 1 - transport(hood(x), hood(y), D)
        rows.append([x, y, k, r, label[x] != label[y]])
    # One explicit length update. Normalization by the common mean
    # cancels from the choice of a shortest incident edge.
    slope = {}
    for x, y, k, r, _ in rows:
        slope[x, y] = slope[y, x] = [F(1), 1 - F(k, 16), 1 - r / 4]
        assert min(slope[x, y]) > 0
    trials = []
    for i in (0, 1, 2, -1, -2):
        wins = 0
        for x, N in neighbors.items():
            y = min(N, key=lambda y: ((1 if i >= 0 else -1) * slope[x, y][abs(i)], y))
            wins += label[x] != label[y]
        trials.append(wins)
    return dict(
        trials=trials,
        possible=sum(
            any(label[y] != label[x] for y in N) for x, N in neighbors.items()
        ),
        edges=[[x, y, k, str(r), t] for x, y, k, r, t in rows],
    )


def disk(cost):
    # Four tangent boundary circles and one interior circle. The radii
    # define a metric, independent of any embedding of the flip graph.
    b = [1 + (v - 34) / 34 for v in cost]

    def defect(r):
        total = 2 * pi
        for x, y in zip(b, b[1:] + b[:1]):
            u, v, w = x + r, y + r, x + y
            assert abs(u - v) < w < u + v
            total -= acos((u * u + v * v - w * w) / (2 * u * v))
        return total

    r = sqrt(2) - 1
    steps = []
    for _ in range(9):
        h = defect(r)
        steps.append([r, h])
        r *= exp(-h / 8)
    return steps


def run(times, inputs):
    rows = get("rdic", inputs)["squares"]
    stars = []
    for _, _, _, _, a, b, c, h in rows:
        costs = [34, a[1], c[1], b[1]]
        steps = disk(costs)
        assert all(abs(q[1]) <= abs(p[1]) + 1e-12 for p, q in zip(steps, steps[1:]))
        stars.append([costs, h, steps[0], steps[-1]])
    assert abs(disk([34] * 4)[0][1]) < 1e-12
    return dict(graphs=list(map(graph, get("morse", inputs))), stars=stars)
