"""Price an initial pair requiring all ten optimal preparation steps."""

import json
from functools import cache

from ..fiftyfive.editsquare import roots
from ..fiftyfour._excess import Near, corridor, replay
from ..fiftythree._cut import check, preprocess, source, table
from .maskprice import exact

REQUIRES = ("crosscuts",)


def price(S, p, start, h):
    models = []
    for l, row in enumerate(start):
        D = corridor(preprocess(table(S, l)), p, 3)
        bill = D[0] - 3
        assert check(S, l, p, row) == bill
        M = Near(D)
        V = Near((bill, D[1]))
        V.front = [V.total]
        M.cap = M.conv(V)
        M.front = roots(M, row, 0)
        M.active = M.front[:]
        models.append(M)
    A, B = models

    @cache
    def goal(a, b):
        if a == 1:
            return ()
        for x, i in A.nodes[a]:
            for y, j in B.nodes[b]:
                if y & ~x:
                    continue
                if (w := goal(i, j)) is not None:
                    return ((x, y), *w)
        return None

    tests = 0
    for d in range(h):
        if d:
            for M in models:
                v = M.image(M.front[-1])
                M.front.append(v)
                M.active.append(exact(M, v, M.cap, False))
        for i in range(d + 1):
            t = goal(A.active[i], B.active[d - i])
            tests += 1
            if t:
                out = []
                for l, (k, M, src, dst) in enumerate(
                    zip((i, d - i), models, start, zip(*t, strict=True), strict=True)
                ):
                    path = M.trail(k, dst)
                    end, fees = replay(S, l, p, check(S, l, p, src), src, path)
                    assert max(fees) <= 3 and fees[-1] == 0 and tuple(end) == dst
                    out.append([path, fees])
                return d, tests, out
    goal.cache_clear()
    return (
        h,
        tests,
        [
            [[M.sizes[v] for v in group] for group in (M.front, M.active)]
            for M in models
        ],
    )


def run(times, inputs):
    S, P = list(source())[2][2:]
    row = json.loads((inputs / "crosscuts.json").read_text())["groups"][0]
    h = len(row["prep"]) - 1 + 4
    price_at_last, tests, details = price(
        S, P[1], list(zip(*row["last"], strict=True)), h
    )
    return {"upper": h, "minimum": price_at_last, "tests": tests, "details": details}
