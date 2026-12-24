"""A path of active exchanges on the binary matrix tensor."""

from functools import cache
from itertools import chain, combinations, product

from ..fiftyone.persistent import children, cut, host, indices, orbit, profile

A = (4, 11, 13, 17, 18)
B = (19, 22, 23, 24, 25, 29, 30)
O = tuple(i for i in range(40) if i not in A + B)


@cache
def block(n, i):
    return tuple(
        (
            a << (12 * i),
            b,
            sum(1 << (j % 4 + 4 * i + 4 * n * (j // 4)) for j in indices(c)),
        )
        for a, b, c in host()
    )


def pair(n, i, G, p, swaps=0):
    l, r = [], []
    for j, (k, e) in enumerate(zip(G, p, strict=True)):
        x, b, y = block(n, i)[k]
        a, _, c = block(n, i + 1)[k]
        if e == 1:
            y ^= c
            a ^= x
        if e == -1:
            x ^= a
            c ^= y
        u, v = (x, b, y), (a, b, c)
        if swaps >> j & 1:
            u, v = v, u
        l.append(u)
        r.append(v)
    return tuple(sorted(l)), tuple(sorted(r))


@cache
def winners(t):
    q, _ = orbit(t)
    m = min(map(len, q))
    return tuple(sorted(x for x in q if len(x) == m))


@cache
def three(n, t):
    sh = (4 * n, 3, 4)
    ans = []
    for d in (1, 2):
        s, u = cut(sh, t, d)
        v = {w for q in winners(u) for w in winners(cut(s, q, 3 - d)[1])}
        m = min(map(len, v))
        ans.append(tuple(sorted(w for w in v if len(w) == m)))
    ans.append(winners(cut(s, u, 1)[1]))
    return tuple(ans)


def costs(n, t):
    return tuple(len(g[0]) for g in three(n, t))


def prices(G, p, swaps=0):
    l, r = pair(2, 0, G, p, swaps)
    together = costs(2, tuple(sorted(l + r)))
    apart = tuple(x + y for x, y in zip(costs(2, l), costs(2, r)))
    return together, apart


PA = (0, 1, -1, 1, 1)
PB = (0, 0, 0, 0, 1, 0, -1)


def segments(n):
    for i in range(n):
        yield ("O", i), tuple(block(n, i)[j] for j in O)
        for t, (G, pattern) in enumerate(((B, PB), (A, PA))):
            tag = "BA"[t]
            if i % 2 == t and i + 1 < n:
                l, r = pair(n, i, G, pattern)
                yield (tag + "2", i), tuple(sorted(l + r))
            elif i == 0 or (i == n - 1 and i % 2 == t):
                yield (tag, i), tuple(block(n, i)[j] for j in G)


def project(n, t, path):
    s = (4 * n, 3, 4)
    for d in path:
        s, t = cut(s, t, d)
    return s, t


def allstates(n, t, path):
    if len(path) < 2:
        return set(orbit(project(n, t, path)[1])[0])
    out = set()
    for d in [1, 2]:
        s, x = project(n, t, [d])
        for v in orbit(x)[0]:
            out.update(orbit(cut(s, v, 3 - d)[1])[0])
    return out


def audit(n):
    sectors = list(segments(n))
    out = []
    for path in [[], [1], [2], [1, 2]]:
        records = []
        values = []
        anchor = tuple(chain.from_iterable(t for (tag, _), t in sectors if tag == "O"))
        sh, base = project(n, anchor, path)
        assert tuple(children(base)) == ()
        assert profile(sh, base) == [[len(base) // n] * n, [len(base)], [len(base)]]
        for (tag, i), t in sectors:
            reachable = allstates(n, t, path)
            values.append({x for v in reachable for x in v})
            if tag == "O":
                assert len(reachable) == 1
                continue
            ok = 0
            for v in reachable:
                test = base + v
                ok += profile(sh, test) == [
                    sorted(
                        [len(base) // n] * (n - len(tag))
                        + [len(base) // n * len(tag) + len(v)]
                    ),
                    [len(test)],
                    [len(test)],
                ]
            records.append([tag, i, len(reachable), len(values[-1]), ok])
        for u, v in combinations(values, 2):
            assert not any(
                sum(i == j for i, j in zip(x, y)) >= 2 for x, y in product(u, v)
            )
        out.append([path, records])
    return out


def edge_cases(G, p):
    from collections import Counter

    stats = Counter()
    for alt in product([0, 1, -1], repeat=len(G)):
        if next((x for x in alt if x), 0) == -1:
            continue
        u, v = prices(G, alt)
        if v[2] > u[2]:
            flips = [
                s
                for s in range(1 << len(G))
                if all(x or not s >> i & 1 for i, x in enumerate(alt))
            ]
            assert any(prices(G, alt, s)[1][2] == u[2] for s in flips)
            stats[sum(bool(x) for x in alt)] += 1
    return [
        sorted(stats.items()),
        [
            [s, prices(G, p, s)]
            for s in range(1 << len(G))
            if all(x or not s >> i & 1 for i, x in enumerate(p))
        ],
    ]


def residual(G, p):
    left, right = pair(2, 0, G, p)
    records = []
    for path in [[], [1], [2], [1, 2]]:

        def leak(t, path=path):
            (_, k, h), v = project(2, t, path)
            rows = [0] * (k * h)
            for x, b, c in v:
                for i, j, z in product(indices(x), indices(b), indices(c)):
                    if i // (4 * k) != (z % 8) // 4:
                        rows[j] ^= 1 << (i * h * 8 + z)
            return rows

        rows = leak(left)
        assert rows == leak(right)
        basis = {}
        for w in rows:
            while w:
                if w.bit_length() not in basis:
                    basis[w.bit_length()] = w
                    break
                w ^= basis[w.bit_length()]
        records.append([path, len(basis), sum(x.bit_count() for x in rows)])
    return records


def witness(G, p):
    l, r = pair(2, 0, G, p)
    l, r = (project(2, t, [1, 2])[1] for t in (l, r))
    start = tuple(sorted((x, bit) for bit, s in enumerate((l, r), 1) for x in s))
    seen = {start: []}
    adj = {}
    q = [start]
    for v in q:
        adj[v] = []
        for i, j in combinations(range(len(v)), 2):
            (x, a), (y, b) = v[i], v[j]
            for _, out in children((x, y)):
                u = tuple(
                    sorted(
                        v[:i]
                        + v[i + 1 : j]
                        + v[j + 1 :]
                        + tuple((z, a | b) for z in out)
                    )
                )
                adj[v].append((u, not a & b))
                if u not in seen:
                    seen[u] = seen[v] + [[x, a, y, b]]
                    q.append(u)
    best = min(map(len, q))
    assert best == prices(G, p)[0][2]
    walks = {v: set() for v in q}
    walks[start].add((0, None, 0))
    for v in sorted(q, key=len, reverse=True):
        for u, cross in adj[v]:
            for depth, first, count in walks[v]:
                walks[u].add(
                    (
                        depth + 1,
                        depth if cross and first is None else first,
                        count + cross,
                    )
                )
    stages = []
    for t in q:
        if len(t) == best:
            stages.extend(walks[t])
    assert stages and min(z[2] for z in stages) == 1
    return {
        "start": start,
        "finish": seen[min(q, key=len)],
        "states": len(q),
        "paths": sorted(set(stages)),
        "latest": max(z[1] for z in stages),
    }


def run(times, inputs):
    log = [audit(n) for n in (1, 2, 3, 4, 5)]
    for case in log:
        for path, entries in case:
            assert all(a == b for _, _, a, _, b in entries)
    tests = []
    for key, p in [(A, PA), (B, PB)]:
        tests.append(
            {
                "indices": key,
                "exchange": p,
                "flips": edge_cases(key, p),
                "residual": residual(key, p),
                "path": witness(key, p),
            }
        )
    return {
        "proof": log,
        "pairs": tests,
        "control": residual((16,), (1,)),
        "control_prices": prices((16,), (1,)),
    }
