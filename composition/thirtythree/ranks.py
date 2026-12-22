"""Propagate simultaneous factor-rank bounds on every subset of slots."""

from functools import cache
from itertools import product


@cache
def inequalities(n):
    rows = []
    for m in range(1 << n):
        for i in range(n):
            if m >> i & 1:
                for j in range(i):
                    if m >> j & 1:
                        rows.append(
                            (m ^ (1 << i), m ^ (1 << j), m, m ^ (1 << i) ^ (1 << j))
                        )
    return rows


def close(pattern, dim):
    rank = 4
    vec = [
        v
        for v, k in zip(list(product(range(2), repeat=3))[1:], pattern)
        for _ in range(k)
    ]
    n = len(vec)
    lo = [2 * int(bool(x)) for x in range(1 << n)]
    hi = [min(dim, 2 * x.bit_count()) for x in range(1 << n)]
    zero = set()
    for d in product(range(-3, 4), repeat=3):
        q = [sum(x * y for x, y in zip(d, t)) for t in vec]
        for j in (1, 2, 3):
            lo[sum(1 << i for i, y in enumerate(q) if y != j)] = 2 * rank
        m = sum(1 << i for i, y in enumerate(q) if y)
        if m:
            zero.add(m)
        hi[m] = min(hi[m], m.bit_count())
    lo[-1] = dim
    # A generic pair of projections to rank four preserves independence
    # of all subsets up to four on each side. Propagate in actual dimensions.
    for turn in range(64):
        key = sum(hi) - sum(lo)
        for t in zero:
            for j in range(n):
                if t >> j & 1:
                    a = t ^ (1 << j)
                    lo[a] = max(lo[a], lo[t])
                    hi[t] = min(hi[t], hi[a])
        for a, b, x, y in inequalities(n):
            z = lo[x] + lo[y]
            t = hi[a] + hi[b]
            lo[a] = max(lo[a], z - hi[b], lo[y], lo[x] - 2)
            lo[b] = max(lo[b], z - hi[a], lo[y], lo[x] - 2)
            hi[x] = min(hi[x], t - lo[y], hi[a] + 2, hi[b] + 2)
            hi[y] = min(hi[y], t - lo[x], hi[a], hi[b])
            if z > t:
                return [pattern, turn, [a, b, x, y], z, t]
        if (
            bad := next(
                (i for i, (left, h) in enumerate(zip(lo, hi)) if left > h), None
            )
        ) is not None:
            return [pattern, turn, bad, lo[bad], hi[bad]]
        if sum(hi) - sum(lo) == key:
            return [pattern, turn, None, key]
    raise AssertionError()


def run(times, inputs):
    # Three independent equations imply d<=9. The component
    # inequality bounds the sum of factor dimensions by ten.
    return [
        [v, [close(v, j)[1:] for j in (9, 10)]]
        for v in product(range(3), repeat=7)
        if sum(v) == 12
    ]
