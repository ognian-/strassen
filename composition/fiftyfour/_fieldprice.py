"""Literal shell offsets and exact conditional binary ranks on a finite tree."""

from collections import defaultdict
from fractions import Fraction
from functools import cache
from heapq import heapify, heappop, heappush

from ._compass import address, board, place, ring
from ._tuplereads import unpack, width


def code(index, n):
    if not 0 <= index < n:
        raise ValueError((index, n))
    b = width(n)
    z = (1 << b) - n
    return (index, b - 1) if index < z else (index + z, b)


def huffman(weights):
    # Creation order breaks all ties. Reassign canonical words by length
    # then increasing symbol within each length.
    symbols = sorted(weights)
    if not symbols or any(weights[s] <= 0 for s in symbols):
        raise ValueError(weights)
    n = len(symbols)
    H = [(weights[s], i) for i, s in enumerate(symbols)]
    heapify(H)
    parent = []
    while len(H) > 1:
        a, i = heappop(H)
        b, j = heappop(H)
        heappush(H, (a + b, n + len(parent)))
        parent.append((i, j))
    depth = [0] * (2 * n - 1)
    for k in range(n - 2, -1, -1):
        a, b = parent[k]
        depth[a] = depth[b] = depth[n + k] + 1
    v = p = 0
    table = {}
    for i in sorted(range(n), key=lambda j: (depth[j], j)):
        t = depth[i]
        v <<= t - p
        table[symbols[i]] = v, t
        v += 1
        p = t
    assert v == 1 << p
    return table


def offset(b, x, y, local):
    r = ring(b, x, y)
    if r == 0:
        return 0, 1
    if b == "triangle":
        if not local:
            return x, r + 1
        # East, north, west, south as the starts of the four half-open sides.
        for side in range(4):
            if x > 0 and y >= 0:
                return side * r + y, 4 * r
            x, y = y, -x
        raise AssertionError
    start, size = (
        (2 + 3 * r * (r - 1), 6 * r) if b == "hex" else (1 + (2 * r - 1) ** 2, 8 * r)
    )
    return address(b, x, y) - start, size


@cache
def raw(b, o, i, j):
    B = board(b)
    if o == 1:
        x, y = B.coords[j - 1]
    elif o == 2:
        x, y = place(b, j - i + 1)
    elif o == 3:
        x, y = B.move(i, j)
    else:
        raise ValueError(o)
    a, n = offset(b, x, y, o == 3)
    return code(a, n)


def direct(b, o, start, word):
    v = n = 0
    i = start
    for j in word:
        a, k = raw(b, o, i, j)
        v = (v << k) | a
        n += k
        i = j
    return v, n


@cache
def uniform(n):
    b = width(n)
    return n * b - ((1 << b) - n)


def sequential(L, m):
    if len(L) == 1:
        return 0
    assert m > 0
    groups = defaultdict(list)
    for u in L:
        groups[u & 31].append(u >> 5)
    n = len(groups)
    return sum(
        len(X) * code(i, n)[1] + sequential(X, m - 1)
        for i, (_, X) in enumerate(sorted(groups.items()))
    )


def lookup(b, o, m, L):
    groups = defaultdict(list)
    for (n, p, z), F in L:
        groups[n, p].append((z, F))
    columns = [0] * 10
    for (n, p), items in groups.items():
        w = {z: len(F) for z, F in items}
        assert len(w) == len(items)
        T = sum(w.values())
        words = huffman(w)
        count = direct_bits = steps = joint = obs = 0
        start = p[-1] if p else 1
        for z, F in items:
            f = w[z]
            # Conditional mass (f/T)*(1/f) = 1/T for each word.
            observed = Fraction(f, T)
            assert observed / len(set(F)) == Fraction(1, T)
            obs += f * words[z][1]
            joint += uniform(f)
            steps += sequential(F, m)
            D = {direct(b, o, start, unpack(x, m)): x for x in F}
            assert len(D) == f
            direct_bits += sum(n for v, n in D)
            count += f
        ideal = uniform(T)
        assert count == T
        assert obs + joint >= ideal and joint <= min(steps, direct_bits)
        totals = (
            T,
            ideal,
            obs,
            direct_bits,
            steps,
            joint,
            1,
            int(obs + joint == ideal),
            int(steps == joint),
            int(direct_bits == joint),
        )
        columns = [v + t for v, t in zip(columns, totals)]
    return columns
