"""Restrict single-source perturbations to the active RDIC subgraph."""

from collections import Counter
from multiprocessing import Pool

from ..thirtyone.rdic import engine, reach, solve
from .rdic import SOURCES, pick


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    hist = Counter()
    pool = {}
    for (k, i), b in keys.items():
        hist[i] += 1
        u = pool.setdefault((k, -1), [0] * 4)
        for j, v in enumerate(b):
            u[j] |= v
    B = {}
    solve(pool, offers, opt, boundary=B)
    S = {k for k, i in B["splits"]}
    U = {
        k
        for k, i in pool
        if any(y in S for x, c, u, v, ts in offers(k) for y in (u, v))
    }
    count = Counter(i for k, i in keys if k in S | U)
    assert not set(count).intersection(SOURCES)
    V = [i for i, n in hist.most_common() if i in count]
    assert V[:6] == [7289, 7480, 4387, 4243, 541, 634]
    with Pool(4) as q:
        R = q.map(pick, V[6:], chunksize=1)
    return {
        "pooled": [len(hist), len(keys), len(pool), len(S), len(U), len(S | U)],
        "active": [[i, hist[i], count[i]] for i in V],
        "tests": R,
    }
