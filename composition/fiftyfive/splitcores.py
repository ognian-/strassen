"""Critical target-code quotients. Split intervals and the first ambiguous free triangle."""

import json
from collections import Counter
from itertools import combinations, islice
from pathlib import Path

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Cadical195

from ..fiftyfour._anchors import graph

# Vertices 0,1,2 are the prescribed names. Each row gives the smaller neighbours.
OLD = tuple(combinations(range(3), 2))
PAID = tuple(
    (i, j)
    for j, L in enumerate(
        [
            (),
            (),
            (),
            (),
            (0, 3),
            (1, 3),
            (1,),
            (2, 3),
            (2,),
            (0, 3, 6),
            (0, 5, 6, 8),
            (1, 3, 8),
            (2, 3, 4, 6),
            (4, 7, 8),
        ]
    )
    for i in L
)


def colors(n, edges, start=(), skip=-1):
    """Literal colourings in label order. An omitted vertex has value -1."""
    ends = [[] for _ in range(n)]
    for x, y in edges:
        if skip not in (x, y):
            ends[max(x, y)].append(min(x, y))
    c = []

    def visit(i):
        if i == n:
            yield tuple(c)
            return
        possible = (-1,) if i == skip else (start[i],) if i < len(start) else range(3)
        for t in possible:
            if all(c[j] != t for j in ends[i]):
                c.append(t)
                yield from visit(i + 1)
                c.pop()

    yield from visit(0)


def within(lo, hi):
    p = hi ^ lo
    i = p
    while True:
        yield lo | i
        if not i:
            break
        i = (i - 1) & p


def intervals(n, paid, free, v):
    def neighbors(edges):
        return sorted(i + j - v for i, j in edges if v in (i, j))

    P, F = neighbors(paid), neighbors(free)
    top = (1 << len(P)) - 1
    intervals = set()
    for c in colors(n, paid + free, skip=v):
        masks = [sum(1 << j for j, i in enumerate(P) if c[i] == a) for a in range(3)]
        assert {c[i] for i in F + P} == {0, 1, 2}
        for a, b in [(a, b) for a in range(3) for b in range(3) if a != b]:
            if all(c[i] != a for i in F):
                intervals.add((masks[a], top ^ masks[b]))
    large = [
        (a, b)
        for a, b in sorted(intervals)
        if not any((d, e) != (a, b) and a & d == d and b & e == b for d, e in intervals)
    ]
    return P, large, {s for a, b in large for s in within(a, b)}


def verify(n, paid, free):
    """Check all paid inequality deletions and each new equality after expansion."""
    E = paid + free
    assert next(colors(n, E), None) is None
    ordinary = [next(colors(n, tuple(g for g in E if g != e))) for e in paid]
    # The actual four-colouring recolours a fresh endpoint of one removed edge.
    c = list(ordinary[0])
    c[paid[0][1]] = 3
    assert all(c[x] != c[y] for x, y in E)
    profiles = []
    for v in range(n):
        P, J, ok = intervals(n, paid, free, v)
        for s in range(1 << len(P)):
            tip = {i for j, i in enumerate(P) if s >> j & 1}

            def put(i, j, v=v, tip=tip):
                return n if i == v and j in tip else i

            new = tuple((put(i, j), put(j, i)) for i, j in paid) + free
            # Deleting the split equality and deleting every other paid edge.
            assert (next(colors(n + 1, new), None) is not None) == (s in ok)
            for k, old in enumerate(ordinary):
                a = old + (old[v],)
                assert [l for l, (i, j) in enumerate(new) if a[i] == a[j]] == [k]
            if 0 < s < (1 << len(P)) - 1 and (
                len(tip) <= 2 or len(set(P) - tip) + sum(v in e for e in free) <= 2
            ):
                assert s in ok
        profiles.append([P, J, sorted(set(range(1, 1 << len(P))) - ok)])
    return {
        "paid": paid,
        "free": free,
        "four": c,
        "deletions": ordinary,
        "splits": profiles,
    }


def formula(c, s):
    """Necessary clauses for the ambiguous case with planted monochromatic terminals."""
    n = len(c)
    pool = IDPool()
    E = {(i, j): pool.id((i, j)) for i, j in combinations(range(n), 2) if c[i] != c[j]}

    def e(i, j):
        return E[min(i, j), max(i, j)]

    for i in range(n):
        t = [e(i, j) for j in range(n) if c[i] != c[j]]
        s.append_formula(CardEnc.atleast(t, 3, vpool=pool).clauses)
        if c[i]:
            s.add_clause([-v for v in t[:3]])
    for i in range(1, n):
        j = i - 1
        if i == 3 or c[i] != c[j]:
            continue
        q = []
        for k in range(n):
            if c[i] == c[k]:
                continue
            x, y = e(i, k), e(j, k)
            s.add_clause(q + [-x, y])
            z = pool.id()
            s.add_clause([-z, -x])
            s.add_clause([-z, y])
            q.append(z)
    for i, j in combinations(range(n), 2):
        if c[i] != c[j]:
            continue
        for a, b in [(i, j), (j, i)]:
            q = []
            for k in range(n):
                if c[k] == c[i]:
                    continue
                z = pool.id()
                s.add_clause([-z, e(a, k)])
                s.add_clause([-z, -e(b, k)])
                q.append(z)
            s.add_clause(q)
    for t in E.values():
        v = [[pool.id() for k in range(3)] for i in range(n)]
        for i in range(3):
            s.add_clause([v[i][i]])
        for r in v:
            s.add_clause(r)
            for x, y in combinations(r, 2):
                s.add_clause([-x, -y])
        for (i, j), u in E.items():
            for k in range(3):
                if u != t:
                    s.add_clause([-t, -u, -v[i][k], -v[j][k]])
                else:
                    s.add_clause([-t, -v[i][k], v[j][k]])
    return E


def ambiguous(c, engine=Cadical195):
    with engine() as solver:
        E = formula(c, solver)
        while solver.solve():
            model = solver.get_model()
            proposed = tuple(k for k, v in E.items() if model[v - 1] > 0)
            bad = (
                w
                for xyz in [(0, 0, 1), (0, 1, 1), (0, 1, 0)]
                for w in colors(len(c), proposed, xyz)
            )
            # Batch size affects speed only. Each clause excludes the whole answer class.
            chunk = list(islice(bad, 129))
            if not chunk:
                return proposed
            for w in chunk:
                solver.add_clause([v for (k, l), v in E.items() if w[k] == w[l]])
    return None


def patches(n):
    return [
        (a, b, n - a - b) for a in range(3, n - 3) for b in range(2, (n - a) // 2 + 1)
    ]


def small():
    rows = []
    for n in range(7, 14):
        parts = patches(n)
        for a, b, d in parts:
            assert ambiguous([0] * a + [1] * b + [2] * d) is None
        rows.append([n, parts])
    return rows


def run(times, inputs):
    mono = Counter(c[:3] for c in colors(14, PAID))
    assert set(mono) == {(k,) * 3 for k in range(3)}
    results = [verify(14, PAID, old) for old in [OLD, *[(e,) for e in OLD]]]
    root = Path(__file__).resolve().parents[2] / "artifacts" / "campaign54"
    old = json.loads((root / "forests.json").read_text())
    maxima = [
        [n, p, max(m for _, (m, *_) in rows)] for n, p, rows in old["by_equalities"]
    ]
    assert [z for n, p, z in maxima if p == 3 and n >= 7] == [9, 11, 13, 17, 19]
    assert [z for n, p, z in maxima if p == 2 and n >= 7] == [11, 13, 15, 19, 21]
    # Replay every anchored type in the compact range by actual split and deletion.
    census = []
    for (n, p), rows in old["compact"]:
        totals = Counter()
        for code, *_ in rows:
            G = graph(n, code)
            Q = verify(
                n,
                tuple(edge for edge in G if edge[1] >= p),
                tuple(edge for edge in G if edge[1] < p),
            )
            for P, I, X in Q["splits"]:
                totals[len(P), len(I), len(X)] += 1
                assert not any(s < (1 << len(P)) - 1 for s in X)
        census.append([n, p, len(rows), sorted(totals.items())])
    first = graph(9, 40240945452)
    F = verify(9, tuple(e for e in first if e != (0, 1)), ((0, 1),))
    assert F["splits"][2][-1] == [25, 38, 63]
    return {
        "triangle": results,
        "monochrome": sorted(mono.items()),
        "excluded": small(),
        "old_maxima": maxima,
        "old_compact": census,
        "rainbow": F,
    }
