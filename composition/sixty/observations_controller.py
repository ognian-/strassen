"""List-price and conditional memory under two external seam marks."""

from functools import cache
from itertools import product

from ..fiftynine.ringshift import family, solve, strip
from ..fiftyseven.choicesbase import past

SITES = (0, 1, 2, 8)
EXTRA = ((None, *range(10, 15)), (None, *range(15, 20)))


def residual(t, j):
    return (t >> j & 1, t >> (j + 8) & 1)


def price(t, m):
    if t in (0, 65535):
        return 0
    return 16 + sum(
        len({t >> y & 1 for y in range(16) if x & m == y & m}) > 1 for x in range(16)
    )


def types():
    history = past(59, "ringshift")["receiver"]
    chosen = history["acts"]
    assert chosen == [[0, 189, 785], [1, 189, 809], [2, 189, 852], [8, 190, 916]]
    keys = {}
    three = set()

    @cache
    def chart(points, extra):
        return sum(
            (solve((*extra, *(p for i, p in enumerate(points) if j >> i & 1)), 4) < 0)
            << j
            for j in range(16)
        )

    for c in product(range(5), repeat=4):
        P = strip(c)
        F = family(P, 4)
        if 263 not in F:
            continue
        for a, b in product(*EXTRA):
            ext = [x for x in (a, b) if x is not None]
            mask = sum(1 << j for j in ext)
            if any(mask & w == w for w in F):
                continue
            t = chart(tuple(P[i] for i in SITES), tuple(P[i] for i in ext))
            if b is None:
                three.add(t)
            keys.setdefault(t, []).append([*c, a, b])
    for _, _, _, t, a, b, _, _ in history["cases"]:
        v = sum(x << i for i, x in enumerate(t))
        assert v in three and (price(v, 7), price(v, 8)) == (a, b)
    assert len(three) == 3
    return chosen, keys


def campaign(keys):
    T = sorted(keys)

    def partition(H):
        d = {}
        for i in range(8):
            k = tuple(residual(t, i) for t in H)
            d.setdefault(k, []).append(i)
        return sorted(d.values())

    service = []
    for t in T:
        service.append(
            [t, len(keys[t]), keys[t][0], price(t, 7), price(t, 8), partition([t])]
        )
    menus = []
    for x in range(1, 1 << len(T)):
        F = [t for j, t in enumerate(T) if x >> j & 1]
        menus.append((x, partition(F)))

    @cache
    def need(cases, budget):
        if not cases:
            return ()
        i = cases & -cases
        return min(
            (
                (x, *need(cases ^ x, budget))
                for x, P in menus
                if i & x and x & cases == x and len(P) <= budget
            ),
            key=lambda q: (len(q), q),
            default=(0,) * (len(T) + 1),
        )

    frontier = []
    for k in range(1, 9):
        word = need((1 << len(T)) - 1, k)
        if 0 not in word:
            frontier.append([k, [[x, menus[x - 1][1]] for x in word]])
    return {"types": service, "blind": partition(T), "trade": frontier}


def run():
    acts, keys = types()
    return {
        "acts": acts,
        **campaign(keys),
        "reacquire": [reacquire(keys, i) for i in [189, 190]],
    }


def reacquire(keys, first):
    d, m = (8, 7) if first == 189 else (2, 8)
    kind = [x & m if first == 189 else x >> 3 for x in range(16)]

    def due(t, B):
        R = [j for j in range(16) if B >> kind[j] & 1]
        if len({t >> j & 1 for j in R}) == 1:
            return 0
        return len(R) + min(
            sum(len({t >> y & 1 for y in R if x & v == y & v}) > 1 for x in R)
            for v in (7, 8)
        )

    by_block = {
        s: sum(len(H) * due(t, s) for t, H in keys.items()) for s in range(1, 1 << d)
    }

    @cache
    def select(H, k):
        if not H:
            return (0, ())
        if k == 1:
            return (by_block[H], (H,))
        s = H
        best = None
        while s:
            if s & (H & -H):
                c, P = select(H ^ s, k - 1)
                v = (c + by_block[s], (s, *P))
                if best is None or v < best:
                    best = v
            s = (s - 1) & H
        return best

    n = 16 * sum(map(len, keys.values()))
    return [
        [k, b + n, P] for k in range(1, d + 1) for b, P in [select((1 << d) - 1, k)]
    ]
