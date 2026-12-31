"""Fair request prices on four rings, with disclosure after a fixed prefix."""

from functools import cache
from itertools import product

from ..fiftynine.ringshift import branches, family, mask, rise, strip

UNIT = 1 << 20
STOP = 20


@cache
def components(F):
    if 0 in F:
        return ((),)
    todo = list(F)
    result = []
    while todo:
        g = [todo.pop()]
        b = g[0]
        more = True
        while more:
            more = False
            for x in todo.copy():
                if x & b:
                    g.append(x)
                    b |= x
                    todo.remove(x)
                    more = True
        seq = sorted(rise(b), key=lambda j: -sum(x >> j & 1 for x in g))
        maps = {j: 1 << k for k, j in enumerate(seq)}
        result.append(tuple(sorted(sum(maps[i] for i in rise(x)) for x in g)))
    return tuple(sorted(result))


@cache
def choices(g):
    idx = {tuple(k for k, x in enumerate(g) if x >> j & 1): j for j in rise(mask(g))}
    return [tuple(components(B) for B in branches(g, j)) for j in idx.values()]


@cache
def best(G):
    if not G or not G[0]:
        return 0
    q = 40 * UNIT
    for i, g in enumerate(G):
        if i and g == G[i - 1]:
            continue
        rest = G[:i] + G[i + 1 :]
        for a, b in choices(g):
            v = best(tuple(sorted(rest + a))) + best(tuple(sorted(rest + b)))
            q = min(q, v)
    assert q % 2 == 0
    return UNIT + q // 2


@cache
def value(F):
    return best(components(F))


@cache
def roots(F):
    v = value(F)
    if not v:
        return 1 << STOP
    return sum(1 << j for j in rise(mask(F)) if action(F, j) == v)


@cache
def action(F, j):
    if not value(F):
        return 0
    a, b = branches(F, j)
    p = value(a) + value(b)
    assert p % 2 == 0
    return UNIT + p // 2


def data(p):
    rows = []
    for cuts in product(range(5), repeat=4):
        F = family(strip(cuts), p)
        rows.append((cuts, F, value(F), roots(F)))
    return rows


def moveprice(F, G):
    if not value(F) and not value(G):
        return (0, 0)
    # A decision must be made before learning the move. Disclosure
    # follows the first read, even when one side can already stop.
    both = value(F) + value(G)
    if roots(F) & roots(G):
        return (0, next(rise(roots(F) & roots(G))))
    if not value(F) or not value(G):
        return UNIT, next(rise((roots(F) | roots(G)) & ((1 << STOP) - 1)))
    return min((action(F, j) + action(G, j) - both, j) for j in rise(mask(F) | mask(G)))


PREFIX = (7, 12, 17, 6)


@cache
def after(F):
    H = [F]
    for j in PREFIX:
        H = [B for G in H for B in branches(G, j)]
    return H


def profile(rows):
    from ..fiftynine.ringshift import menu

    known = sum(v for _, _, v, _ in rows)
    blind = min((sum(action(F, i) for _, F, _, _ in rows), i) for i in range(20))
    names = menu([m for _, _, _, m in rows])
    moves = []
    for i in range(4):
        total = late = 0
        count = costly = 0
        worst = later = (-1, 0, 0)
        for k, (cuts, F, _, _) in enumerate(rows):
            if cuts[i] == 4:
                continue
            l = k + 5 ** (3 - i)
            G = rows[l][1]
            price, j = moveprice(F, G)
            total += price
            count += int(price > 0)
            future = sum(
                moveprice(A, B)[0] for A, B in zip(after(F), after(G), strict=True)
            )
            late += future
            costly += int(future > 0)
            worst = max(worst, (price, k, j))
            later = max(later, (future, k, l))
        moves.append([count, total, worst, costly, late, later])
    return {
        "types": len({f for _, f, _, _ in rows}),
        "mean": known,
        "blind": blind,
        "menu": names,
        "moves": moves,
    }


def levels():
    intervals = []
    top = 0
    for cuts in product(range(5), repeat=4):
        V = strip(cuts)
        assert len({x for x, y in V}) == 20
        for x, _ in V:
            p = 0
            for y, _ in V:
                d = x - y
                while d and d % 5 == 0:
                    p += 1
                    d //= 5
            top = max(top, p)
    assert top == 11

    @cache
    def tests(p):
        return tuple(family(strip(c), p) for c in product(range(5), repeat=4))

    p = 1
    while p <= top:
        F = tests(p)
        lo, hi = p, top + 1
        if tests(hi) == F:
            lo = hi
        while hi > lo + 1:
            mid = (lo + hi) // 2
            if tests(mid) == F:
                lo = mid
            else:
                hi = mid
        rows = [
            (c, f, value(f), roots(f))
            for c, f in zip(product(range(5), repeat=4), F, strict=True)
        ]
        intervals.append([p, lo, profile(rows), [[v, r] for _, _, v, r in rows]])
        assert all(
            bool(mask(f) & 64) == (c[1] >= 2 and (c[2] <= 2 or c[3] <= 2))
            for c, f, _, _ in rows
        )
        p = lo + 1
    assert intervals[-1][1] == top + 1
    return intervals


def run():
    return levels()
