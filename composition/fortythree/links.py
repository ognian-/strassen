"""Paired label capacities and closure under every restricted priority."""

from itertools import combinations
from functools import cache
from collections import defaultdict, deque
from ..fortytwo.links import links, word, suffix
from .common import get


def routes(orig, seed, G, extensions, banned=None, first=None):
    if orig == seed:
        return []
    orders = {v[1] for v in orig}
    from mpmath import iv as I

    @cache
    def cost(mask):
        points = [(0, 0), (1, 0), (1, 2), (0, 2)]
        if mask == 15:
            return None

        def dist(a, b):
            z = I.sqrt((2 + sum(a)) * (2 + sum(b))) - sum(
                I.sqrt((2 * i + 1) * (2 * j + 1)) / 2 for i, j in zip(a, b)
            )
            return I.log(z + I.sqrt(z * z - 1))

        p = [v for i, v in enumerate(points) if mask >> i & 1]
        if len(p) < 2:
            return 0
        t = sum(dist(a, b) for a, b in combinations(p, 2)) / (2 if len(p) == 3 else 1)
        return int((t * 10**12).a)

    out = []
    for limit in [2, 3, 4]:
        seen = defaultdict(set)
        queue = deque([(v, (), 1, 1, [v]) for v in sorted(seed)])
        final = {}
        while queue:
            x, bought, a, b, path = queue.popleft()
            cells = seen[x, bought]
            if any(not (u & ~a or v & ~b) for u, v in cells):
                continue
            cells.add((a, b))
            if x in orig - seed:
                final.setdefault((bought[0], a, b), path)
                continue
            for y in sorted(G[x]):
                R = bought
                if y[1] not in orders and y[1] not in R:
                    if first is not None and not R and y[1] != first:
                        continue
                    if not R and y[1] == banned:
                        continue
                    if len(R) == limit:
                        continue
                    R = (*R, y[1])
                # Distinguish an operand change from an order/reload
                # change. Both carry the same anchor and suffix class.
                site = 1 << (1 + suffix(x, y) % 3)
                u, v = (a | site, b) if x[0] != y[0] else (a, b | site)
                queue.append((y, R, u, v, path + [y]))
        rows = []
        for (f, a, b), p in sorted(final.items()):
            if any(
                g == f and (a, b) != (u, v) and not (u & ~a or v & ~b)
                for g, u, v in final
            ):
                continue
            rows.append([f, a, b, p])
        bills = []
        for price in [
            t[0][0] for t in (extensions[0][2], extensions[-2][2], extensions[0][3])
        ]:

            def value(m):
                return price if m == 15 else cost(m)

            points = [[value(a), value(b), i] for i, (_, a, b, p) in enumerate(rows)]
            frontier = [
                t
                for t in points
                if not any(
                    (x < t[0] and y <= t[1] or x <= t[0] and y < t[1])
                    for x, y, _ in points
                )
            ]
            bills.append(
                [price, frontier, min(([x + y, i] for x, y, i in points), default=None)]
            )
        out.append(
            [limit, sum(map(len, seen.values())), rows, bills]
            if banned is None
            else [
                limit,
                [
                    [v, price, rows[price[1]] if price else None]
                    for v, _, price in bills
                ],
            ]
        )
    return out


def completion(G, priorities, rectangles):
    # Reconstruct the failed frozen component with the same two marked letters.
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    Q = [start]
    for v in Q:
        for w in sorted(G[v]):
            if word(w)[1::2] == (0, 20) and w not in Q:
                Q.append(w)
    assert len(Q) == 40
    S = set(Q)
    H = {v: set(G[v]) & S for v in Q}
    orders = sorted(set(tuple(x for x in p if x in word(start)) for p in priorities))

    @cache
    def beats(a, b):
        return sum(
            1 << j
            for j, p in enumerate(orders)
            if (tuple(p.index(i) for i in word(a)), a[0])
            < (tuple(p.index(i) for i in word(b)), b[0])
        )

    def counts():
        degrees = [len(H[v]) for v in Q]
        return [sum(degrees) // 2, sum(len(H[a] & H[b]) for a in Q for b in H[a]) // 6]

    def delta(a, b):
        return [i for i, (x, y) in enumerate(zip(word(a), word(b))) if x != y]

    def install(edges):
        for a, b in edges:
            H[a].add(b)
            H[b].add(a)

    def forced():
        return {
            (a, b)
            for v in Q
            for a, b in combinations(sorted(H[v]), 2)
            if b not in H[a] and beats(a, v) & beats(b, v)
        }

    startcounts = counts()
    extra = []
    if rectangles:
        extra = [
            (a, b)
            for a, b in combinations(sorted(Q), 2)
            if b not in H[a] and len(delta(a, b)) == 2
        ]
        for a, b in extra:
            i, j = delta(a, b)
            x, y = word(a)[i], word(a)[j]
            assert all(
                int(word(b)[k] == t) - int(word(a)[k] == t)
                == ((k == i) - (k == j)) * ((t == y) - (t == x))
                for k in range(5)
                for t in word(a)
            )
        install(extra)
    steps = []
    while E := forced():
        install(E)
        steps.append([len(E), counts()])
    # Check every priority directly on every vertex after closure.
    for p in orders:

        def score(v):
            return tuple(p.index(i) for i in word(v)), v[0]

        for v in Q:
            assert all(
                b in H[a]
                for a, b in combinations([u for u in H[v] if score(u) < score(v)], 2)
            )
    return [
        startcounts,
        len(extra),
        steps,
        counts(),
        sorted(
            (i, j)
            for i, a in enumerate(Q)
            for j, b in enumerate(Q)
            if j > i and b in H[a] - G[a]
        ),
        Q,
    ]


def run(times, inputs):
    logs = []
    graphs = []
    ext = get("diameter", inputs)["extensions"]

    def observe(orig, seed, G, mode):
        if orig is None:
            for i, g in enumerate(graphs[:2]):
                logs[i].append([completion(g, mode, b) for b in (False, True)])
            return
        if mode:
            graphs.append(G)
        else:
            logs.append([])
        logs[-1].append(routes(orig, seed, G, ext))

    from mpmath import iv as I

    old = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, observe)
    finally:
        I.dps = old
    return logs
