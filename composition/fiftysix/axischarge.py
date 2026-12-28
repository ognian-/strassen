"""Sharp small directed prices on every physical exchange and complementary digit phase."""

from functools import cache
from itertools import combinations, permutations

import numpy as np

from .commonorbit import directed, signvec, support, transfers


@cache
def characters(n):
    return np.array(
        [[1 - 2 * ((i & j).bit_count() % 2) for j in range(n)] for i in range(n)],
        dtype=np.int16,
    )


def lift(m, points):
    return [i ^ (m if i % m in points else 0) for i in range(2 * m)]


@cache
def candidates(m):
    axes = [1 << i for i in range(m.bit_length() - 1)]
    single = [(x,) for x in range(m)]
    pair = [(x, x ^ p) for x in range(m) for p in axes if not x & p]
    star = [(x, x ^ p, x ^ q) for x in range(m) for p, q in combinations(axes, 2)]
    out = []
    k = m.bit_length()
    for combos, price in zip(
        (single, pair, star), (k - 1, 2 * k - 4, 3 * k - 7), strict=True
    ):
        steps = []
        for points in combos:
            f, s = directed(lift(m, points))
            assert f == 2 * m * k + 4 * price
            steps.append(s)
        out.append((np.array(combos), np.array(steps)))
    turns = []
    for x, y in pair:
        z = [x, y, y + m, x + m]
        vals = []
        for t in (1, -1, 0):
            order = list(range(2 * m))
            for i, a in enumerate(z):
                order[a] = z[(i + t) % 4] if t else a ^ (x ^ y)
            f, s = directed(order)
            assert f == 2 * m * k + 8 * (k - 2)
            vals.append(s)
        turns.append(vals)
    return out, turns


@cache
def gray(m):
    v = [0, 1, 3, 7, 5, 4, 6, 2]
    while len(v) < 2 * m:
        t = len(v) + len(v) // 2
        v[-1] ^= t
        v.extend([x ^ t for x in v])
    assert directed(v) == [(2 * m.bit_length() - 1) * 2 * m, 2 * m]
    return v


def changed(h, order):
    z = [0] * len(order)
    for x, t in zip(order, h + [-x for x in h], strict=True):
        z[x] = t
    return support(z)


def choose(combos, steps, values, base):
    # First the smallest S of a strict drop, then best support and its smallest S.
    keep = values < base
    if not np.any(keep):
        return None
    y = values.min()
    j = int(np.argmin(np.where(values == y, steps, 99999)))
    return [int(steps[keep].min()), int(y), int(steps[j]), combos[j].tolist()]


@cache
def cost(bits):
    h = list(bits)
    n = len(h)
    (one, two, three), turns = candidates(n)
    v = changed(h, gray(n))
    table = characters(n) * np.array(h, dtype=np.int16)
    H = table.sum(axis=1, dtype=np.int16)
    before = int(np.count_nonzero(H))
    odd = h.count(-1) % 2
    assert (not odd or before == n) and (odd or not np.any(H % 4))

    def after(combos):
        m = table[:, combos]
        return np.count_nonzero(H[:, None] - 2 * m.sum(axis=2, dtype=np.int16), axis=0)

    if odd:
        a = after(one[0])
        b = choose(*one, a, before)
        assert b
        c = after(three[0])
        d = choose(*three, c, b[1])
        extension = int(c[np.any(a[three[0]] == b[1], axis=1)].min())
        return [before, v, b, d, extension, int(c.min())]
    u, s = two
    g = np.array(
        [s[j] if h[x] == h[y] else min(s[j], *turns[j]) for j, (x, y) in enumerate(u)]
    )
    a = after(u)
    plain = choose(u, s, a, before)
    expanded = choose(u, g, a, before)
    short = tiny(bits) if n == 8 and before > 1 else None
    return [before, v, plain, expanded, short]


@cache
def extra():
    # k=4 with two exceptional bits and F=80 or 84.
    out = {}
    for p, q in combinations((1, 2, 4, 8), 2):
        bases = [x for x in range(16) if x & (p | q) == 0]
        for perm in permutations((0, p, q, p | q)):
            for H in range(1, 15):
                a = list(range(16))
                for i, x in enumerate(bases):
                    if H >> i & 1:
                        for r, t in zip((0, p, q, p | q), perm, strict=True):
                            a[x + r] = x + t
                F, S = directed(a)
                if F in (80, 84):
                    out[tuple(a)] = (F, S)
    return out


def tiny(bits):
    # A character is the only balanced support below four.
    h = list(bits)
    win = []
    for a, (F, S) in extra().items():
        if changed(h, a) == 1:
            win.append((F, S, list(a)))
    for r in characters(8):
        a = lift(8, {i for i, v in enumerate(h) if r[i] != v})
        win.append((*directed(a), a))
    return list(min(win))


def run(times, inputs):
    z = transfers()
    out = []
    for name, p in z.items():
        L = len(next(iter(p.values())))
        for m in (64, 1 << (L.bit_length() - 1)):
            rows = []
            for i, w in p.items():
                if (name == "labels" and i not in (1, 3, 4, 5)) or (
                    name != "labels" and i > 31
                ):
                    continue
                for j in range(L if m == 64 else L - m + 1):
                    h = tuple(signvec(w, j, m))
                    rows.append([i, j, h.count(-1) % 2, *cost(h)])
            out.append([name, m, rows])
    return out
