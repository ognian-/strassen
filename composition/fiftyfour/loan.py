"""Minimum distance of all remaining two-replacement calendars."""

import json
from collections import Counter
from itertools import combinations

from ..fiftythree.owners import sources
from ._borrow import Routes
from ._crossing import union
from ._dates import kind, read


def rescue(B, i, j, e, stats):
    if path := B.direct(i, j, e):
        stats["one helper"] += 1
        return path
    path = B.search(i, j, e)
    d = len(path)
    assert d >= 5
    if d == 5:
        stats["four excluded"] += 1
        return path
    assert kind(*e) == 1
    r = (d - 3) // 2
    bound = B.search(i, j, e, abstract=r)
    if bound is None or len(bound) >= d:
        stats["dummy"] += 1
        return path
    # In every remaining case X must move to the other date.
    a, b, x, _y = B.move(i, j, e)
    need = B.own[a] & ~B.H[x]
    U = B.pool(need)
    avail = union(U)

    def enough(q):
        return any(not need & ~union(R) for R in combinations(U, q))

    assert d in (6, 7, 9) and enough(r) and not enough(r - 1)
    assert d == 6 or len(bound) == d - 1
    # At full helper count with no slack, X's old date gets its final
    # address first, while all r helpers must already be in use.
    others = [k for k in range(83) if k not in (i, j)]
    dates = [k for k in others if not B.own[k] & ~avail]
    shorter = B.search(i, j, e, abstract=r - 1)
    sizes = [r]
    if r > 1 and shorter and len(shorter) < d:
        sizes.append(r - 1)
    for t in sizes:
        for hs in combinations(dates if t == r and d != 6 else others, t):
            if t == r - 1:
                lost = B.initial & ~union(
                    B.H[k] for h, k in enumerate(B.P) if h not in (i, j, *hs)
                )
                needed = lost & ~avail
                if not B.supply(needed) and not any(
                    not needed & ~B.H[B.P[k]] for k in (b, *hs)
                ):
                    stats["unserved"] += 1
                    continue
            q = B.search(i, j, e, hs, restricted=True)
            stats["restricted"] += 1
            if q is None or len(q) >= d:
                continue
            w = B.search(i, j, e, hs)
            assert w and max(len(bound), 5) == len(w)
            stats["new route"] += 1
            return w
    stats["final exclusions"] += 1
    return path


def run(times, inputs):
    z = json.loads((inputs / "stages.json").read_text())
    P, L = sources()
    result = []
    for F, ctrl in zip(L, z, strict=True):
        B = Routes(P, F)
        assert not {0} & B.H.keys()
        stats = Counter()
        solved = Counter()
        additions = Counter()
        examples = {}
        count = 0
        for i, j, e, m in B.hard():
            path = rescue(B, i, j, e, stats)
            k = kind(*e)
            key = k, len(path)
            solved[key] += m
            count += 1
            Q = B.P[:]
            for t, x in path:
                assert Q[t] != x
                Q[t] = x
                assert read(Q, B.H, B.initial)
            a, b = B.final(i, j, e)
            Q[i], Q[j] = B.P[i], B.P[j]
            assert Q == B.P
            assert {t: v for t, v in path}[i] == a and {t: v for t, v in path}[j] == b
            examples.setdefault(key, [i, j, e, path])
        for (k, d), m in ctrl["all"]:
            if k != 2:
                if d >= 0:
                    assert 2 <= d <= 4
                    additions[k, d] = m
                else:
                    assert sum(n for (t, _), n in solved.items() if k == t) == m
        result.append(
            {
                "classes": count,
                "repaired": sorted(solved.items()),
                "all": sorted((solved + additions).items()),
                "examples": sorted(examples.items()),
                "tests": stats,
            }
        )
    return result
