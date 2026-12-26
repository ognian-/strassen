"""Exact history states for one withdrawal with its public copy index."""

import os
from collections import Counter
from math import comb, perm
from subprocess import check_output
from time import perf_counter

from ._prioritysets import VARIANTS, Memory, build, catalog, refine, signatures


def solve(M, exe, check):
    payload = M.table()
    for values in (M.graphs, M.counts):
        v = signatures(values)
        w = refine(v, M.T)
        assert len(set(w)) == len(M.A)
        payload += v.tobytes() + w.tobytes()
    raw = check_output([exe], input=payload, env={**os.environ, "OMP_NUM_THREADS": "6"})
    lines = [list(map(int, line.split())) for line in raw.splitlines()]
    steps = []
    profiles = []
    for d, new, tried, ok, *rows in lines[:-4]:
        assert sum(rows) == new and ok <= tried
        steps.append([d, new, tried, ok])
        for h, x in enumerate(rows):
            if x:
                s, extra = divmod(h, 2)
                assert s <= d and (extra or s == d)
                profiles.append([d, s, extra, x])
    assert not steps[-1][1]
    assert sum(x for d, s, extra, x in profiles if not s) == len(M.A) - 1
    totals = []
    m = len(M.E)
    for k in range(1, 10):
        hist = Counter()
        for d, s, extra, x in profiles:
            if k == d or (k > d and extra):
                hist[s] += x
        totals.append(
            [
                k,
                sum(hist.values()),
                sum(perm(k, j) * x for j, x in hist.items()),
                m**k,
                sorted(hist.items()),
            ]
        )
        assert totals[-1][2] <= m**k
    assert totals[0][2] == m and totals[1][2] == m**2
    projections = {}
    for name, (tag, *row) in zip(
        ("remove_graph", "either_graph", "remove_count", "either_count"),
        lines[-4:],
        strict=True,
    ):
        assert tag == -1 and len(row) == 20
        projections[name] = [
            sum(row[::2]),
            sum(row[1::2]),
            [
                [j, a, b]
                for j, (a, b) in enumerate(zip(row[::2], row[1::2], strict=True))
                if b
            ],
        ]
        assert projections[name][1] <= totals[-1][2]
    result = {
        "steps": steps,
        "profiles": profiles,
        "sizes": totals,
        "immediate": projections,
    }
    if M.mode in ("none", "seed", "mid"):
        q = list(map(int, check_output([check], input=M.table()).split()))
        assert q[:4] == [len(M.A), m, comb(m + 2, 3), totals[2][1]]
        assert q[4:] == [dict(totals[2][4]).get(j, 0) for j in range(4)]
        result["triples"] = q
    return result


def run(times, inputs):
    result = {}
    data = catalog(inputs)
    with (
        build("joinflags") as join,
        build("withdraw", ("-fopenmp",)) as exe,
        build("withdrawcheck") as check,
    ):
        for mode in VARIANTS:
            start = perf_counter()
            result[mode] = solve(Memory(data, mode, join), exe, check)
            times[mode] = perf_counter() - start
    return result
