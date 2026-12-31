"""Private prices on the two exceptional regular boxes of a 29-leaf installation."""

from itertools import product

from ..fiftynine._triangle import box, decode, subsets
from ..fiftynine.interior import placed
from ..fiftynine.planes import partitions
from ..fiftyseven.choicesbase import past


def triples():
    rows = []
    for k in range(4):
        K = (1 << k) - 1
        costs = []
        for s in product(range(3), repeat=3):
            L = [sum(1 << j for j, q in enumerate(s) if q == i) for i in range(3)]
            if len(set(L)) < 3:
                continue
            for A in range(8):
                B = A ^ K
                if any(v & A and v & B for v in L):
                    continue
                count = sum(
                    (8 >> (A ^ v).bit_count())
                    + (8 >> (B ^ v).bit_count())
                    - (8 >> (A | v | B).bit_count())
                    for v in L
                )
                costs.append((count, L, A, B))
        rows.append([k, len(costs), min(costs)])
    return rows


def switches(k):
    rows, cols = partitions()
    ordinary = list(product(rows, repeat=k))
    e, f = ordinary[:2]
    special = {
        e: tuple(map(decode, ("acd", "adf"))),
        f: tuple(map(decode, ("bcd", "bde"))),
    }
    choices = {}
    for a, h in product(ordinary, repeat=2):
        tile = cols if h == f or a == e else rows
        if a == h and a in special:
            tile = (*rows, next(x for x in special[a] if x in cols))
        for t in tile:
            if (
                h in special
                and t == special[h][0]
                or a in special
                and t == special[a][1]
            ):
                continue
            w = (t, *a, *h)
            choices[w] = tuple(subsets(x, 2)[0] for x in w)
    for o, (u, v) in special.items():
        for z in product(cols, repeat=k):
            l = (u, *z, *o)
            r = (v, *o, *z)
            overlap = [subsets(x & y, 2) for x, y in zip(l, r, strict=True)]
            if all(overlap):
                choices[l] = choices[r] = tuple(y[0] for y in overlap)
            else:
                for w in (l, r):
                    choices[w] = tuple(subsets(x, 2)[0] for x in w)
    n = 2 * k + 1
    assert len(choices) == 3**n + 2
    assert len(set(choices.values())) <= 3**n + 2 - 2 ** (k + 1)
    if k == 1:
        covered = 0
        for w in choices:
            covered |= box(w)
        assert covered.bit_count() == 729
    return choices


def run():
    old = next(r for r in past(59, "interior")["controllers"] if r["parents"] == 23)
    regular = set(sum((tuple(t) for t in partitions()), ()))
    off = [[p, w] for p, w in old["paths"] if any(decode(t) not in regular for t in w)]
    return {
        "triples": triples(),
        "paths": placed(switches(1)),
        "five": len(set(switches(2).values())),
        "unused": off,
    }
