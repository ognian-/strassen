"""Orbit compression for a rational clique cover of the middle meander graph."""

from collections import Counter

from .. import planar_pilot as p
from ..twentyseven.odd import bits
from .common import get


def data(n, matrix=None):
    states = [p.matching(p.dyck(t)) for t in p.trees(n)]
    mid = [t for t in states if p.loops(t, states[0]) * 2 == n + 1]
    ids = {t: i for i, t in enumerate(mid)}
    orbit = {}
    classes = []
    for i, t in enumerate(mid):
        if i in orbit:
            continue
        rel = set()
        for d in [1, -1]:
            for a in range(2 * n):
                h = tuple(
                    (a + d * t[d * (j - a) % (2 * n)]) % (2 * n) for j in range(2 * n)
                )
                rel.add(ids[h])
        for j in rel:
            orbit[j] = len(classes)
        classes.append(sorted(rel))
    ids2 = [i for i, t in enumerate(states) if t in ids]
    adj = (
        [sum(1 << j for j, t in enumerate(mid) if p.loops(t, w) == 1) for w in mid]
        if matrix is None
        else [
            sum(1 << j for j, h in enumerate(ids2) if matrix[i][h] == 1) for i in ids2
        ]
    )
    marks = [
        sum(1 << j for j in range(2 * n) if t[j] == (j + 1) % (2 * n)) for t in mid
    ]
    return mid, orbit, classes, adj, marks


def covers(n, orbit, classes, adj, marks, exact=True):
    full = (1 << (2 * n)) - 1
    sets = [
        sum(1 << i for i, r in enumerate(marks) if r >> j & 1) for j in range(2 * n)
    ]
    rows = {}

    def visit(path, cand, left):
        if not left or not exact:
            key = tuple(sorted(orbit[i] for i in path))
            rows.setdefault(key, path)
        if not cand or not left:
            return
        if exact:
            options = min((cand & sets[j] for j in bits(left)), key=int.bit_count)
        else:
            options = cand
        for i in bits(options):
            if not exact:
                cand ^= 1 << i
            visit(path + [i], cand & adj[i], left ^ marks[i])

    for j, c in enumerate(classes):
        i = c[0]
        visit(
            [i],
            adj[i] & sum(1 << h for h, r in orbit.items() if r >= j),
            full ^ marks[i],
        )
    return rows


def rank(rows):
    piv = {}
    for x in rows:
        while x:
            j = x.bit_length() - 1
            if j not in piv:
                piv[j] = x
                break
            x ^= piv[j]
    return len(piv)


def tree(adj):
    n = len(adj)
    q = [0]
    seen = 1
    children = [[] for _ in adj]
    for v in q:
        for i in bits(adj[v] & ~seen):
            q.append(i)
            seen |= 1 << i
            children[v].append(i)
    assert len(q) == n

    def dfs(x):
        yield x
        for t in children[x]:
            yield from dfs(t)

    order = list(dfs(0))
    for j in range(n // 2):
        s = [-1] * n
        for v in order[j : j + n // 2]:
            s[v] = 1
        z = s.copy()
        for v in q[::-1]:
            z[v] += sum(z[i] for i in children[v])
        assert z[0] == 0
        if all(z[1:]):
            return [j, Counter(z[1:])]
    raise AssertionError


def run(times, inputs):
    import json
    from fractions import Fraction
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..nine.matrix import build
    from .common import HERE

    n = 9
    full = [p.matching(p.dyck(t)) for t in p.trees(n)]
    N = len(full)
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "loops", HERE)],
            input=" ".join(map(str, [N, *(v for t in full for v in t)])).encode(),
        )
    rows = [raw[j : j + N] for j in range(0, len(raw), N)]
    assert len(rows) == N and N == 4862
    mid, orbit, classes, adj, marks = data(n, rows)
    examples = covers(n, orbit, classes, adj, marks)
    cert = json.loads((HERE / "cover9.json").read_text())
    weights = {tuple(sorted(orbit[j] for j in t)): Fraction(x) for t, x in cert}
    assert weights.keys() <= examples.keys() and min(weights.values()) > 0
    totals = [0] * len(classes)
    for k, t in examples.items():
        w = Fraction(1, 100000) + weights.get(k, 0)
        assert all(adj[i] >> j & 1 for i in t for j in t if i != j)
        assert sum(marks[i] for i in t) == (1 << 18) - 1
        for i in k:
            totals[i] += w
    assert totals == list(map(len, classes))
    value = len(examples) * Fraction(1, 100000) + sum(weights.values())
    assert value == 490
    ids = {t: i for i, t in enumerate(mid)}

    def equations():
        for d in (-1, 1):
            for a in range(18):
                perm = [
                    ids[tuple((a + d * t[d * (j - a) % 18]) % 18 for j in range(18))]
                    for t in mid
                ]
                for r in examples.values():
                    yield sum(1 << perm[j] for j in r)

    null = len(mid) - rank(equations())
    stars = [sum(1 << i for i, t in enumerate(marks) if t >> j & 1) for j in range(18)]
    assert null == 17 and rank(stars) == 18
    assert all(
        x.bit_count() == 490 and all(not x & adj[i] for i in bits(x)) for x in stars
    )

    def visit(x, idx, par):
        if idx == 18:
            if par:
                yield x.bit_count()
            return
        yield from visit(x, idx + 1, par)
        yield from visit(x ^ stars[idx], idx + 1, 1 - par)

    hist = Counter(visit(0, 0, False))
    assert hist[490] == 18
    # A perfect matching across complementary levels certifies the price outside.
    level = rows[0]
    graph = [[i for i, x in enumerate(r) if x == 1] for r in rows]
    assert all(level[i] + level[j] == 10 for i, r in enumerate(graph) for j in r)
    partners = {}

    def augment(i, seen):
        for j in graph[i]:
            if j not in seen:
                seen.add(j)
                if j not in partners or augment(partners[j], seen):
                    partners[j] = i
                    return True
        return False

    import sys

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(10000)
    try:
        for i, t in enumerate(level):
            if t < 5:
                assert augment(i, set())
    finally:
        sys.setrecursionlimit(old)
    assert len(partners) * 2 + len(mid) == N
    # For each ordered pair verify an extension to one loop.
    masks = []
    for r in rows:
        a = [0] * 10
        for i, x in enumerate(r):
            a[x] |= 1 << i
        masks.append(a)
    for i, r in enumerate(rows):
        assert all(masks[i][1] & masks[j][10 - x] for j, x in enumerate(r) if j != i)
    return dict(
        control=[v["unit"]["bill"] for v in get("odd")],
        vertices=N,
        middle=len(mid),
        edges=sum(map(len, graph)) // 2,
        inner=sum(v.bit_count() for v in adj) // 2,
        orbits=len(classes),
        patterns=Counter(map(len, examples)),
        support=len(weights),
        nullity=null,
        weights=sorted(hist.items()),
        tree=tree(adj),
        pairs=sorted(partners.items()),
        bill=N - 490 - len(partners),
    )
