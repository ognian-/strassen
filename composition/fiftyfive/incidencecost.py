"""Exact future classes in a four-copy projective incidence search."""

import json
from collections import Counter, defaultdict
from itertools import combinations as choose

from . import lastmarks as a

REQUIRES = ("lastmarks",)


def lines_ok(S, g):
    """Generic rational centre on a line or plane, fixed points checked earlier."""
    d, z = g
    if d == 2:
        return True
    classes = Counter(() if d == 1 and not a.dot(v, z) else a.p(v) for v in S)
    return sum(min(2, m) for m in classes.values()) >= 5


def summary(N, prefix):
    normals = set()
    end = set()
    for i, j in prefix:
        u, v = N[i], N[j]
        n = a.meet(u, v)
        if n:
            normals.add(n)
            end.update([a.p(u), a.p(v)])
        elif bool(any(u)) != bool(any(v)):
            z = u if any(u) else v
            for b in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
                t = a.meet(z, b)
                if t:
                    normals.add(t)
    R = sorted(normals)
    if len(R) < 2:
        g = tuple(R)
    else:
        z = a.meet(*R[:2])
        assert z and not any(a.dot(z, u) for u in R)
        g = (z, ())
    return g, tuple(sorted(end))


def level(N, good, k):
    ext = defaultdict(set)
    for m in sorted(good):
        for prefix in choose(m, k):
            ext[prefix].add(tuple(e for e in m if e not in prefix))
    v = defaultdict(set)
    classes = defaultdict(set)
    exact = defaultdict(set)
    for prefix, nexts in sorted(ext.items()):
        vertices = tuple(sorted(x for e in prefix for x in e))
        v[vertices].add(prefix)
        classes[vertices, summary(N, prefix)].add(frozenset(nexts))
        exact[vertices].add(frozenset(nexts))
    assert all(len(L) == 1 for L in classes.values())
    stats = (
        len(ext),
        len(v),
        sum(len(L) > 1 for L in exact.values()),
        sum(map(len, exact.values())),
        max(map(len, exact.values())),
        len(classes),
    )
    witness = None
    if k == 2:
        witness = next(
            (
                (s, t, min(ext[s] - ext[t]), min(ext[t]))
                for p in v.values()
                for s in sorted(p)
                for t in sorted(p)
                if ext[s] - ext[t]
            ),
            None,
        )
    return stats, witness


def run(times, inputs):
    data = json.loads((inputs / "lastmarks.json").read_text())["last"]
    records = []
    for B in sorted({tuple(r["B"]) for r in data}):
        S, N = a.project(B)
        for strengthened in (False, True):
            good = {m for m, g in a.raw(B) if not strengthened or lines_ok(S, g)}
            last = {
                tuple(tuple(e) for e in r["matching"])
                for r in data
                if tuple(r["B"]) == B
            }
            assert last <= good
            stages = []
            for k in range(7):
                row, z = level(N, good, k)
                stages.append(row)
                if k == 2:
                    witness = z
            records.append(
                {
                    "B": B,
                    "strengthened": strengthened,
                    "accepted": len(good),
                    "stages": stages,
                    "witness": witness,
                }
            )
    return {"panels": records}
