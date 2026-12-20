"""Dyck paths, the closure derivative and the two Theory 201 edge sets."""

from collections import Counter
from functools import cache
from math import comb, lcm


@cache
def trees(n):
    if n == 0:
        return ((),)
    return tuple((a, b) for k in range(n) for a in trees(k) for b in trees(n - k - 1))


def dyck(tree):
    return "(" + dyck(tree[0]) + ")" + dyck(tree[1]) if tree else ""


def matching(word):
    mates = [-1] * len(word)
    stack = []
    for i, s in enumerate(word):
        if s == "(":
            stack.append(i)
        else:
            j = stack.pop()
            mates[i], mates[j] = j, i
    return tuple(mates)


def loops(a, b):
    # Every noncrossing chord joins opposite parities. Follow alternating
    # chords starting on the even side, once around each loop.
    seen = 0
    count = 0
    for i in range(0, len(a), 2):
        if seen & (1 << i):
            continue
        count += 1
        j = i
        while True:
            seen |= 1 << j
            j = b[a[j]]
            if j == i:
                break
    return count


def loop_rows(n):
    states = [matching(dyck(tree)) for tree in trees(n)]
    return [bytes(loops(a, b) for b in states) for a in states]


def centered(rows, base=0):
    return [
        [
            v - row[base] - rows[base][j] + rows[base][base]
            for j, v in enumerate(row)
            if j != base
        ]
        for i, row in enumerate(rows)
        if i != base
    ]


def bareiss(matrix):
    a = [row[:] for row in matrix]
    last = sign = 1
    for i in range(len(a) - 1):
        if a[i][i] == 0:
            k = next(k for k in range(i + 1, len(a)) if a[k][i])
            a[i], a[k] = a[k], a[i]
            sign *= -1
        pivot = a[i][i]
        for r in a[i + 1 :]:
            factor = r[i]
            for j in range(i + 1, len(a)):
                r[j] = (pivot * r[j] - factor * a[i][j]) // last
        last = pivot
    return sign * a[-1][-1]


def rank2(bits):
    pivots = {}
    for z in bits:
        while z:
            p = z.bit_length()
            if p not in pivots:
                pivots[p] = z
                break
            z ^= pivots[p]
    return len(pivots)


def binary_rows(d):
    return [int("".join(str((v // 2) % 2) for v in row), 2) for row in d]


def bounded(n, height):
    """Count Dyck paths of height at most height by walking in the strip."""
    paths = [1] + [0] * height
    for _ in range(2 * n):
        paths = [a + b for a, b in zip([0] + paths, paths[1:] + [0])]
    return paths[0]


def smith(n):
    """Invariant factors, by maximum height. Omit the unique height-one path."""
    out = Counter()
    prev, factor = 1, 2
    for h in range(2, n + 1):
        factor = lcm(factor, 2 * ((h + 1) // 3))
        size = bounded(n, h)
        out[factor] += size - prev
        prev = size
    return dict(out)


def order_tail(n, period):
    def b(i):
        return comb(2 * n, n - i) if i <= n else 0

    return sum(b(i - 1) - 2 * b(i) + b(i + 1) for i in range(period, n + 2, period))


def arithmetic():
    # The determinant identity uses signed exponents, even at large sizes.
    for n in range(2, 45):
        for period in range(3, n + 2):
            assert bounded(n, n) - bounded(n, period - 2) == order_tail(n, period)
    result = []
    for n in range(2, 12):
        record = dict(n=n, factors=smith(n))
        if n <= 8:
            d = centered(loop_rows(n))
            assert all(v % 2 == 0 for row in d for v in row)
            record["binary_rank_half"] = rank2(binary_rows(d))
            assert record["binary_rank_half"] == record["factors"][2]
            if n <= 6:
                record["absolute_determinant"] = abs(bareiss(d))
        result.append(record)
    return result


def rotations(tree):
    if tree:
        a, b = tree
        if a:
            yield a[0], (a[1], b)
        if b:
            yield (a, b[0]), b[1]
        for t in rotations(a):
            yield t, b
        for t in rotations(b):
            yield a, t


def edges(n):
    index = {t: i for i, t in enumerate(trees(n))}
    diagrams = {matching(dyck(t)): i for t, i in index.items()}
    assoc = {
        (i, index[u]) for t, i in index.items() for u in rotations(t) if i < index[u]
    }
    tl = set()
    for a, i in diagrams.items():
        # Left and right generators reconnect adjacent points on the top
        # and bottom, omitting the two cuts between top and bottom.
        for j in range(2 * n - 1):
            if j == n - 1 or a[j] == j + 1:
                continue
            b = list(a)
            u, v = a[j : j + 2]
            b[u], b[v] = v, u
            b[j], b[j + 1] = j + 1, j
            tl.add(tuple(sorted((i, diagrams[tuple(b)]))))
    return {"shared": assoc & tl, "rotation_only": assoc - tl, "tl_only": tl - assoc}


def edge_stats(rows, bits, pairs):
    incidence = rank2((1 << i) ^ (1 << j) for i, j in pairs)
    images = [bits[i] ^ bits[j] for i, j in pairs]
    variation = Counter(
        max(abs(a - b) for a, b in zip(rows[i], rows[j])) for i, j in pairs
    )
    return dict(
        edges=len(pairs),
        variation=dict(sorted(variation.items())),
        components=len(rows) - incidence,
        incidence_rank=incidence,
        rank_half_mod_two=rank2(images),
        distinct_changes=len(set(images)),
        invisible=images.count(0),
    )


def kernel_spectrum(bits):
    """Relations among vertex signals of even total weight, including vertex 0."""
    pivots, relations = {}, [0]
    for i, b in enumerate(bits):
        z, word = 2 * b + 1, 1 << i
        while z:
            p = z.bit_length()
            if p not in pivots:
                pivots[p] = z, word
                break
            v, w = pivots[p]
            z, word = z ^ v, word ^ w
        if not z:
            relations += [r ^ word for r in relations]
    best = min(relations[1:], key=int.bit_count)
    return dict(
        weights=dict(sorted(Counter(r.bit_count() for r in relations).items())),
        support=[i for i in range(len(bits)) if best & (1 << i)],
    )


def planar():
    rows = loop_rows(6)
    bits = [0] + binary_rows(centered(rows))
    return dict(
        vertices=len(rows),
        signals=len(set(bits)),
        differences=len({a ^ b for i, a in enumerate(bits) for b in bits[:i]}),
        kernel=kernel_spectrum(bits),
        sectors={k: edge_stats(rows, bits, s) for k, s in edges(6).items()},
    )
