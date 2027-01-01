"""Shared-weight rows on two terms and the all-template angular control."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb, prod

import numpy as np

from ..sixtyone.orbit import P, V
from ._write import emit


def shift(t, i, j):
    return (t + j - i) % 33


def delta(i, j):
    return P[i] - P[j], int(j % 3 == 1) - int(i % 3 == 1)


def norm(t, s, n, i, j, m):
    three = P[t] + s * P[j] + (n - s) * P[i]
    eleven = (t % 3 == 2) + s * (j % 3 == 2) + (n - s) * (i % 3 == 2)
    return 3 ** (3 * three) * 11**eleven * m**6


@lru_cache(None)
def compositions(d):
    cuts = np.asarray(list(combinations(range(1, d + 6), 5)), dtype=np.int16)
    return (np.diff(cuts, axis=1, prepend=0, append=d + 6) - 1).astype(np.int16)


def first(i, j, k):
    a, b = np.array(V[i], dtype=np.int16), np.array(V[j], dtype=np.int16)
    u = np.maximum(a, b)
    d = k - int((u - a).sum())
    if d < 0:
        return [], [0] * 3
    c = compositions(d)
    terms = c[(c + u <= 32).all(1)] + u - a
    entries = [len(terms)]
    for price in [False, True]:
        for t in V:
            r = shift(t, i, j)
            for x, y, z in [(t, r, V[t]), (shift(t, j, i), t, tuple(a - b + V[t]))]:
                if x not in V or y not in V or (price and delta(x, y) != delta(i, j)):
                    terms = terms[(terms + z >= 33).any(1)]
        entries.append(len(terms))
    return [(tuple(x.tolist()), tuple((x + a - b).tolist())) for x in terms], entries


def rows(x, y, n):
    result = {}
    for s in range(n + 1):
        p = [s * a + (n - s) * b for a, b in zip(x, y, strict=True)]
        for t, v in V.items():
            r = [i + j for i, j in zip(p, v, strict=True)]
            j = [i // 33 for i in r]
            slack = n - 1 - sum(j)
            if slack < 0:
                continue
            j[0] += slack
            h = tuple(32 + 33 * l - a for a, l in zip(r, j, strict=True))
            m = comb(n, s) * prod(
                33 * q - v[axis] for axis, u in enumerate(j) for q in range(1, u + 1)
            )
            result.setdefault(h, []).append((s, t, m))
    return result


def reduce_row(g, marked, i, j):
    c = Counter()
    for s, t, m in g:
        while s and t in marked:
            s -= 1
            t = shift(t, i, j)
            m = -m
        c[s, t] += m
    return [(s, t, m) for (s, t), m in c.items() if m]


def failure(x, y, i, j):
    marked = set()
    for g in rows(x, y, 1).values():
        assert len(g) == 2
        (a, p, _), (b, q, _) = g
        assert (a, b) == (0, 1) and p == shift(q, i, j) and delta(q, p) == delta(i, j)
        marked.add(q)
    assert i in marked
    for n in range(2, 7):
        for h, g in rows(x, y, n).items():
            terms = reduce_row(g, marked, i, j)
            if len(terms) == 1 or (
                len(terms) == 2
                and len({norm(t, s, n, i, j, m) for s, t, m in terms}) == 2
            ):
                return n, len(g), len(terms), h, g
    return 0, 0, 0, [], []


def three(m):
    n = 0
    while m % 3 == 0:
        n += 2
        m //= 3
    return n


def last_pair(i, j, x, y):
    # One conjugate slope is >= 1, the other <= 1.
    mark = {b[1] for a, b in rows(x, y, 1).values()}
    for n in range(2, 7):
        for h, row in rows(x, y, n).items():
            terms = reduce_row(row, mark, i, j)
            lines = [(three(m), P[t] + s * (P[j] - P[i])) for s, t, m in terms]
            for direction in (1, -1):
                for a, b in lines:
                    if (
                        all(
                            (c + d > a + b and direction * (d - b) >= 0)
                            or (a, b) == (c, d)
                            for c, d in lines
                        )
                        and lines.count((a, b)) == 1
                    ):
                        return [i, j, x, y, n, h, terms, lines, direction]
    raise AssertionError((i, j, x, y))


def candidates(k):
    summary = Counter()
    bins = [0] * 3
    surviving = []
    for i, j in combinations(V, 2):
        if any(
            tuple(sorted((i * t % 33, j * t % 33))) < (i, j) for t in [16, 25, 4, 31]
        ):
            continue
        tests, stages = first(i, j, k)
        bins = [a + b for a, b in zip(bins, stages, strict=True)]
        for x, y in tests:
            n, raw, final, _h, _g = failure(x, y, i, j)
            summary[n, raw, final] += 1
            if not n:
                surviving.append(last_pair(i, j, x, y))
    return {
        "k": k,
        "first": bins,
        "higher": sorted(summary.items()),
        "valuation_witnesses": surviving,
    }


def example():
    out = []
    for k in range(34, 51):
        if k < 38:
            x = (2, 21, 11, 0, 0, k - 34)
            y = (11, 0, 5, 3, 15, k - 34)
            r = rows(x, y, 1)
            assert sorted((a[1], b[1]) for a, b in r.values()) == [(4, 1), (32, 29)]
            h = (8, 0, 5, 18, 6, 21 - 2 * (k - 34))
            assert rows(x, y, 2)[h] == [(0, 14, 4), (2, 8, 10)]
        else:
            x = (21, 6 + k - 38, 0, 0, 0, 11)
            y = (0, k - 38, 3, 15, 9, 11)
            r = rows(x, y, 1)
            assert len(r) == 1 and len(next(iter(r.values()))) == 2
            assert not any(rows(x, y, n) for n in range(2, 1 + 60 // (k - 33)))
        out.append([k, x, y, sorted(r.items())])
    return out


def run():
    return {"examples": example(), "two_terms": candidates(37)}


if __name__ == "__main__":
    emit(run)
