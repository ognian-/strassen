"""Blind presentation of the two Catalan charts."""

from collections import Counter
from functools import cache
from itertools import combinations
from random import Random

from ..fiftythree.support import newshape

KEY = ((3, 0), (2, 0))
CONTROLS = (0, 1, 18, 20)
BRANCHES = (*CONTROLS, *range(21, 242))


@cache
def base(parity):
    return tuple(newshape(3, parity))


def edit(F):
    @cache
    def move(z):
        return sum(1 << j for i, j in enumerate(F) if z >> i & 1)

    return move


def before(j):
    F = list(range(16))
    if j // 2:
        x, y = list(combinations(range(16), 2))[j // 2 - 1]
        F[x], F[y] = F[y], F[x]
    return F


def eligible(F):
    f = edit(F)
    _, _, _, L, R = base(0)[0]
    a = max(map(f, L - R))
    b = max(map(f, R - L))
    blocks = sorted(map(f, [960, 1076]))
    return next((z for z in blocks if (a | b) & z == a | b), None)


@cache
def choices():
    Y = []
    rng = Random(54111)
    r = 0
    while len(Y) < 32:
        F = list(range(16))
        rng.shuffle(F)
        if eligible(F):
            Y.append((r, F))
        r += 1
    return Y


def selected(kind):
    if kind == "controls":
        return CONTROLS
    if kind == "exchange":
        return tuple(range(21, 242))
    assert kind == "ordered"
    return tuple(range(242, 306))


def groups(j):
    fix = j >= 242
    F = choices()[(j - 242) // 2][1] if fix else before(j)
    f = edit(F)
    for i, p, q, L, R in base(j % 2):
        a, b = sorted(map(f, L - R)), sorted(map(f, R - L))
        G = sorted(map(f, L & R))
        if fix:
            first = next(y for y in G if y.bit_count() == 1 and not (y & f(960 | 1076)))
            t = eligible(F)
            assert t in G and a[1] & t == a[1] and b[1] & t == b[1]
            G = [first, t, *[z for z in G if z not in (first, t)]]
        else:
            Random(33300 + i).shuffle(G)
        D = sorted([z for z in G[1:] if z.bit_count() == G[1].bit_count()])
        if len(D) > 1:
            yield i, p, q, a, b, G, D


def label(p, q, a, b, t):
    return (
        tuple(tuple((v & t).bit_count() for v in x[1:3]) for x in (a, b)),
        ((p ^ q) & t).bit_count(),
    )


def visible(i, p, q, a, b, G, t):
    x, y = [(*v, G[0], t) for v in (a, b)]
    return (i, p, q, x, y), label(p, q, x, y, t)


def sizes(j):
    return Counter(
        visible(i, p, q, a, b, G, t)[1] for i, p, q, a, b, G, D in groups(j) for t in D
    )
