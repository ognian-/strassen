"""Ordered ray crossings on balanced triangular walks, with and without a base point."""

from collections import Counter, defaultdict
from functools import cache
from itertools import chain, combinations, pairwise, permutations
from math import comb

from ..route_words import magnus, reduce_word
from .flows import O, balanced, plus, point


def cells(n):
    """Centroids times three, split by which step count is high, middle and low."""
    for hi, mid, lo in permutations(range(3)):
        for r in range(1, n + 1):
            for j in range(r):
                for t in (0, 1):
                    if j + t >= r:
                        continue
                    a = [0] * 3
                    a[hi], a[mid] = 3 * r - 1 - t, 3 * j + 1 + t
                    p = (a[0] - a[2], a[1] - a[2])
                    omit = (
                        r == n
                        and not t
                        and (
                            (n == 1 and (hi, mid) == (2, 1))
                            or (n == 2 and mid == (hi - 1) % 3 and j == 0)
                            or (n >= 3 and j == 1)
                        )
                    )
                    yield p, (hi, mid, lo), r, omit


def ray_reader(n, marks):
    """Parallel cuts to the right in direction (6n+3,1), upward positive."""
    d = 6 * n + 3
    sites = [(d * y - x, x, y) for x, y in marks]
    assert len({h for h, _, _ in sites}) == len(sites)
    assert all(h % 3 for h, _, _ in sites)

    @cache
    def cuts(edge):
        (x, y), (u, v) = edge
        h, k = 3 * (d * y - x), 3 * (d * v - u)
        crossed = []
        for j, (b, i, l) in enumerate(sites, 1):
            a = (3 * x - i) * (3 * v - l) - (3 * y - l) * (3 * u - i)
            if h < b < k and a > 0:
                crossed.append((b, j))
            if k < b < h and a < 0:
                crossed.append((-b, -j))
        return tuple(j for _, j in sorted(crossed))

    def read(edges):
        return reduce_word(chain.from_iterable(map(cuts, edges)))

    return read


def necklace(w):
    return min((w[j:] + w[:j] for j in range(len(w))), default=())


def conjugacy(w):
    w = reduce_word(w)
    while w and w[0] == -w[-1]:
        w = w[1:-1]
    return necklace(w)


def sparse(c):
    return frozenset((i, x) for i, x in c.items() if x)


def ordered(w):
    """Winding s and the exterior area K of the signed crossing sequence."""
    s = Counter()
    k = Counter()
    for a in w:
        j, t = abs(a), 1 if a > 0 else -1
        for i, v in s.items():
            if i < j:
                k[i, j] += v * t
            if i > j:
                k[j, i] -= v * t
        s[j] += t
    return sparse(s), sparse(k)


def third(s, k):
    """The conjugation invariant s wedge K."""
    h = Counter()
    for i, x in s:
        for (j, m), y in k:
            if i < j:
                h[i, j, m] += x * y
            elif j < i < m:
                h[j, i, m] -= x * y
            elif i > m:
                h[j, m, i] += x * y
    return sparse(h)


def spatial(w):
    z = [O]
    for d in w:
        z.append(plus(z[-1], point(d + 1)))
    assert z[-1] == O
    return tuple(pairwise(z))


def census(n):
    points = sorted(p for p, _, _, omit in cells(n) if not omit)
    assert len(points) == 6 * n * n - {1: 1, 2: 3}.get(n, 6)
    read = ray_reader(n, points)
    wind_to_edges = {}
    groups = defaultdict(list)
    for w in balanced(n):
        edges = spatial(w)
        word = read(edges)
        s, k = ordered(word)
        key = tuple(sorted(edges))
        assert wind_to_edges.setdefault(s, key) == key
        groups[key].append((s, k, word, necklace(edges)))

    assert len(wind_to_edges) == len(groups)
    total = sum(map(len, groups.values()))
    assert total == comb(3 * n, n) * comb(2 * n, n)
    quad = cubic = free = 0
    based_missed = free_missed = 0
    for g in groups.values():
        if len(g) == 1:
            quad += 1
            cubic += 1
            free += 1
            continue
        assert len({word for _, _, word, _ in g}) == len(g)
        cycles = {}
        wedges = {}
        for s, k, word, route in g:
            normal = conjugacy(word)
            assert cycles.setdefault(route, normal) == normal
            assert wedges.setdefault(route, third(s, k)) == third(s, k)
        assert len(set(cycles.values())) == len(cycles)
        square = [k for _, k, _, _ in g]
        vol = [wedges[route] for *_, route in g]
        quad += len(set(square))
        cubic += len(set(vol))
        free += len(cycles)
        based_missed += sum(x == y for x, y in combinations(square, 2))
        free_missed += sum(
            vol[i] == vol[j] and g[i][-1] != g[j][-1]
            for i, j in combinations(range(len(g)), 2)
        )
    if n <= 3:
        assert (quad, cubic) == (total, free)
    return {
        "copies_per_direction": n,
        "all_cells": 6 * n * n,
        "retained": len(points),
        "omitted_centres_times_three": sorted(p for p, _, _, omit in cells(n) if omit),
        "winding_classes": len(groups),
        "based_quadratic_classes": quad,
        "based_words": total,
        "unbased_cubic_classes": cubic,
        "unbased_loops": free,
        "based_missed_pairs": based_missed,
        "unbased_missed_pairs": free_missed,
    }


def two_points():
    """Test every pair of punctures against the nine-step free-loop disagreements."""
    reader = ray_reader(3, [p for p, *_ in cells(3)])
    groups = defaultdict(list)
    for w in balanced(3):
        e = spatial(w)
        groups[tuple(sorted(e))].append(conjugacy(reader(e)))
    count = 0
    for g in groups.values():
        for u, v in combinations(g, 2):
            if u == v:
                continue
            count += 1
            # A missing letter in both reduced words can be discarded in advance.
            for i, j in combinations(sorted(set(map(abs, u + v))), 2):

                def image(w, i=i, j=j):
                    return conjugacy(x for x in w if abs(x) == i or abs(x) == j)

                assert image(u) == image(v)
    return count


def obstruction():
    """Check all 24 inner deletions and 60 same-side pairs on the nine-step board."""
    sites = list(cells(3))
    read = ray_reader(3, [p for p, _, _, _ in sites])
    record = [(read(spatial(w)), w) for w in balanced(3)]
    witnesses = []
    panels = [(i,) for i, (_, _, r, _) in enumerate(sites, 1) if r < 3]
    for side in permutations(range(3)):
        ids = [i for i, (_, b, r, _) in enumerate(sites, 1) if r == 3 and b == side]
        panels.extend(combinations(ids, 2))
    for omitted in panels:
        collisions = {}
        for word, w in record:
            reduced = tuple(x for x in word if abs(x) not in omitted)
            # Seek an actual based equality after deletion, between paths
            # that already differed without any starting mark.
            key = reduce_word(reduced)
            old, v = collisions.setdefault(key, (word, w))
            if old != word and conjugacy(old) != conjugacy(word):
                witnesses.append((omitted, v, w))
                break
        else:
            raise AssertionError(omitted)
    return dict(Counter(len(v) for v, _, _ in witnesses))


def depth(max_d=5):
    """Check the ordered-series recurrence using the project's Magnus implementation."""
    a, b = (1, 2), (2, 1)
    rows = []
    for d in range(1, max_d + 1):
        p, q = (magnus(w, d + 1) for w in (a, b))
        diff = {
            k: p.get(k, 0) - q.get(k, 0)
            for k in p.keys() | q.keys()
            if p.get(k, 0) != q.get(k, 0)
        }
        assert min(map(len, diff)) == d + 1
        target = (0,) + (1,) * d
        assert diff[target] == 2 ** ((d - 2) * (d - 1) // 2)
        assert necklace(a) == necklace(b)
        x, y = a + (3,), b + (3,)
        assert necklace(x) != necklace(y)
        c = Counter()
        for w, sign in ((x, 1), (y, -1)):
            for k, value in magnus(w, d + 2).items():
                c[necklace(k)] += sign * value
        assert min(len(k) for k, v in c.items() if v) == d + 2
        assert c[necklace(target + (2,))] == diff[target]
        rows.append([d, len(a), d + 1, d + 2, diff[target]])
        a, b = a + b, b + a
    return rows


def run():
    return {
        "minimum_panels": [census(n) for n in range(1, 5)],
        "deletion_witnesses_by_size": obstruction(),
        "nine_step_free_pairs_surviving_all_two_point_tests": two_points(),
        "order_d_blocks_first_based_first_marked_cyclic_coefficient": depth(),
    }
