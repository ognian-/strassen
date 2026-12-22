"""Marked predecessor words, same-target joins and exact minority bills."""

from collections import defaultdict
from ..rival_pilot import geometric_color, delayed_colors, horizon, visits, profile


def word(x, s, d):
    y = x
    trans = total = 0
    letters = []
    for i in range(d):
        h = 3 * y + s
        a = (h & -h).bit_length() - 1
        y = h >> a
        letters.append(a)
        trans = 3 * trans + s * (1 << total)
        total += a
    assert (y << total) == 3**d * x + trans
    z = y
    for a in reversed(letters):
        z, r = divmod((z << a) - s, 3)
        assert not r and z % 2
    assert z == x
    return [x, y, letters, total, trans, total + d]


def lift(u, s):
    assert u % 2 and u % 3
    (a,) = [a for a in range(1, 7) if ((u << a) - s) % 9 == 0]
    x = ((u << a) - s) // 3
    assert x % 6 == 3 and word(x, s, 1)[1] == u
    return x


def first(row, s):
    seen = {}
    results = {}
    for j, c in enumerate(row):
        if c not in (1, 2):
            continue
        for d in (1, 2):
            w = word(6 * j + 3, s, d)
            for e in (1, 2):
                k = (w[1], 3 - c, e)
                if k in seen:
                    results.setdefault(str(sorted([d, e])), [c, w, seen[k]])
            seen.setdefault((w[1], c, d), w)
        if len(results) == 3:
            break
    return results


def refine(row, t, s, d):
    h = horizon(t)
    m = 3 ** (t - 1)
    groups = [defaultdict(lambda: [0, 0]) for _ in range(7)]
    sample = None
    for j, c in enumerate(row):
        if not c:
            continue
        x, y, a, v, b, cost = word(6 * j + 3, s, d)
        keys = [j % m, v, b, tuple(a), y % m, h - cost, y // m]
        k = ()
        for value, g in zip(keys, groups):
            k += (value,)
            p = g[k]
            p[0] += c & 1
            p[1] += c >> 1
        if j >= m and row[j % m] in (1, 2) and row[j % m] == 3 - c and sample is None:
            sample = [word(6 * (j % m) + 3, s, d), word(x, s, d)]
    res = [[len(g), sum(min(a, b) for a, b in g.values())] for g in groups]
    assert res[0][1] == profile(row, t)["M"][-2] and res[-1][1] == row.count(3)
    return dict(levels=res, collision=sample)


def run(times, inputs):
    t = 11
    h = horizon(t)
    minus = visits(t, -1, [h])[h]
    plus = visits(t, 1, [h])[h]
    basic = bytearray(geometric_color(j) for j in range(3**t))
    delayed = delayed_colors(t, 4, 4)
    panel = {}
    for name, row, s in [
        ("plus", plus, 1),
        ("minus", minus, -1),
        ("geometric", basic, 1),
        ("delayed", delayed, 1),
    ]:
        panel[name] = dict(
            first=first(row, s),
            hits=[row.count(c) for c in range(4)],
            marks=[refine(row, t, s, d) for d in [1, 2, 3]],
        )
    assert not panel["minus"]["first"]
    for s in (-1, 1):
        for u in range(1, 20000, 2):
            if u % 3:
                v = word(u, s, 1)[1]
                assert word(lift(u, s), s, 2)[1] == word(lift(v, s), s, 1)[1]
    hierarchy = []
    for d in range(1, 25):
        # Split by the d-th odd destination modulo four.
        for u in range(1, 1000, 2):
            if u % 3:
                v = word(u, 1, 1)[1]
                a, b = lift(u, 1), lift(v, 1)
                x, y = word(a, 1, d), word(b, 1, d)
                if x[1] % 4 != y[1] % 4:
                    hierarchy.append([d, u, v, x, y])
                    break
    assert len(hierarchy) == 24
    return dict(t=t, h=h, panel=panel, hierarchy=hierarchy)
