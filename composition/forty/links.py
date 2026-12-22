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


def bridges(orig, seed, G, copies):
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
    axes = {x: i % 3 for i, x in enumerate(sorted(word(next(iter(G)))))}
    from mpmath import iv as I

    end = tuple(2 * sum(j == k for j in axes.values()) + 1 + 2 * k for k in range(3))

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

    @cache
    def cost(s, anchor):
        if not s or anchor == end:
            return (0, 0)
        start = tuple(t - 2 * sum(axes[x] == j for x in s) for j, t in enumerate(end))
        val = length(start, end)
        if anchor:
            val = (val + length(anchor, end) - length(anchor, start)) / 2
        u = 10**24 * val
        lo = int(u.a)
        assert lo <= u.a and u.b < lo + 2
        return lo, lo + 2

    def route(high, allowed, anchor=None):
        heap = [(0, 0, (x,), []) for x in sorted(seed)]
        seen = set()
        while heap:
            d, n, path, L = heappop(heap)
            x = path[-1]
            if x in orig - seed:
                return [d, n, path, L]
            if x in seen:
                continue
            seen.add(x)
            for y in sorted(G[x]):
                if allowed is not None and y[1] not in orders and y[1] not in allowed:
                    continue
                h = suffix(x, y)
                step = cost(word(y)[len(axes) - h :], anchor)
                heappush(heap, (d + step[high], n + 1, path + (y,), L + [step]))

    # For a fresh label per changed edge, condition on a second existing
    # copy. Keep the same anchor for the entire shortest-path problem.
    examples = {}
    for x in sorted(G):
        for y in sorted(G[x]):
            h = suffix(x, y)
            if h:
                examples.setdefault(word(y)[-h:], (x, y))
    controls = {s: cost(s, None) for s in examples}
    panel = []
    for extra in product(range(3), repeat=3):
        anchor = tuple(1 + 2 * (j + x) for j, x in enumerate(extra))
        prices = {s: cost(s, anchor) for s in examples}
        assert all(0 <= prices[s][0] <= controls[s][1] for s in prices)
        flips = [
            [s, t]
            for s in prices
            for t in prices
            if controls[s][1] < controls[t][0] and prices[t][1] < prices[s][0]
        ]
        paths = [[p, route(0, p, anchor), route(1, p, anchor)] for p in [None, *pairs]]
        panel.append([anchor, list(prices.values()), flips, paths])
    copies.append([[[s, e, controls[s]] for s, e in examples.items()], panel])
    return [[p, route(0, p), route(1, p)] for p in [None, *pairs]]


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
                    dup |= covered & mask
                    covered |= mask
                assert covered == full
                comps += 1
                if dup:
                    failed += 1
                    bad |= dup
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
    ]


def run(times, inputs):
    logs = []
    graphs = []
    copies = []

    def inspect(orig, seed, G, mode):
        if orig is None:
            for i, g in enumerate(graphs):
                logs[i][1] = restrict(g, mode)
            return
        if not mode:
            logs.append([[], None])
        if mode:
            graphs.append(G)
        logs[-1][0].append(bridges(orig, seed, G, copies))

    from mpmath import iv as I

    precision = I.dps
    try:
        I.dps = 55
        old = links.run(times, inputs, inspect)
    finally:
        I.dps = precision
    assert old["common"] == get("links")["common"]
    split = [set(p for p, *_ in r if p) for row, _ in logs for r in row if r]
    return dict(graphs=logs, copies=copies, common=sorted(set.intersection(*split)))
