"""Extremal mixed triangles with upper bounds on all three parts."""

from functools import cache
from itertools import combinations_with_replacement, pairwise, product


@cache
def ferrers(a, b):
    return [t[::-1] for t in combinations_with_replacement(range(a + 1), b)]


@cache
def triangle(a, b, c):
    assert 0 <= a <= b <= c
    best = [0] * (a * b + a * c + b * c + 1)
    records = [None] * len(best)
    if a == 0:
        return best, [([0] * b, [0] * c, i) for i in range(len(best))]
    # A vertex on part 2 or 3 sees an initial segment of the first part.
    for r in ferrers(a, b):
        for s in ferrers(a, c):
            if b == c and r < s:
                continue
            u = sum(r) + sum(s)
            # The number of available increments of size at least j is
            # R_j S_j. Descending order is compatible with both shifts.
            v = 0
            k = 0
            for j in reversed(range(a + 1)):
                stop = sum(x >= j for x in r) * sum(y >= j for y in s)
                while k <= stop:
                    if records[u + k] is None or v > best[u + k]:
                        best[u + k] = v
                        records[u + k] = (r, s, k)
                    if k == stop:
                        break
                    k += 1
                    v += j
    assert all(p is not None for p in records)
    return best, records


def greedy(sizes):
    """Grow smaller available parts first, then balance the new neighbours."""
    n = [0, 0, 0]
    value = [0]
    edges = []
    while tuple(n) != sizes:
        i = min((i for i in range(3) if n[i] < sizes[i]), key=lambda j: (n[j], j))
        p = [0, 0, 0]
        while sum(p) + n[i] < sum(n):
            j = min(
                (j for j in range(3) if j != i and p[j] < n[j]), key=lambda j: (p[j], j)
            )
            value.append(value[-1] + p[3 - i - j])
            edges.append(((i, n[i]), (j, p[j])))
            p[j] += 1
        n[i] += 1
    return value, edges


def realize(sizes, e):
    _a, b, c = sizes
    r, s, k = triangle(*sizes)[1][e]
    E = []
    for i, w in enumerate((r, s), 1):
        for j, t in enumerate(w):
            E.extend([((0, h), (i, j)) for h in range(t)])
    q = sorted(product(range(b), range(c)), key=lambda t: (-min(r[t[0]], s[t[1]]), t))
    E.extend(((1, i), (2, j)) for i, j in q[:k])
    return E


def tail(m, h):
    """m letters with degrees at most h on a complete binary neighbourhood."""
    if h == 0:
        yield m, m
        return
    for extra in range(m * h + 1):
        a, b = divmod(extra, h)
        yield m + extra, m + a * ((1 << h) - 1) + (1 << b) - 1


@cache
def binary(k):
    from itertools import combinations

    out = []
    edges = list(combinations(range(k), 2))
    for mask in range(1 << len(edges)):
        missing = [
            (1 << a) | (1 << b) for i, (a, b) in enumerate(edges) if not mask >> i & 1
        ]
        h = k - sum(any(d >> i & 1 for d in missing) for i in range(k))
        t = sum(not any(d & c == d for d in missing) for c in range(1 << k))
        out.append((1 + k + mask.bit_count(), t, h))
    return sorted(set(out))


def envelope(k, sizes):
    a, b, c = sizes
    m = a + b + c
    r = 1 + k * (k + 1) // 2 + (k + 1) * m + a * b + b * c + a * c
    counts = [0] * (r + 1)

    def use(cost, qty):
        counts[cost] = max(counts[cost], qty)

    for K in range(k + 1):
        for price, n, h in binary(K):
            use(price, n)
            if K < k:
                continue
            for slots in range(1, m + 1):
                for cost, plus in tail(slots, h):
                    use(price + cost, n + plus)
    # Once any two large colours are joined, both endpoints see all k
    # binary vertices. Keep only the best triangle count at given (p,e).
    peaks = {}
    for u, v, w in product(range(a + 1), range(b + 1), range(c + 1)):
        p = u + v + w
        for e, t in enumerate(triangle(*sorted((u, v, w)))[0]):
            if e:
                peaks[p, e] = max(t, peaks.get((p, e), 0))
    for (p, e), t in peaks.items():
        price = 1 + k * (k + 1) // 2 + (k + 1) * p + e
        volume = (1 + p + e + t) * (1 << k)
        use(price, volume)
        if k:
            for slots in range(1, m - p + 1):
                for cost, plus in tail(slots, k - 1):
                    use(price + cost, volume + plus)
    assert counts[-1] == (1 << k) * (a + 1) * (b + 1) * (c + 1)
    assert all(x < y for x, y in pairwise(counts))
    return counts


def predicted(k, sizes):
    count = [0, 1]
    for v in range(k):
        count.append(count[-1] + 1)
        for h in range(v):
            count.append(count[-1] + (1 << h))
    n = [0, 0, 0]
    while tuple(n) != sizes:
        i = min((i for i in range(3) if n[i] < sizes[i]), key=lambda j: (n[j], j))
        count.append(count[-1] + 1)
        for h in range(k):
            count.append(count[-1] + (1 << h))
        p = [0, 0, 0]
        while sum(p) + n[i] < sum(n):
            j = min(
                (j for j in range(3) if j != i and p[j] < n[j]), key=lambda j: (p[j], j)
            )
            count.append(count[-1] + (1 << k) * (1 + p[3 - i - j]))
            p[j] += 1
        n[i] += 1
    return count
