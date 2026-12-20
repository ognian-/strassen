"""Exchange one direction over each saved maximum, in original basis order."""

from functools import reduce
from operator import xor
from ..twentysix.retained import graphs
from ..twentysix.matrix import forced
from .common import get, batch, ARCHIVE


def instances():
    prior = {(k, m): (i, u) for k, (m, i, u, *_) in forced()}
    for (k, m, vs, edges), row in zip(
        graphs(ARCHIVE), get("retained")["records"], strict=True
    ):
        assert [k, m, len(vs)] == row[:3]
        n = len(vs)
        if row[3] == n:
            continue
        side, u = prior.get((k, m), (-1, 0))
        adj = [0] * n
        for a, b in edges:
            i, j = vs.index(a), vs.index(b)
            adj[i] |= 1 << j
            adj[j] |= 1 << i
        prefix = [m, side, u, n, *(v for (i, x), z in zip(vs, adj) for v in (i, x, z))]
        jobs = set()
        if n == 7:
            # Try all maximum six-subsets with each independent replacement.
            for j in range(7):
                keep = 127 ^ (1 << j)
                if any(keep >> i & 1 and keep & v for i, v in enumerate(adj)):
                    continue
                for x in range(1, 128):
                    if x >> j & 1 and x != 1 << j:
                        y = reduce(
                            xor, (v for h, (_, v) in enumerate(vs) if x >> h & 1)
                        )
                        jobs.add((keep, side, y))
        else:
            keep = row[5]
            for i, (leg, x) in enumerate(vs):
                if not keep >> i & 1:
                    y = next(v for j, (d, v) in enumerate(vs) if d == leg and j != i)
                    jobs.add((keep, leg, x ^ y))
        yield k, m, prefix, sorted(jobs), vs, adj


def run(times, inputs):
    result = []
    for mode in [True, False]:
        data = [v for v in instances() if (len(v[4]) == 7) == mode]
        assert len(data) == (31 if mode else 664)
        jobs = [
            (k, [*base, len(trials), *(x for t in trials for x in t)])
            for k, m, base, trials, vs, adj in data
        ]
        raw = batch("exchange_basis", jobs, times.setdefault(str(mode), {}), 2)
        it = {k: iter(group) for k, group in raw.items()}
        for k, m, base, trials, vs, adj in data:
            rows = []
            for t in trials:
                v = next(it[k])
                assert v[:4] == [m, *t] and (len(v) - 6) % 5 == 0
                rows.append(v[1:])
            result.append([k, m, rows])
        for r in it.values():
            assert not list(r)
    return result
