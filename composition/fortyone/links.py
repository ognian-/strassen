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


def bridges(orig, seed, G, copies, quads):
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
                step = (
                    marginal
                    if anchor is not None
                    and (not anchor or isinstance(anchor[0], tuple))
                    else cost
                )(word(y)[len(axes) - h :], anchor)
                heappush(heap, (d + step[high], n + 1, path + (y,), L + [step]))

    # For a fresh label per changed edge, condition on a second existing
    # copy. Keep the same anchor for the entire shortest-path problem.
    # Charge a unit at the first use of a new order. Record
    # precisely which first orders remain optimal for each price.
    def buy(rate, first=None, formula=0):
        heap = [(0, 0, (x,), ()) for x in sorted(seed)]
        seen = set()
        while heap:
            d, n, path, purchases = heappop(heap)
            x = path[-1]
            if x in orig - seed:
                return [d, n, path, purchases]
            key = x, purchases
            if key in seen:
                continue
            seen.add(key)
            for y in sorted(G[x]):
                o = y[1]
                extra = int(o not in orders and o not in purchases)
                if extra and (
                    len(purchases) >= 2 or (first and not purchases and o != first)
                ):
                    continue
                h = suffix(x, y)
                s = word(y)[len(axes) - h :]
                price = cost(s, None)[0] if not formula else cost(s, formula)[0]
                heappush(
                    heap,
                    (
                        d + price + extra * rate,
                        n + 1,
                        path + (y,),
                        purchases + ((o,) if extra else ()),
                    ),
                )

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
    starts = sorted({o for p in pairs for o in p})
    menu = []
    for fee in (0, 10**24):
        for anchor in (None, next(tuple(t[0]) for t in panel if t[2])):
            trials = [[o, buy(fee, o, anchor)] for o in starts]
            val = buy(fee, None, anchor)
            assert val[0] == min(q[0] for o, q in trials if q)
            menu.append([fee, anchor, val, trials])
    # For planar controls place the very same suffixes on two axes.
    # Measure half of the exposed perimeter in central projection.
    axis = {x: i % 2 for i, x in enumerate(sorted(axes))}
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
    def marginal(s, anchors):
        if not s:
            return (0, 0)
        start = tuple(t - 2 * sum(axis[x] == j for x in s) for j, t in enumerate(end2))
        pts = tuple(sorted({start, *anchors}))
        val = (
            perimeter(tuple(sorted((*pts, end2)))) - perimeter(pts)
            if end2 not in pts
            else I.mpf(0)
        )
        w = val * 10**24
        low = max(0, int(w.a))
        assert w.a > low - 1 and w.b < low + 2
        return low, low + 2

    planar = []
    for anchors in [
        (),
        ((1, 9),),
        ((1, 9), (11, 3)),
        ((1, 9), (3, 13)),
        ((1, 9), (13, 1)),
    ]:
        vals = [(s, marginal(s, anchors)) for s in examples]
        planar.append(
            [
                anchors,
                vals,
                [
                    [p, route(0, p, anchors), route(1, p, anchors)]
                    for p in [None, *pairs]
                ],
            ]
        )
    quads.append(planar)
    copies.append(menu)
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
                            residual = 0
                            # Check every connected induced triple on
                            # the original graph containing this arc.
                            for third in queue:
                                if third in (src1, dst1):
                                    continue
                                T = {src1, dst1, third}
                                if not all(G[v] & T for v in T):
                                    continue
                                used = 0
                                for v in sorted(T):
                                    win = full
                                    for w in G[v] & T:
                                        win &= compare(v, w)
                                    if v == src1:
                                        win &= compare(v, dst1)
                                    residual |= win & used & rescued
                                    used |= win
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
    copies = []
    quads = []

    def inspect(orig, seed, G, mode):
        if orig is None:
            for i, g in enumerate(graphs):
                logs[i][1] = restrict(g, mode)
            return
        if not mode:
            logs.append([[], None])
        if mode:
            graphs.append(G)
        logs[-1][0].append(bridges(orig, seed, G, copies, quads))

    from mpmath import iv as I

    precision = I.dps
    try:
        I.dps = 55
        old = links.run(times, inputs, inspect)
    finally:
        I.dps = precision
    assert old["common"] == get("links")["common"]
    split = [set(p for p, *_ in r if p) for row, _ in logs for r in row if r]
    return dict(
        graphs=logs, copies=copies, quads=quads, common=sorted(set.intersection(*split))
    )
