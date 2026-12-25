"""Find the first uniform, tie-only and initial-only rescue in the LII panel."""

from ..fortysix.compiler import graph, plan
from ._ties import first_difference, height_table, replay, simulate
from .common import old


def run(times, inputs):
    panel = old("smooth")
    G = {}
    rows = []
    for j, e, value, T in panel:
        t = plan(e)
        g = graph(t)
        h, branches = height_table(g)
        assert tuple(value) == g[-1](g[0])
        runs = []
        for a in range(19):
            v = []
            for rule in ("plain", "all", "first"):
                if rule != "plain" and a < 6:
                    continue
                q, _, _ = simulate(g, a, rule, d=a if rule == "plain" else 6)
                if q[1]:
                    assert replay(t, q[2]) == q[3] >= value[2]
                if a in (6, 10, 18) and rule != "first":
                    index = (
                        {6: 0, 10: 2, 18: 4} if rule == "all" else {6: 0, 10: 8, 18: 9}
                    )[a]
                    assert q[:3] == T[index][:3]
                v.append(q)
            runs.append(v)
        _z, R, A = simulate(g, 0, "plain", read=True)
        for f in g[1:]:
            f.cache_clear()
        if j in (19, 33):
            G[j] = g
        rows.append([j, h, branches, runs, R, len(A)])
    groups = [list(range(19)), list(range(6, 19)), list(range(6, 19))]
    totals = [
        [
            [a, sum(r[3][a][k][0] for r in rows), [r[0] for r in rows if r[3][a][k][1]]]
            for a in group
        ]
        for k, group in enumerate(groups)
    ]
    required = sum(r[1] == 48 for r in rows)
    first = [next(a for a, _, p in t if len(p) == required) for t in totals]
    H = first_difference([G[19], G[33]])
    return {"rows": rows, "totals": totals, "first": first, "compare": H}
