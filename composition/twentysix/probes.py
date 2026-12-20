"""Post hoc. Price closure panels by a weighted cover with a matching dual."""

from collections import deque
from itertools import combinations
from time import perf_counter
from .. import planar_pilot as planar
from ..retention_pilot import distances
from .common import get


def obligations(rows, slopes):
    # Every pair supplies the full set of coordinates attaining its bound.
    masks = set()
    for x, y in combinations(rows, 2):
        inc = [(abs(a - b) + d - 1) // d if d else 0 for a, b, d in zip(x, y, slopes)]
        m = max(inc)
        masks.add(sum(1 << j for j, v in enumerate(inc) if v == m))
    return masks


def minimal(masks):
    out = []
    for m in sorted(masks, key=lambda x: (x.bit_count(), x)):
        if not any(w & m == w for w in out):
            out.append(m)
    return out


def flow(req, cost, left):
    # Mandatory singleton coordinates pay for themselves in the dual.
    n = len(cost)
    s, t = n, n + 1
    cap = [{} for _ in range(n + 2)]

    def arc(x, y, c):
        assert y not in cap[x]
        cap[x][y] = c
        cap[y][x] = 0

    edges = []
    singles = []
    for m in req:
        u = (m & -m).bit_length() - 1
        if m.bit_count() == 1:
            singles.append(u)
            continue
        assert m.bit_count() == 2
        v = m.bit_length() - 1
        if u not in left:
            u, v = v, u
        assert u in left and v not in left
        edges.append((u, v))
        arc(u, v, sum(cost) + 1)
    for i, c in enumerate(cost):
        if i not in singles:
            if i in left:
                arc(s, i, c)
            else:
                arc(i, t, c)
    while True:
        prev = {s: None}
        todo = deque([s])
        while todo:
            u = todo.popleft()
            for v, c in cap[u].items():
                if c and v not in prev:
                    prev[v] = u
                    todo.append(v)
        if t not in prev:
            break
        v = t
        path = []
        while v != s:
            path.append((prev[v], v))
            v = prev[v]
        f = min(cap[u][v] for u, v in path)
        for u, v in path:
            cap[u][v] -= f
            cap[v][u] += f
    panel = [i for i in range(n) if i in singles or (i in left) != (i in prev)]
    dual = [[(1 << u) | (1 << v), cap[v][u]] for u, v in edges if cap[v][u]]
    dual.extend([1 << u, cost[u]] for u in singles)
    bill = sum(cost[j] for j in panel)
    mask = sum(1 << i for i in panel)
    assert all(mask & m for m in req)
    assert all(sum(x for m, x in dual if m >> i & 1) <= c for i, c in enumerate(cost))
    assert sum(x for m, x in dual) == bill
    return dict(bill=bill, panel=panel, dual=dual)


def run(times, inputs):
    started = perf_counter()
    rows = planar.loop_rows(6)
    sectors = planar.edges(6)
    graph = [set() for _ in rows]
    for i, j in sectors["shared"]:
        graph[i].add(j)
        graph[j].add(i)
    ds = distances(graph, 0)
    costs = [1 + ds[j] for j in range(len(rows))]
    left = {j for j, a in enumerate(rows[0]) if a % 2 == 0}
    out = {}
    all_masks = set()
    old = get("search", inputs)["paid"]

    def certify(name, masks):
        req = minimal(masks)
        out[name] = dict(
            obligations=len(masks),
            minimal=req,
            unit=flow(req, [1] * len(rows), left),
            priced=flow(req, costs, left),
        )
        if name in old:
            assert out[name]["priced"]["bill"] <= old[name]["bill"]

    for name, pairs in sectors.items():
        b = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
        masks = obligations(rows, b)
        certify(name, masks)
        all_masks.update(masks)
    certify("joint", all_masks)
    times["covers"] = perf_counter() - started
    started = perf_counter()
    checks = []
    for n in range(2, 8):
        tab = planar.loop_rows(n)
        total = 0
        # Both endpoints of a diameter pair suffice to describe one
        # obligation. For each shorter pair find a dominating diameter.
        for i, j in combinations(range(len(tab)), 2):
            a = tab[i]
            b = tab[j]
            d = n - a[j]
            if d == n - 1:
                assert [k for k, (x, y) in enumerate(zip(a, b)) if abs(x - y) == d] == [
                    i,
                    j,
                ]
                total += 1
            else:
                assert any(x == 1 and y == d + 1 for x, y in zip(a, b))
        checks.append([n, len(tab), total])
    times["diameters"] = perf_counter() - started
    return dict(sectors=out, costs=costs, checks=checks)
