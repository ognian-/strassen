"""Exhaustive branch observations over finite truncated polynomial rings."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, factorial


def reduce_rows(rows, p):
    # Reduced row echelon form identifies literal image subspaces.
    basis = {}
    for source in rows:
        a = tuple(source)
        for j, u in basis.items():
            if a[j]:
                t = a[j]
                a = tuple((x - t * y) % p for x, y in zip(a, u))
        if not any(a):
            continue
        pos = next(i for i, v in enumerate(a) if v)
        s = pow(a[pos], -1, p)
        a = tuple(s * x % p for x in a)
        for j, w in basis.items():
            if w[pos]:
                basis[j] = tuple((x - w[pos] * y) % p for x, y in zip(w, a))
        basis[pos] = a
    return tuple(basis[j] for j in sorted(basis))


def orthogonal(rows, p, width):
    basis = reduce_rows(rows, p)
    pivots = [next(i for i, t in enumerate(u) if t) for u in basis]
    for j in range(width):
        if j in pivots:
            continue
        v = [0] * width
        v[j] = 1
        for i, u in zip(pivots, basis):
            v[i] = -u[j] % p
        yield v


@lru_cache(None)
def power(p, N, x, d):
    # x encoded by its low digit first, no carries in coefficient arithmetic.
    if not d:
        return (1,) + (0,) * (N - 1)
    last = power(p, N, x, d - 1)
    return tuple(
        sum(last[i - j] * (x // (p**j) % p) for j in range(i + 1)) % p for i in range(N)
    )


def image(p, N, a):
    rows = []
    for d, t in product(range(len(a)), range(N)):
        row = tuple(b for x in a for b in (0,) * t + power(p, N, x, d)[: N - t])
        if any(row):
            rows.append(row)
    return reduce_rows(rows, p)


@lru_cache(None)
def conditions(p, N, a):
    return tuple(orthogonal(image(p, N, a), p, N * len(a)))


def local(p, N, a, k):
    n = len(a)
    relations = []
    for S in combinations(range(n), k):
        for v in conditions(p, N, tuple(a[i] for i in S)):
            u = [0] * (n * N)
            for j, i in enumerate(S):
                u[N * i : N * (i + 1)] = v[N * j : N * (j + 1)]
            relations.append(u)
    return n * N - len(reduce_rows(relations, p))


def tree(p, N, a):
    return [tuple(x % p**d for x in a) for d in range(N + 1)]


def profile(T, k):
    # Subset maximum and, independently, the sorted merge recurrence.
    n = len(T[0])
    costs = []
    for size in range(n + 1):
        best = None
        for A in combinations(range(n), size):
            y = sum(
                comb(b, 2) - comb(max(0, b - k + 1), 2)
                for row in T[1:]
                for b in Counter(row[i] for i in A).values()
            )
            if best is None or y < best:
                best = y
        costs.append(best)
    cols = [0] * n
    for row in reversed(T[1:]):
        for j in sorted(set(row)):
            I = [i for i, x in enumerate(row) if x == j]
            for t, (i, x) in enumerate(zip(I, sorted(cols[i] for i in I))):
                cols[i] = x + min(t, k - 1)
    assert costs == [sum(sorted(cols)[:i]) for i in range(n + 1)]
    return [max(i * m - d for i, d in enumerate(costs)) for m in range(1, len(T))]


def signature(T):
    return tuple(
        sum(row[i] == row[j] for row in T[1:])
        for i, j in combinations(range(len(T[0])), 2)
    )


def predicted(T, p, h):
    def falling(k):
        return factorial(p) // factorial(p - k)

    total = 1
    for i, here in enumerate(T[:-1]):
        for z in set(here):
            children = {y for x, y in zip(here, T[i + 1]) if x == z}
            total *= falling(len(children))
    count = Counter(T[1])
    b = len(count)
    l = sum(y > 1 for y in count.values())
    per = p ** (h - b - l) * falling(b) * (p - 1) ** l
    return total, per


def panel(p, N, n):
    tested = 0
    spectra = {}
    images = defaultdict(Counter)
    arity = Counter()
    for a in combinations(range(p**N), n):
        T = tree(p, N, a)
        key = signature(T)
        if key not in spectra:
            spectra[key] = [profile(T, k) for k in range(1, n + 1)]
        for m in range(1, N + 1):
            direct = len(image(p, m, a))
            assert direct == spectra[key][-1][m - 1]
            costs = []
            for k in range(1, n + 1):
                size = local(p, m, a, k)
                assert size == spectra[key][k - 1][m - 1]
                tested += 1
                costs.append(size)
            arity[m, costs.index(direct) + 1] += 1
        # The subset ranks are invariant under label permutations, the
        # embedding into the product is not. Recompute the latter for each.
        for b in permutations(a):
            k1 = signature(tree(p, N, b))
            images[k1][image(p, N, b)] += 1
        count, per = predicted(T, p, spectra[key][-1][-1])
        assert count % per == 0
    for key, collection in images.items():
        # Reconstruct the partitions directly from the labelled contacts.
        T = [(0,) * n]
        pairs = list(combinations(range(n), 2))
        for d in range(1, N + 1):
            seq = list(range(n))
            for (i, j), c in zip(pairs, key):
                if c >= d:
                    seq[j] = seq[i]
            T.append(tuple(seq))
        assert signature(T) == key
        count, per = predicted(T, p, len(next(iter(collection))))
        assert sum(collection.values()) == count and set(collection.values()) == {per}
    return {
        "field": p,
        "precision": N,
        "branches": n,
        "tests": tested,
        "tuples": sum(sum(y.values()) for y in images.values()),
        "trees": len(images),
        "classes": sum(len(y) for y in images.values()),
        "max_classes": max(map(len, images.values())),
        "arity": [[m, k, v] for (m, k), v in sorted(arity.items())],
    }


def common():
    p, N = 5, 4
    profiles = Counter()
    for u, v in permutations([i for i in range(p ** (N - 1)) if i % p >= 2], 2):
        if u % p == v % p:
            continue
        profiles[image(p, N, (0, p, p * u, p * v))] += 1
    assert len(profiles) == 30 and set(profiles.values()) == {125}
    # A two-label collision that separates after one identical insertion.
    before = [image(p, 2, L) for L in ((0, p), (0, 2 * p))]
    assert before[0] == before[1]
    after = [image(p, 2, L) for L in ((0, p, 3 * p), (0, 2 * p, 3 * p))]
    y = (0, 0, 0, 1, 0, 3)
    hit = [reduce_rows([*A, y], p) == A for A in after]
    assert hit == [True, False]
    return {
        "tuples": sum(profiles.values()),
        "classes": len(profiles),
        "multiplicity": next(iter(profiles.values())),
        "insert": hit,
    }


def run():
    return {
        "panels": [
            panel(*t) for t in ((2, 3, 4), (2, 3, 5), (3, 2, 4), (3, 3, 3), (5, 2, 3))
        ],
        "common": common(),
    }
