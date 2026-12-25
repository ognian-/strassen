"""Frozen sector predictors, physical identities and prices in fifths."""

from collections import Counter, defaultdict
from functools import cache

from ..fiftythree.support import choose
from ..fiftytwo.learning import rows
from ..fortyseven.common import get
from ..thirtytwo.angles import reroot
from ..twentyeight.angles import fresh
from ._angles import KEY, groups, visible
from .common import past


@cache
def train():
    return [t for _, L in past(40, "angles") for t in rows(L)]


@cache
def rules(price):
    A = defaultdict(Counter)
    B = defaultdict(Counter)
    for k, z, x in train():
        A[k][x] += 1
        B[k, z][x] += 1
    base = {k: choose(R, price)[1] for k, R in A.items()}
    finer = {k: choose(R, price)[1] for k, R in B.items()}
    pay = [
        k
        for k, R in A.items()
        if 5
        * (
            choose(R, price)[0]
            - sum(choose(T, price)[0] for (x, y), T in B.items() if x == k)
        )
        > 2 * R.total()
    ]
    assert (
        pay == [KEY] and base[KEY] == -1 and finer[KEY, 3] == 1 and finer[KEY, 2] == -1
    )
    return base, finer


def known():
    small = set()
    full = set()
    for (root, _, _), L in past(40, "angles"):
        G = {}
        for pos in range(3):
            for i, p, q, a, b in (
                reroot(pos) if root else fresh(pos, 14, 28, regraft=True)
            ):
                G[pos, i, p, q] = frozenset(a), frozenset(b)
        for (pos, i, a, b, p, q, *z), n in L:
            view = (p, q, tuple(a), tuple(b))
            small.add(view)
            full.add((view, *G[pos, i, p, q]))
    return full, small


def observations(inputs):
    for group, R in get("sectors", inputs):
        for j, M in R:
            data = []
            for (i, p, q, a, b, G, D), (ntie, nshared, Z) in zip(
                groups(j), M, strict=True
            ):
                for t, v in zip(D, Z, strict=True):
                    (_, _, _, L, H), (k, z) = visible(i, p, q, a, b, G, t)
                    view = (p, q, L, H)
                    full = (view, frozenset(a + G), frozenset(b + G))
                    data.append(
                        (
                            (i, p, q, L, H),
                            full,
                            k,
                            z,
                            (v > 0) - (v < 0),
                            v,
                            ntie,
                            nshared,
                        )
                    )
            yield group, j, sorted(data)


def sets(inputs):
    full, small = known()
    for group, j, T in observations(inputs):
        masks = [[], [], []]
        for _, id, k, z, x, *_ in T:
            masks[0].append((k, z, x))
            if id not in full:
                masks[1].append((k, z, x))
            if id[0] not in small:
                masks[2].append((k, z, x))
            full.add(id)
            small.add(id[0])
        yield group, j, masks


def loss(a, x, price):
    return 5 * price if a is None else 10 * int(a != x)


def invoice(data, price):
    A, B = rules(price)
    before = after = 0
    paid = Counter()
    for k, z, x in data:
        a = A.get(k)
        before += loss(a, x, price)
        b = B.get((k, z)) if k == KEY else a
        if k == KEY:
            paid[z, x] += 1
        after += loss(b, x, price)
    known = sum(n for (z, x), n in paid.items() if z in (2, 3))
    positive = sum(n for (z, x), n in paid.items() if z == 3)
    unknown = sum(
        n * (loss(-1, x, price) - 5 * price - 2)
        for (z, x), n in paid.items()
        if z not in (2, 3)
    )
    terms = [
        2 * known,
        10 * positive - 4 * known,
        -20 * paid[3, -1],
        -10 * paid[3, 0],
        unknown,
    ]
    assert sum(terms) == before - after - 2 * paid.total()
    return [
        len(data),
        before,
        after,
        paid.total(),
        positive,
        paid[3, -1],
        paid[3, 0],
        paid.total() - known,
        sum(terms),
        terms,
    ]


def buckets(data, price, mode):
    A, B = rules(price)
    if mode == "largest":
        S = Counter(k for k, z, x in data if A.get(k) == -1)
        chosen = {min(S, key=lambda k: (-S[k], k))} if S else set()
    else:
        chosen = {KEY} if mode == "target" else set(A)
    out = defaultdict(list)
    for k, z, x in data:
        if k not in chosen and mode != "all":
            continue
        a = A.get(k)
        w = B.get((k, z))
        b = w if w in (-1, 1) or mode == "target" else a
        buy = w in (-1, 1) and (mode != "target" or z == 3)
        out[k, z, a, b, buy].append(x)
    return list(out.items())
