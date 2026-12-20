"""Odd diameter covers. Separate complementary ranks before branching."""

from itertools import combinations
from .. import planar_pilot as p
from ..retention_pilot import distances
from ..twentysix.probes import flow
from time import perf_counter


def bits(m):
    while m:
        v = m & -m
        m -= v
        yield v.bit_length() - 1


def stable(edges, weight):
    order = sorted(
        range(len(weight)),
        key=lambda i: (weight[i] / (1 + edges[i].bit_count()), i),
        reverse=True,
    )
    best = 0
    nodes = 0
    example = 0

    def visit(m, x, value):
        nonlocal best, nodes, example
        nodes += 1
        if value > best:
            best, example = value, x
        # A clique contributes at most its most expensive member. Branch in
        # reverse order so that the prefix bound remains valid.
        price = 0
        stack = []
        v = m
        while v:
            a = v
            top = 0
            for i in order:
                if a >> i & 1:
                    a &= edges[i]
                    v ^= 1 << i
                    top = max(top, weight[i])
                    stack.append((i, price + top))
                    if not a:
                        break
            price += top
        for i, b in reversed(stack):
            if value + b <= best:
                break
            m ^= 1 << i
            visit(m & ~edges[i], x | 1 << i, value + weight[i])

    visit((1 << len(weight)) - 1, 0, 0)
    return best, list(bits(example)), nodes


def solve(n, times):
    t = perf_counter()
    a = p.loop_rows(n)
    N = len(a)
    graphs = [set() for _ in a]
    for i, j in p.edges(n)["shared"]:
        graphs[i].add(j)
        graphs[j].add(i)
    ds = distances(graphs, 0)
    levels = [n - v for v in a[0]]
    left = {i for i in range(N) if levels[i] * 2 < n - 1}
    middle = [i for i in range(N) if levels[i] * 2 == n - 1]
    diag = []
    other = []
    for i, j in combinations(range(N), 2):
        if a[i][j] == 1:
            assert levels[i] + levels[j] == n - 1
            diag.append((i, j))
            if i not in middle:
                other.append((1 << i) | (1 << j))
        else:
            assert any(x == 1 and y == n - a[i][j] + 1 for x, y in zip(a[i], a[j]))
    edges = [sum(1 << j for j, k in enumerate(middle) if a[i][k] == 1) for i in middle]
    triangle = next(
        [middle[i], middle[j], middle[next(bits(m & edges[j]))]]
        for i, m in enumerate(edges)
        for j in bits(m)
        if m & edges[j]
    )
    times[str(n) + "_pairs"] = perf_counter() - t

    def price(cost, key):
        t = perf_counter()
        v = flow(other, cost, left)
        w = [cost[i] for i in middle]
        saving, chosen, nodes = stable(edges, w)
        panel = sorted(
            v["panel"] + [i for j, i in enumerate(middle) if j not in chosen]
        )
        assert all(i in panel or j in panel for i, j in diag)
        bill = sum(cost[j] for j in panel)
        assert bill == v["bill"] + sum(w) - saving
        times[key + str(n)] = perf_counter() - t
        return dict(panel=panel, bill=bill, outer=v, inner=[saving, chosen, nodes])

    return dict(
        n=n,
        vertices=N,
        edges=len(diag),
        middle=middle,
        triangle=triangle,
        unit=price([1] * N, "unit"),
        travel=price([ds[j] + 1 for j in range(N)], "travel"),
    )


def run(times, inputs):
    return [solve(n, times) for n in (3, 5, 7)]
