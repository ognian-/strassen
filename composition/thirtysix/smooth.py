"""Look for a shortest distinct admissible action at fixed actual budgets."""

from functools import cache
from ..piecewise_rdic_pilot import solver
from ..twentynine.rdic import engine, reach
from .common import get


def run(times, inputs):
    rows, probes, opt = engine()
    menu, *_ = solver(
        lambda k: ((x, c, u, v, *ts) for x, c, u, v, ts in probes(k)),
        opt,
        reach(rows, probes),
    )

    def compare(k, r, a, b, raw):
        @cache
        def walk(k, r, a, b):
            answers = []
            count = 0
            for x, c, u, v, ts in probes(k):
                if not raw and x not in menu(k, r):
                    continue
                if ts[r] > max(a, b):
                    continue
                if ts[r] > min(a, b):
                    answers.append([(k, r, a, b, x, ts[r], None)])
                    continue
                count += 1
                for d, z in enumerate([v, u]):
                    if z:
                        q, n = walk(z, r - d, a - c, b - c)
                        count += n
                        if q:
                            answers.append([(k, r, a, b, x, ts[r], d), *q])
            return min(answers, key=len, default=[]), count

        q, n = walk(tuple(k), r, a, b)
        return [q, n, walk.cache_info().currsize]

    result = []
    from ..thirtyfour.smooth import run as collect

    examples = []
    prev = collect(times, inputs, examples)
    assert len(examples) == 41 and prev["four"] == get("smooth")["control"]
    for (f, g, k, r, b, z), ties in examples:

        def visit(k, r, a, b):
            return [compare(k, r, a, b, raw) for raw in [False, True]]

        out = []
        for (x, u), (y, v) in zip(*ties, strict=True):
            assert x == y
            for (p, s, a), (q, t, h) in zip(u, v, strict=True):
                assert (p, s) == (q, t)
                out.append([x, visit(p, s, a, h)])
        result.append(
            [[k, r, b, f.spent, g.spent], z, visit(k, r, b - f.spent, b - g.spent), out]
        )
    return dict(control=prev["four"], results=result)
