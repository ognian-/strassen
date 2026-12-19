"""Exact direction records via coloop compression and maximum weight ideals."""

from collections import Counter, deque
from functools import lru_cache
from itertools import product
from math import comb
from ..sixteen.wires import population, pilot, classify, series
from ..fifteen.wires import profiles, points


@lru_cache(None)
def coeff(c, r, k):
    return pilot.power([1, r - 1, c - r], k)


def endpoints(c, r, extra, n, b):
    return max(
        pilot.ceil_ratio((c + i) ** n, sum(coeff(c + i, r + i, n)[: b + 1])) for i in [0, extra]
    )


def ideal(weights):
    """Integer max-flow. Selecting a layer forces its immediate predecessors."""
    source, sink = "s", "t"
    inf = 1 + sum(abs(x) for x in weights.values())
    graph = {i: {} for i in [*weights, source, sink]}

    def edge(i, j, t):
        graph[i][j] = t
        graph[j][i] = 0

    for v, w in weights.items():
        if w > 0:
            edge(source, v, w)
        if w < 0:
            edge(v, sink, -w)
        for i, k in enumerate(v):
            if k:
                edge(v, v[:i] + (k - 1,) + v[i + 1 :], inf)
    while True:
        prev = {source: None}
        todo = deque([source])
        while todo and sink not in prev:
            u = todo.popleft()
            for v, w in graph[u].items():
                if w and v not in prev:
                    prev[v] = u
                    todo.append(v)
        if sink not in prev:
            return sorted(set(prev) - {source})
        path = []
        v = sink
        while v != source:
            path.append((prev[v], v))
            v = prev[v]
        t = min(graph[u][v] for u, v in path)
        for u, v in path:
            graph[u][v] -= t
            graph[v][u] += t


def multiply(a, b):
    v = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                v[i + j] += x * y
    return v


def layer_data(types):
    # types = (cyclic size, cyclic rank, coloops, multiplicity).
    data = {}
    for v in product(*(range(n + 1 if extra else 1) for c, r, extra, n in types)):
        p = [1]
        for (c, r, extra, n), j in zip(types, v):
            p = multiply(p, [0] * j + [x * comb(n, j) * extra**j for x in coeff(c, r, n - j)])
        data[v] = p
    return data


def mixed(types, b, data=None):
    if data is None:
        data = layer_data(types)
    cells = {v: (sum(p), sum(p[: b + 1])) for v, p in data.items()}

    def bound(U):
        return pilot.ceil_ratio(sum(cells[v][0] for v in U), sum(cells[v][1] for v in U))

    limits = [n if extra else 0 for c, r, extra, n in types]
    whole = bound(cells)
    boxes = []
    for mask in product(*((0, u) if u else (0,) for u in limits)):
        U = [v for v in cells if all(x <= y for x, y in zip(v, mask))]
        boxes.append((bound(U), mask))
    s, witness = max(boxes)
    extra = []
    while True:
        U = ideal({v: size - s * rank for v, (size, rank) in cells.items()})
        if not U:
            break
        if bound(U) <= s:
            raise ArithmeticError("cut")
        s = bound(U)
        extra.append([s, U])
    return dict(whole=whole, box=max(boxes)[0], witness=witness, price=s, extra=extra)


def profile(partition):
    groups = [list(map(tuple, block)) for block in partition]
    if (
        not groups
        or any(not g for g in groups)
        or sorted(p for g in groups for p in g) != list(product(range(1, 7), repeat=2))
    ):
        raise ValueError("expected partition of the directions")
    # At equal sizes prefer the smaller rank, including 18+18.
    m = max(map(len, groups))
    _, R, L = min(classify(g) for g in groups if len(g) == m)
    k = len(L) if R < m else 0
    return m - k, R - k, k


def price(partitions, b):
    """One explicit partition per copy. Group equal profiles."""
    counts = Counter(map(profile, partitions))
    if not counts or not isinstance(b, int) or b < 0:
        raise ValueError("copies or allowance")
    if len(counts) == 1:
        return endpoints(*next(iter(counts)), sum(counts.values()), b)
    return mixed([(*t, n) for t, n in counts.items()], b)["price"]


def run(times, inputs):
    # Verify the unimodality prerequisite and independently scan exact prefix ranks.
    checks = 0
    entries = []
    for c, r, extra in population():
        if (r - 1) ** 2 < 2 * (c - r):
            raise ArithmeticError("minor")
        wins = 0
        for n in [*range(1, 25), 32, 48, 64]:
            rows = list(series(c, r, extra, n))
            for b in range(2 * n + 1):
                s = endpoints(c, r, extra, n, b)
                if max(pilot.ceil_ratio(v[-1], v[b]) for v in rows) != s:
                    raise ArithmeticError("prefix")
                wins += s > pilot.ceil_ratio(rows[-1][-1], rows[-1][b])
                checks += 1
        entries.append([c, r, extra, wins])
    # Examples realized by lower sets, with remaining points in the other group.
    grids = {}
    for (m, t), h in profiles().items():
        if m < 19:
            continue
        g = points(h)
        key = (
            profile([g, sorted(set(product(range(1, 7), repeat=2)) - set(g))])
            if m < 36
            else profile([g])
        )
        if key[2]:
            grids.setdefault(key, h)
    results = []
    for a, d in [
        ((24, 21, 1), (30, 24, 2)),
        ((18, 17, 9), (30, 24, 1)),
        ((23, 21, 3), (24, 21, 3)),
    ]:
        for u, v in [(1, 1), (3, 4), (7, 7), (12, 10)]:
            types = [(*a, u), (*d, v)]
            data = layer_data(types)
            rows = [mixed(types, b, data) for b in range(2 * (u + v) + 1)]
            results.append(dict(types=types, grids=[grids[a], grids[d]], prices=rows))
    return dict(checks=checks, profiles=entries, mixed=results)
