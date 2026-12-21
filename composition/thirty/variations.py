"""Count all simultaneous top bases by keeping both exact boundary subspaces."""

from fractions import Fraction as F
from functools import cache

from ..twentynine.variations import insert, reduce_row, systems_for_exchange
from .common import old


def count(pool, systems):
    ids = sorted(
        systems[0],
        key=lambda j: (
            min(
                [196716, 97, 48, 80, 113, 112, 196668, 196700].index(i)
                for i in systems[0][j]
            ),
            tuple(sorted(systems[0][j])),
        ),
    )
    last = {}
    for i, j in enumerate(ids):
        for r in systems:
            for x in r[j]:
                last[x] = i
    order = sorted(last, key=lambda x: (last[x], x))
    end = [last[i] for i in order]
    vectors = [
        tuple(tuple(row[j].get(x, F(0)) for x in order) for row in systems) for j in ids
    ]
    price = [sum(max(1, x.bit_length()) for x in pool[j][1]) for j in ids]

    @cache
    def add(rows, y):
        for p, r in rows:
            if y[p]:
                y = tuple(a - y[p] * b for a, b in zip(y, r))
        if not any(y):
            return None
        h = next(j for j, x in enumerate(y) if x)
        y = tuple(x / y[h] for x in y)
        return tuple(
            sorted(
                [(h, y)]
                + [
                    (p, tuple(a - r[h] * b for a, b in zip(r, y)) if r[h] else r)
                    for p, r in rows
                ]
            )
        )

    @cache
    def dp(i, n, u, v):
        if not n:
            return 1, 0, (), 1, 0, (0,) * len(ids)
        if i + n > len(ids):
            return None
        best = None
        for take in (True, False):
            a, b = u, v
            if take:
                a = add(a, vectors[i][0])
                if a is None:
                    continue
                b = add(b, vectors[i][1])
                if b is None:
                    continue

            def prune(rows):
                # New vectors vanish on forgotten coordinates.
                return tuple((j, y) for j, y in rows if end[j] > i)

            if any(
                len(prune(r)) != 8 - n + int(take) - sum(t <= i for t in end)
                for r in (a, b)
            ):
                continue
            t = dp(i + 1, n - int(take), prune(a), prune(b))
            if t:
                z, c, h, m, exp, freq = t
                if take:
                    c += price[i]
                    h = (ids[i], *h)
                    exp += price[i] * z
                    freq = freq[:i] + (z,) + freq[i + 1 :]
                if best:
                    l, d, g, r, w, a = best
                    z += l
                    exp += w
                    freq = tuple(x + y for x, y in zip(freq, a))
                    m = m + r if c == d else m if c < d else r
                    c, h = min((c, h), (d, g))
                best = z, c, h, m, exp, freq
        return best

    z, c, h, m, w, freq = dp(0, 8, (), ())
    assert sum(freq) == 8 * z
    for sys in systems:
        t = {}
        for i in h:
            assert insert(t, sys[i])
    return dict(
        count=z,
        min_bits=c,
        example=h,
        ties=m,
        total_bits=w,
        occurrences=list(zip(ids, freq, price)),
        states=dp.cache_info().currsize,
    )


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        R.append({i: reduce_row(t, sys[i]) for i in data["live"]})
    return count(pool, R)
