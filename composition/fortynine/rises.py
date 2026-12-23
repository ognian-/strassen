"""Price increases in required absences on every path of the live-mask DAG."""

from functools import cache

from ..fortyeight.compiler import graph, physical, programs
from .common import old


def solve(row):
    j, p, _ = row
    full, L, E, V = graph(p)

    def load(m):
        return sum(max(0, len(L(m)) - k) for k in (14, 15))

    @cache
    def solve_at(m):
        a = load(m)
        if not m:
            return {0: (a, ())}
        result = {}
        for i, y in E(m):
            h = max(0, load(y) - a)
            for u, (v, path) in solve_at(y).items():
                cost = (a + v, (i, *path))
                if u + h > 16:
                    continue
                if u + h not in result or result[u + h] > cost:
                    result[u + h] = cost
        return result

    initial = load(full)
    path = next(b["order"] for i, a, b in old("compiler") if i == j)
    cases = []
    for h, (v, t) in sorted(solve_at(full).items()):
        if h + initial > 16:
            continue
        bills = [physical(p, t, k) for k in (14, 15)]
        actual = sum(q[1] for q in bills)
        cases.append([initial + h, v, actual, t])
    return [
        j,
        V(full)[2],
        solve_at.cache_info().currsize,
        cases,
        [physical(p, path, k)[1] for k in (14, 15)],
    ]


def run(times, inputs):
    from multiprocessing import Pool

    with Pool(4) as worker:
        return worker.map(solve, list(programs()))
