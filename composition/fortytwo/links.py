"""Shortest bridges, charge for transport and restrictions of the common order."""

from heapq import heappop, heappush
from itertools import combinations, product
from collections import defaultdict, Counter
from functools import cache
from ..thirtyeight import links
from ..thirtynine.common import get


def word(v):
    _, p, d = v
    return p[:d] + (0,) + p[d:]


def suffix(v, w):
    a, b = word(v), word(w)
    return next((i for i, (x, y) in enumerate(zip(a[::-1], b[::-1])) if x != y), 0)


def bridges(orig, seed, G):
    if orig == seed:
        return []
    orders = {v[1] for v in orig}
    spare = sorted({v[1] for v in G} - orders)

    def walk(buy):
        q = sorted(seed)
        seen = set(q)
        for v in q:
            if v in orig - seed:
                return True
            for w in G[v] - seen:
                if w[1] in orders or w[1] in buy:
                    q.append(w)
                    seen.add(w)
        return False

    assert not walk([]) and not any(walk([x]) for x in spare)
    pairs = [p for p in combinations(spare, 2) if walk(p)]
    axes = sorted(word(next(iter(G))))
    from mpmath import iv as I

    @cache
    def length(a, b):
        if a == b:
            return I.mpf(0)

        def root(x):
            return I.sqrt(I.mpf(x) / 2)

        d = root((2 + sum(a)) * (2 + sum(b))) / I.sqrt(2) - sum(
            root(x) * root(y) for x, y in zip(a, b, strict=True)
        )
        return I.log(d + I.sqrt(d * d - 1))

    axis = {x: i % 2 for i, x in enumerate(axes)}
    end2 = tuple(2 * sum(j == k for j in axis.values()) + 1 + 2 * k for k in range(2))

    def klein(a):
        return [I.sqrt(I.mpf(x) / (2 + sum(a))) for x in a]

    @cache
    def perimeter(points):
        if len(points) == 2:
            return length(*points)
        total = I.mpf(0)
        for a, b in combinations(points, 2):
            (x, y), (u, v) = map(klein, (a, b))
            signs = set()
            for c in points:
                if c in (a, b):
                    continue
                g, h = klein(c)
                det = (g - x) * (v - y) - (h - y) * (u - x)
                assert det > 0 or det < 0
                signs.add(det > 0)
            if len(signs) == 1:
                total += length(a, b)
        return total / 2

    @cache
    def charge(points):
        if len(points) < 2:
            return 0, 0
        val = perimeter(points) * 10**24
        z = int(val.a)
        assert val.b < z + 2
        return z, z + 2

    def search(reuse, high):
        heap = [(0, 0, (x,), (), (), ()) for x in sorted(seed)]
        seen = set()
        first = {}
        while heap:
            d, n, path, S, bought, labels = heappop(heap)
            x = path[-1]
            key = x, S, bought
            if key in seen:
                continue
            seen.add(key)
            if x in orig - seed:
                first.setdefault(bought[0], (d, n, path, labels))
                continue
            for y in sorted(G[x]):
                R = bought
                if y[1] not in orders and y[1] not in R:
                    R = (*R, y[1])
                    if not any(set(R) <= set(p) for p in pairs):
                        continue
                h = suffix(x, y)
                t = word(y)[len(axes) - h :]
                site = tuple(
                    z - 2 * sum(axis[v] == j for v in t) for j, z in enumerate(end2)
                )
                T = tuple(sorted(set(S) | {site, end2}))
                if reuse:
                    # Stored cost is the price of the accumulated set.
                    bill = charge(T)[high]
                else:
                    bill = d + charge(T)[high]
                    T = ()
                heappush(heap, (bill, n + 1, path + (y,), T, R, labels + (site,)))
        return [len(seen), sorted(first.items()), min(first.values())]

    return [[search(reuse, hi) for hi in (0, 1)] for reuse in (False, True)]


def restrict(G, priorities):
    # Freeze two disjoint internal blocks. Restrict each
    # connected component independently, including operand-only changes.
    letters = set(word(next(iter(G))))
    counts = Counter(tuple(x for x in p if x in letters) for p in priorities)
    local = list(counts)
    full = (1 << len(local)) - 1

    @cache
    def wins(a, b):
        return sum(1 << j for j, p in enumerate(local) if p.index(a) < p.index(b))

    def compare(v, w):
        for a, b in zip(word(v), word(w)):
            if a != b:
                return wins(a, b)
        return full if v[0] < w[0] else 0

    comps = 0
    bad = 0
    failed = 0
    first = None

    repairs = []
    n = len(letters)
    for i, j, k, l1 in combinations(range(1, n), 4):
        d = [i, j, k, l1]
        by = defaultdict(set)
        for v in G:
            p = word(v)
            by[p[i:j], p[k:l1]].add(v)
        for (head, end), S in sorted(by.items()):
            rest = S.copy()
            while rest:
                src = min(rest)
                queue = [src]
                rest.remove(src)
                covered = dup = 0
                rows = []
                for v in queue:
                    mask = full
                    for w in sorted(G[v] & S):
                        mask &= compare(v, w)
                        if w in rest:
                            rest.remove(w)
                            queue.append(w)
                    if mask:
                        rows.append((v, mask))
                    assert not dup & mask
                    dup |= covered & mask
                    covered |= mask
                assert covered == full
                comps += 1
                if dup:
                    failed += 1
                    bad |= dup
                    for src1, dst1 in product(sorted(queue), repeat=2):
                        if dst1 == src1 or dst1 in G[src1]:
                            continue
                        lose = next((m for v, m in rows if v == src1), 0) & compare(
                            dst1, src1
                        )
                        rescued = dup & lose
                        if rescued:
                            repaired = sum(
                                c
                                for i, c in enumerate(counts.values())
                                if rescued >> i & 1
                            )

                            # On the rescued orders this arc is increasing.
                            # A connected induced restriction fails iff some
                            # vertex has two better nonadjacent neighbours.
                            residual = 0
                            witnesses = []

                            def adj(v):
                                return (G[v] & S) | (
                                    {dst1}
                                    if v == src1
                                    else {src1}
                                    if v == dst1
                                    else set()
                                )

                            for v in sorted(queue):
                                for a, b in combinations(sorted(adj(v)), 2):
                                    if b in adj(a):
                                        continue
                                    lose = rescued & compare(a, v) & compare(b, v)
                                    if lose & ~residual:
                                        witnesses.append([a, v, b, lose])
                                    residual |= lose
                            repairs.append(
                                [
                                    src1,
                                    dst1,
                                    repaired,
                                    sum(
                                        c
                                        for i, c in enumerate(counts.values())
                                        if residual >> i & 1
                                    ),
                                    witnesses,
                                ]
                            )
                    if first is None:
                        k = (dup & -dup).bit_length() - 1
                        first = [
                            d,
                            head,
                            end,
                            local[k],
                            [v for v, m in rows if m >> k & 1][:2],
                            len(queue),
                        ]
    return [
        comps,
        failed,
        len(local),
        sum(n for i, n in enumerate(counts.values()) if bad >> i & 1),
        first,
        repairs,
    ]


def run(times, inputs):
    logs = []
    graphs = []

    def inspect(orig, seed, G, mode):
        if orig is None:
            for i, g in enumerate(graphs):
                logs[i][1] = restrict(g, mode)
            return
        if not mode:
            logs.append([[], None])
        if mode:
            graphs.append(G)
        logs[-1][0].append(bridges(orig, seed, G))

    from mpmath import iv as I

    precision = I.dps
    try:
        I.dps = 55
        old = links.run(times, inputs, inspect)
    finally:
        I.dps = precision
    assert old["common"] == get("links")["common"]

    failed = [
        {(tuple(word(v)), tuple(word(w))) for v, w, n, _, _ in t[-1] if n == t[3]}
        for r, t in logs
        if t[3]
    ]
    clean = [
        {
            (tuple(word(v)), tuple(word(w)))
            for v, w, n, b, _ in t[-1]
            if n == t[3] and not b
        }
        for r, t in logs
        if t[3]
    ]
    return dict(
        graphs=logs,
        common=sorted(set.intersection(*failed)),
        clean=sorted(set.intersection(*clean)),
    )
