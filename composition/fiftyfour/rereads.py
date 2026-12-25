"""Exact depth, size and robust read trees on the labelled forced domains."""

from collections import Counter
from functools import cache

from ..fiftythree.receipts import frequencies
from ..fiftythree.selector import supports
from ._sender import MESSAGES, PILOT, channel
from .common import old


def sender_books():
    words, _rows, _ = channel(PILOT)
    pilot = "".join(
        "2" if v % 9 == 4 else "1" if v % 9 in (0, 2) else "0" for v in words.values()
    )
    yield PILOT, pilot
    for book in (
        "12001110000001110021",
        "02111000010111100021",
        "12000111101000011120",
    ):
        yield "01122545520", book


def search(groups, width, err):
    V = [v for group in groups for v in group]
    n = len(V)
    full = (1 << n) - 1
    mask = [sum((x >> j & 1) << i for i, x in enumerate(V)) for j in range(width)]
    classes = []
    start = 0
    for L in groups:
        classes.append(((1 << len(L)) - 1) << start)
        start += len(L)

    def options(a, b):
        for j, M in enumerate(mask):
            if (a | b) & M and (a | b) & ~M:
                yield j, (a & ~M, (b & ~M) | (a & M)), (a & M, (b & M) | (a & ~M))

    @cache
    def visit(a, b):
        # a = still entitled to the error, b = already spent.
        for color, m in enumerate(classes):
            if not (a | b) & ~m:
                return ((0, 0, color, 0, 0),)
        best = {}
        for j, L, R in options(a, b):
            for d, x, *_ in visit(*L):
                for e, y, *_ in visit(*R):
                    t = max(d, e) + 1
                    choice = x + y + 1, j, d, e
                    if t not in best or choice < best[t]:
                        best[t] = choice
        keep = []
        for t in sorted(best):
            if not keep or best[t][0] < keep[-1][1]:
                keep.append((t, *best[t]))
        return tuple(keep)

    def recover(state, h):
        _, _, j, d, e = next(u for u in visit(*state) if u[0] == h)
        if not h:
            return str(j)
        _, L, R = next(u for u in options(*state) if u[0] == j)
        return chr(97 + j) + recover(L, d) + recover(R, e)

    state = (full, 0) if err else (0, full)
    out = [[h, m, recover(state, h)] for h, m, *_ in visit(*state)]
    count = visit.cache_info().currsize
    visit.cache_clear()
    return count, out


def parse(it):
    v = next(it)
    return int(v) if v.isdigit() else (ord(v) - 97, parse(it), parse(it))


def check(tree, x, lie):
    used = 0
    while isinstance(tree, tuple):
        tree = tree[1 + ((x >> tree[0] & 1) ^ (used == lie))]
        used += 1
    return tree, used


def price(groups, width, err):
    n, front = search(groups, width, err)
    out = []
    for h, m, s in front:
        it = iter(s)
        root = parse(it)
        assert next(it, None) is None and len(s) == 2 * m + 1
        worst = Counter()
        clean = Counter()
        for color, L in enumerate(groups):
            for x in L:
                d = 0
                for lie in range(-1, h if err else 0):
                    answer, t = check(root, x, lie)
                    assert answer == color
                    d = max(d, t)
                    if lie < 0:
                        clean[t] += 1
                worst[d] += 1
        assert max(worst) == h
        out.append([h, m, s, sorted(clean.items()), sorted(worst.items())])
    return [n, out]


def run(times, inputs):
    log = []
    for s, i, j, *_ in old("products"):
        groups = supports(frequencies(s), i, j)
        h = min((x ^ y).bit_count() for x in groups[0] for y in groups[1])
        log.append(
            [
                s,
                i,
                j,
                list(map(len, groups)),
                h,
                *[price(groups, 9, e) for e in (False, True)],
            ]
        )
    codes = []
    for s, b in sender_books():
        _, origins, _ = channel(s)
        c = dict(zip(MESSAGES, b, strict=True))
        assert all(len(L) == len({c[x] for x in L}) for L in origins.values())
        groups = [[x for x in MESSAGES if c[x] == str(j)] for j in range(3)]
        codes.append([s, b, *[price(groups, 6, e) for e in (False, True)]])
    return {"forced": log, "sender": codes}
