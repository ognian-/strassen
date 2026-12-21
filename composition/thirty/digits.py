"""One fixed first panel and six independently installed second panels."""

from ..twentynine.digits import (
    certificate,
    combinations,
    d,
    defaultdict,
    lru_cache,
    minimal,
)
from .common import old


@lru_cache(maxsize=256)
def measure(signals, tag):
    by = defaultdict(list)
    for k in tag:
        for i, (f, t) in enumerate(signals[k]):
            by[f].append(
                (i, d.encode(t), [d.encode(signals[k][i ^ b][1]) for b in d.ARMS])
            )
    pairs = [set() for _ in d.ARMS]
    for g in by.values():
        for (i, x, a), (j, y, r) in combinations(g, 2):
            for t, b in enumerate(d.ARMS):
                if not (i ^ j) & b and a[t] != r[t]:
                    pairs[t].add((x ^ y) | ((a[t] ^ r[t]) << 132))
    return [minimal(z) for z in pairs]


def run(times, inputs):
    data, tables = d.read(d.get("digits"))
    out = []
    base = (1 << 132) - 1
    for prior in old("digits"):
        edges = [set() for _ in d.ARMS]
        for x, pair in enumerate(zip(*tables)):
            if not x:
                continue
            for ids in data[3]:
                signals = tuple(
                    tuple(d.prev.signals(stack, al))
                    for stack in (d.prev.expand(side, ids) for side in pair)
                    for al in (False, True)
                )
                for col, current in zip(
                    edges, measure(signals, tuple(prior["tag"])), strict=True
                ):
                    col.update(current)
        sets = list(map(minimal, edges))
        shared = certificate({(x & base) | (x >> 132) for col in sets for x in col})
        assert list(shared[0]) == prior["menus"][2][0]
        allrows = [
            (x & base) | ((x >> 132) << (132 * (1 + i)))
            for i, col in enumerate(sets)
            for x in col
        ]
        unique = distinct(allrows)
        free = [certificate([x >> 132 for x in col])[1] for col in sets]
        assert all(g for g in free)
        # When just the worst read count is paid, any first read may be
        # retained across all arms. The pure post-edit price remains a control.
        out.append(
            dict(
                shared=shared[1],
                separate=unique,
                post=free,
                common_post=certificate([x >> 132 for col in sets for x in col])[1],
            )
        )
    return out


def distinct(rows):
    from ..twentyeight.common_digits import bits

    g = minimal(rows)
    base = (1 << 132) - 1

    @lru_cache(maxsize=200000)
    def cost(t):
        if not t:
            return 0, 0
        # Branch on the shortest clause after removal of dominated columns.
        inv = defaultdict(int)
        for j, x in enumerate(t):
            for i in bits(x):
                inv[i] |= 1 << j
        keep = 0
        for i in sorted(inv, key=lambda i: -inv[i].bit_count()):
            if not any(
                inv[i] & inv[j] == inv[i]
                for j in bits(keep & t[(inv[i] & -inv[i]).bit_length() - 1])
            ):
                keep |= i
        forced = 0
        for x in t:
            y = x & keep
            if not y & (y - 1):
                forced |= y
        if forced:
            n, w = cost(minimal(x & keep for x in t if not x & forced))
            return n + forced.bit_count(), w | forced
        if any(x & ~keep for x in t):
            return cost(minimal(x & keep for x in t))
        return min(
            (n + 1, w | i)
            for i in bits(t[0])
            for n, w in [cost(tuple(x for x in t if not x & i))]
        )

    def post(edges):
        w = 0
        for j in range(1, 7):
            a = 132 * j
            col = minimal((x >> a) & base for x in edges if (x >> a) & base)
            w |= cost(col)[1] << a
        return w

    best = post(g)
    seen = {}

    def visit(t, path):
        nonlocal best
        if seen.get(t, 999) <= path.bit_count():
            return
        seen[t] = path.bit_count()
        lower = post([x for x in t if not x & base])
        if (path | lower).bit_count() >= best.bit_count():
            return
        weights = defaultdict(int)
        for x in t:
            for i in bits(x & base):
                weights[i] += 1000 // x.bit_count()
        if not weights:
            best = path | lower
            return
        i = max(weights, key=weights.get)
        visit(tuple(x for x in t if not x & i), path | i)
        visit(tuple(x & ~i for x in t), path)

    visit(g, 0)
    assert all(x & best for x in rows)
    return [g, best.bit_count(), best]
