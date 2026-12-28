"""Public cap-one selectors with physical intermediates and closed transitions."""

from functools import cache
from itertools import combinations

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from ..fiftyfive.selectorbank import JOINT, ORDER, edits, frequencies, update

PAIRS = {JOINT: 36, ORDER: 34}
PIN = [19, 3, 70, 476, 508, 273, 473, 35, 376, 99, 248, 441, 289, 271, 391, 38]


def bits(v):
    while v:
        t = v & -v
        yield t.bit_length() - 1
        v ^= t


def instance(s):
    f = {x: (d & PAIRS[s]) for x, d, _ in frequencies(s)}
    t = {x: [] for x in sorted(f)}
    for _, col in edits():
        for x, row in t.items():
            y = col[x]
            row.append(y if y in t else -1)
    return f, t


def conflicts(f, t, p):
    g = {
        x: sum(1 << y for y, b in f.items() if f[x] and b and f[x] ^ b == p) for x in t
    }
    out = [g]
    # Preimage of each forbidden edge. An illegal successor contributes nothing.
    look = []
    for col in zip(*t.values(), strict=True):
        inv = {}
        for x, y in zip(t, col, strict=True):
            if y >= 0:
                inv[y] = inv.get(y, 0) | (1 << x)
        look.append(inv)
    while True:
        new = g.copy()
        for inv in look:
            # For each possible successor first collect all old conflicts
            # in its image, then scatter back through predecessor fibres.
            pairs = 0
            for y in inv:
                pairs |= 1 << y
            for y, a in inv.items():
                m = g[y] & pairs & ((1 << y) - 1)
                if not m:
                    continue
                q = sum(inv[j] for j in bits(m))
                for i in bits(a):
                    new[i] |= q
                for i in bits(q):
                    new[i] |= a
        if new == g:
            return out
        g = new
        out.append(g)


def images(v, t):
    for dst in zip(*(t[x] for x in bits(v)), strict=True):
        yield sum(1 << y for y in set(dst) if y >= 0)


def replay(t, g, bs, part=False):
    a = 0
    unions = {}
    for i, w in enumerate(bs):
        if part:
            assert not w & a
        for j in bits(w):
            assert not g[j] & w
            unions[j] = unions.get(j, 0) | (1 << i)
        a |= w
    assert a == sum(1 << x for x in t)
    contents = []
    for v in bs:
        for img in images(v, t):
            by = (1 << len(bs)) - 1
            for j in bits(img):
                by &= unions[j]
            assert by
        contents.append(list(bits(v)))
    return contents


def closed(t, g, part=False):
    I = sum(1 << x for x in t)
    compatible = {x: I ^ g[x] for x in t}

    def blocks(a, b):
        for x in bits(a):
            y = b | (1 << x)
            yield y
            a ^= 1 << x
            yield from blocks(a & compatible[x], y)

    states = {v: j + 1 for j, v in enumerate(blocks(I, 0))}
    contains = {x: set() for x in t}
    for v, i in states.items():
        for x in bits(v):
            contains[x].add(i)

    @cache
    def larger(v):
        return sorted(set.intersection(*(contains[x] for x in bits(v))))

    F = WCNF()
    for x in t:
        ids = sorted(contains[x])
        F.append(ids)
        if part:
            for a, b in combinations(ids, 2):
                F.append([-a, -b])
    for v, i in states.items():
        if v.bit_count() == 1:
            continue
        for d in sorted(set(images(v, t))):
            if d.bit_count() > 1 and v & d != d:
                F.append([-i, *larger(d)])
    for i in states.values():
        F.append([-i], weight=1)
    with RC2(F, solver="cadical195", adapt=True) as opt:
        used = set(opt.compute())
        chosen = [v for v, i in states.items() if i in used]
        assert len(chosen) == opt.cost
    return len(states), len(F.hard), replay(t, g, chosen, part)


def greedy(g):
    h = {x: 0 for x in g}
    cells = {}
    while h:
        x = max(h, key=lambda t: (h[t].bit_count(), g[t].bit_count()))
        mask = h.pop(x)
        bit = (mask + 1) & ~mask
        cells[bit] = cells.get(bit, 0) | (1 << x)
        for y in bits(g[x]):
            if y in h:
                h[y] |= bit
    return list(cells.values())


def lower(s, g):
    if s == ORDER:
        a = sum(1 << i for i in g)
        c = []
        while a:
            i = max(bits(a), key=lambda j: g[j].bit_count())
            c.append(i)
            a &= g[i]
        assert len(c) > 32
        return [c, []]
    assert all(g[x] >> y & 1 for x, y in combinations(PIN, 2))
    owners = {x: i for i, x in enumerate(PIN)}
    forced = []
    while True:
        n = len(owners)
        for x in g:
            if x in owners:
                continue
            u = set(range(16)) - {j for y, j in owners.items() if g[x] >> y & 1}
            if not u:
                return [PIN, forced + [[x, -1]]]
            if len(u) == 1:
                owners[x] = u.pop()
                forced.append([x, owners[x]])
        assert n < len(owners)


def literal(t, diffs):
    # Every old dependency admits two legal histories differing there alone.
    for i in range(9):
        frontier = {(x, x ^ (1 << i)) for x in t if x ^ (1 << i) in t}
        for depth in (1, 2):
            frontier = {
                (a, b)
                for x, y in frontier
                for a, b in zip(t[x], t[y], strict=True)
                if a != b and a >= 0 and b >= 0
            }
            hit = 0
            for a, b in frontier:
                hit |= a ^ b
            want = sum(
                1 << j
                for j in range(9)
                if (update(update(1 << j)) if depth == 2 else update(1 << j)) >> i & 1
            )
            assert hit == want
    best = {}
    for k in range(1, 512):
        if not all(d & k for d in diffs):
            continue
        m = update(k)
        r = update(m).bit_count()
        setup = r + 9 * (k != 511) + (1 << (k.bit_count() - 1))
        v = [setup, r, k, m, update(m)]
        best[r] = min(v, best.get(r, v))
    return sorted(
        v for r, v in best.items() if all(w[0] > v[0] for t, w in best.items() if t < r)
    )


def study(s):
    f, t = instance(s)
    gs = conflicts(f, t, PAIRS[s])
    g = gs[2]
    allowed = sorted(
        set(range(1, 512)) - {x ^ y for x, v in g.items() for y in bits(v)}
    )
    assert {1, 2, 3} <= set(allowed)
    # Any three independent allowed differences would have every nonzero XOR allowed.
    for x, y, z in combinations(allowed, 3):
        assert (x ^ y) == z or not {x ^ y, x ^ z, y ^ z, x ^ y ^ z} <= set(allowed)
    cover = greedy(g)
    for v in cover:
        assert all(not g[x] & v for x in bits(v))
        for w in set(images(v, t)):
            assert all(not gs[1][x] & w for x in bits(w))
    lower_bound = lower(s, g)
    assert len(cover) <= (32 if s == JOINT else 64)
    D = {x ^ y for x, v in gs[0].items() for y in bits(v)}
    a = closed(t, gs[-1])
    b = closed(t, gs[-1], True)
    persistent = next(
        (x, y) for x, v in gs[0].items() for y in bits(v) if (x ^ y).bit_count() == 1
    )
    return {
        "words": len(f),
        "edges": [sum(v.bit_count() for v in h.values()) // 2 for h in gs],
        "cover": a,
        "partition": b,
        "two": [lower_bound, [list(bits(v)) for v in cover], allowed],
        "literal": literal(t, D),
        "persistent": persistent,
    }


def run(times, inputs):
    return {s: study(s) for s in PAIRS}
