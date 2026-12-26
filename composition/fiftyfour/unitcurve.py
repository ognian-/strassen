"""Independent matching census and original-coordinate controls at unit slack."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, prod

import numpy as np

from ..fiftythree import tradeoff as prior
from ._paired import canonical, six


def supports(v):
    """Residual graph with repeated directed edges. A loop counts once."""
    n = len(v)
    rem = [4 - j for j in v]
    t = [*v]
    u = [*v]
    pairs = list(product(range(n), repeat=2))
    E = []

    def visit(k):
        yield tuple(E), tuple(t), tuple(u)
        for l in range(k, len(pairs)):
            a, b = pairs[l]
            if not min(rem[a], rem[b]):
                continue
            if (v[a] and u[a] > v[a]) or (v[b] and t[b] > v[b]) or (a == b and v[a]):
                continue
            rem[a] -= 1
            if b != a:
                rem[b] -= 1
            t[a] += 1
            u[b] += 1
            E.append((a, b))
            yield from visit(l)
            E.pop()
            t[a] -= 1
            u[b] -= 1
            rem[a] += 1
            if b != a:
                rem[b] += 1

    yield from visit(0)


@cache
def matchings(v, off):
    """For every matching of off-target arcs, best cardinality using it."""
    opts = {(): (0, 0)}
    for a, b in sorted(set(off)):
        for f, (r, c) in list(opts.items()):
            if (r >> a) & 1 or (c >> b) & 1:
                continue
            opts[f + ((a, b),)] = (r | 1 << a, c | 1 << b)
    size = {
        f: len(f) + sum(j != 0 and not ((r | c) >> i) & 1 for i, j in enumerate(v))
        for f, (r, c) in opts.items()
    }
    m = max(size.values())
    ext = {
        f
        for l, d in size.items()
        if d == m
        for f in (
            tuple(x for j, x in enumerate(l) if mask >> j & 1)
            for mask in range(1 << len(l))
        )
    }
    return m, ext == set(opts)


def census(n):
    rows = Counter()
    for v in combinations_with_replacement(range(4), n):
        ways = factorial(n) // prod(factorial(r) for r in Counter(v).values())
        for E, t, u in supports(v):
            if any(j >= 2 and t[i] == u[i] == j for i, j in enumerate(v)):
                continue
            rows["graphs"] += ways
            rank, fills = matchings(tuple(bool(u) for u in v), tuple(sorted(set(E))))
            budget = sum(
                max(max(a - 1, 0), max(b - 1, 0), a + b - 2 - j)
                for a, b, j in zip(t, u, v, strict=True)
            )
            saved = budget + rank - sum(v) - len(E)
            high = any(t[a] > 1 and u[b] > 1 for a, b in E)
            assert saved >= 0 and high == (saved > 0)
            if high:
                rows["double charge"] += ways
                continue
            assert fills
            rows["extendible"] += ways
            arcs = [(a, b) for a, b in E if a != b]
            if any(
                i != k and j != l and (i, j) != (l, k) for i, j in arcs for k, l in arcs
            ):
                rows["two incompatible arcs"] += ways
                continue
            if not arcs:
                assert budget == 0
                rows["diagonal only"] += ways
            elif any(i == l and j == k for i, j in arcs for k, l in arcs):
                assert len(arcs) == 2 and not budget
                rows["reciprocal"] += ways
            else:
                assert (
                    min(len(set(x)) for x in zip(*arcs, strict=True)) == 1
                    and budget <= 3
                )
                rows[f"star undo {budget}"] += ways
    matchings.cache_clear()
    return dict(rows)


def support_count(m, k, R):
    """Number of allowed supports in each of the two cases, physical labels kept."""
    if 7 * R + 6 * k != 24 * m:
        assert 7 * R + 6 * k == 24 * m + 1
    a = R // 6
    g = m - 2 * a
    if 7 * R + 6 * k == 24 * m:
        return [comb(m, g) * comb(2 * a, a) * 4**a]
    whole = comb(m, g) * comb(2 * a, a - 1) * 4 ** (a - 1) if a else 0
    single = comb(m, g) * g * 4 * comb(2 * a, a) * 4**a
    return [whole, single]


def member(m, G):
    z = prior.target(m)
    A = prior.evaluation(G)
    change = np.argwhere(A != z)
    off = [x for x in change if not z[tuple(x)]]
    k = len(change)
    return [
        m,
        len(G),
        k,
        len(off),
        7 * len(G) + 6 * k - 24 * m,
        2 * (len(G) + k) - 7 * m,
    ]


def controls():
    F = canonical((0,))
    G = [tuple(u.copy() for u in triple) for triple in F]
    # Extra edit on an optimal pair by changing a short coordinate.
    j = next(
        j
        for j, (s, b, w) in enumerate(G)
        if np.count_nonzero(b) == np.count_nonzero(w) == 1
    )
    G[j][0][1] += 1
    # One extra product at fixed budget. Cancel the deletion at zero,
    # leaving a single wrong entry by a rank-one correction.
    H = F + [(np.array([1, 1, 0, 0]), np.eye(4, dtype=int)[0], np.eye(4, dtype=int)[0])]
    examples = [member(2, Y) for Y in [F, G, H]]
    assert examples == [[2, 6, 1, 0, 0, 0], [2, 6, 2, 1, 6, 2], [2, 7, 1, 1, 7, 2]]
    return examples


def run(times, inputs):
    levels = []
    for m in range(1, 31):
        for k in range(4 * m + 1):
            R = prior.bound(m, k)
            if 7 * R + 6 * k != 24 * m + 1:
                continue
            count = support_count(m, k, R)
            assert sum(count) > 0
            G = prior.construction(m, k, six())
            e = member(m, G)
            assert e[:5] == [m, R, k, 0, 1]
            levels.append([m, k, R, *count])
    assert prior.bound(11, 18) == 23 and prior.bound(11, 19) == 22
    return {
        "residual_graphs": [census(m) for m in range(1, 5)],
        "support_counts": levels,
        "controls": controls(),
        "eleven": [
            [
                k,
                prior.bound(11, k),
                7 * 22 + 6 * k - 24 * 11,
                member(11, prior.construction(11, k, six())),
            ]
            for k in (18, 19)
        ],
    }
