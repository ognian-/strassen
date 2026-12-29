"""Exact acquisition prices and signed routes for a five- or six-step record."""

from itertools import combinations
from operator import itemgetter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.peripheral import canonical, motion
from ..fortyseven.common import get
from .closing import compile_solver
from .sixturns import gap, permuting

REQUIRES = ("sixturns",)


def arrange(m, B, closed):
    T = list(range(m))
    for q in B if closed else reversed(B):
        T.sort(key=lambda i: -(q >> i & 1))
    label = T.copy()
    moves = []
    queries = []
    for q in B:
        need = [i for i in T if q >> i & 1]
        queries.append(sum(1 << label.index(i) for i in need))
        for t, i in enumerate(need):
            k = T.index(i)
            while k > t:
                sign = 1 if label.index(T[k - 1]) < label.index(T[k]) else -1
                moves.append(sign * k)
                T[k], T[k - 1] = T[k - 1], T[k]
                k -= 1
        moves.append(-100 - (len(need) + 1))
    assert not closed or T == label
    return queries, moves


def replay(m, path):
    X = list(range(m))
    L = []
    for a in path:
        if a < -100:
            L.append(sum(1 << i for i in X[: -a - 101]))
        else:
            t = abs(a)
            X[t], X[t - 1] = X[t - 1], X[t]
    return X, L


def certificate(item, err, need, cost, queries, menu):
    if cost < 0:
        return None
    m = item["n"] - 1
    result = {"total": cost + item["mark"], "queries": queries}
    if menu:
        queries, path = arrange(m, queries, menu == 2)
        result["queries"] = queries
        result["path"] = path
        end, seen = replay(m, path)
        assert seen == queries and len(path) == cost
        if menu == 2:
            assert end == list(range(m))
            G = [i for i in path if i > -100]
            U = canonical(m)
            assert all(motion(w, G) == w for w in U)
            pos = [abs(t) for t in G]
            H = [motion(w, pos) for w in U]
            assert motion(tuple(range(1, m + 1)), pos) == tuple(range(1, m + 1))
            result["positive_frame"] = H
    select = itemgetter(*queries)
    V = [select(p) for p in permuting(m)]
    T = item["marginals"]
    W = [[gap(a, b) > 2 * err for b in T] for a in T]
    minimum = min(
        sum(W[i][j] for i, j in zip(x, y, strict=True)) for x, y in combinations(V, 2)
    )
    assert minimum >= need
    result["distance"] = minimum
    return result


def jobs(records):
    for r in records:
        H = None
        for err, missed, _, _, h in r["separation"][1]:
            if missed:
                continue
            if h is not None:
                H = h
            for need in [1, 2, 3] if err == 0 else [1]:
                yield r, err, need, (r["n"] - 1, need, len(H), *H)


def run(times, inputs):
    todo = list(jobs(get("sixturns", inputs)))
    U = list(dict.fromkeys(t for *_, t in todo))
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_turncost")
        lines = iter(
            check_output(
                [f], input="\n".join(" ".join(map(str, row)) for row in U), text=True
            ).splitlines()
        )
    cache = {}
    for J in U:
        _, calls, *B = next(lines).split()
        prices = []
        for i in range(3):
            _, cost, *w = next(lines).split()
            prices.append((int(cost), list(map(int, w))))
        cache[J] = (
            int(calls),
            [list(map(int, B[k : k + 3])) for k in range(0, len(B), 3)],
            prices,
        )
    assert not list(lines)
    table = []
    for r, err, need, J in todo:
        calls, census, prices = cache[J]
        table.append(
            {
                "case": [r["n"], r["mark"], err, need - 1],
                "tested": calls,
                "orbits": census,
                "amounts": [
                    certificate(r, err, need, c, q, i)
                    for i, (c, q) in enumerate(prices)
                ],
            }
        )
    return table
