"""Oriented orbits of three short blocks on the last even layer."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations


def level(m):
    return m * (m - 2) // 4 - 3


@cache
def keys(m):
    return tuple(
        (a, b, m - 6 - a - b)
        for a in range(m)
        for b in range(a + 1, m)
        if b < m - 6 - a - b
    )


def entry(m, i, j, k):
    x, y, z = sorted((i, j, k))
    gaps = (y - x - 2, z - y - 2, x + m - z - 2)
    if min(gaps) < 0 or len(set(gaps)) < 3:
        return None, 0
    return tuple(sorted(gaps)), (-1) ** sum(a > b for a, b in combinations(gaps, 2))


def signed(v):
    u = tuple(sorted((k, t) for k, t in v.items() if t))
    if u and u[0][1] < 0:
        u = tuple((k, -t) for k, t in u)
    return u


def diagram(gaps):
    pairs = []
    for z in gaps:
        k = 2 * len(pairs)
        pairs.extend([(k, k + 3), (k + 1, k + 2)])
        for _ in range(z):
            k = 2 * len(pairs)
            pairs.append((k, k + 1))
    return pairs


def orbit(m, gaps):
    n = 2 * m
    M = diagram(gaps)
    for s in (-1, 1):
        for h in range(n):
            pairs = tuple(
                tuple(sorted(((s * x + h) % n, (s * y + h) % n))) for x, y in M
            )
            yield pairs, (-1) ** h


def true_row(m, mask):
    # Evaluate the integer products directly, counting each distinct diagram
    # once. No test of the two-forced-block formula is used here.
    v = Counter()
    for g in keys(m):
        for pairs, coeff in orbit(m, g):
            for a, b in pairs:
                x, y = mask >> a & 1, mask >> b & 1
                if x == y:
                    break
                if y:
                    coeff = -coeff
            else:
                v[g] += coeff
    return v


def within(m, extra):
    """Complete low-radius projections, after moving the minimizing centre to zero."""
    n = 2 * m
    target = level(m)
    data = defaultdict(Counter)
    dist = [min(j, n - j) for j in range(n)]

    def extend(start, left, z, sign, opts, g):
        data[z][g] += sign
        if not left:
            return
        for f in range(start, len(opts)):
            cost, mv = opts[f]
            if cost <= left:
                extend(f + 1, left - cost, z ^ mv, -sign, opts, g)

    for g in keys(m):
        for P, s in orbit(m, g):
            mask = 0
            k = -(m * m // 4)
            opt = []
            for x, y in P:
                u, v = dist[x], dist[y]
                if u > v:
                    x, y = y, x
                    u, v = v, u
                    s = -s
                mask |= 1 << x
                k += u
                if v - u <= extra:
                    opt.append((v - u, (1 << x) ^ (1 << y)))
            assert k >= target
            if k <= target + extra:
                extend(0, target + extra - k, mask, s, opt, g)
    D = {}
    for mask, row in data.items():
        v = signed(row)
        if v:
            D.setdefault(v, mask)
    return D


def panel(m, i, j, t=None):
    """Two forced blocks at i,j and, optionally, one inverted ordinary pair."""
    h = m // 2
    assert (
        0 <= i < j < m
        and j - i >= 2
        and i % h not in (0, h - 1)
        and j % h not in (0, h - 1)
    )
    if t is not None:
        assert 0 <= t < m and t % h not in (0, h - 1) and t not in (i, i + 1, j, j + 1)
    v = Counter()
    for z in [h - 1, m - 1] + ([t - 1, t] if t is not None else []):
        g, s = entry(m, i, j, z)
        if g is not None:
            v[g] += s * (-1) ** (h + int(t is not None))
    bits = [int(c) for c in ("10" * h + "01" * h)]
    for a in (i, j):
        bits[2 * a + 1] ^= 1
        bits[2 * a + 2] ^= 1
    if t is not None:
        bits[2 * t] ^= 1
        bits[2 * t + 1] ^= 1
    return sum(x << k for k, x in enumerate(bits)), v


def all_pairs(m, flip):
    labels = {}
    h = m // 2
    for i, j in combinations(range(m), 2):
        if i % h in (0, h - 1) or j % h in (0, h - 1) or j == i + 1:
            continue
        for t in range(m) if flip else (0,):
            if t and (t % h in (0, h - 1) or t in (i, i + 1, j, j + 1)):
                continue
            _, v = panel(m, i, j, t or None)
            if sum(map(abs, v.values())) == 2:
                labels.setdefault(signed(v), (i, j, t or None))
    return labels


def components(m, labels):
    adj = defaultdict(list)
    for row in sorted(labels):
        if sum(abs(t) for _, t in row) != 2:
            continue
        x, b = row[0]
        y, d = row[-1]
        s = -1 if b * d > 0 else 1
        adj[x].append((y, s, row))
        adj[y].append((x, s, row))
    signs = {}
    result = []
    for x in keys(m):
        if x in signs:
            continue
        q = [x]
        signs[x] = 1
        tree = []
        extra = None
        for a in q:
            for b, s, row in adj[a]:
                if b not in signs:
                    tree.append(row)
                    q.append(b)
                    signs[b] = s * signs[a]
                elif signs[b] != s * signs[a] and extra is None:
                    extra = row
        result.append((q, tree, extra))
    return result
