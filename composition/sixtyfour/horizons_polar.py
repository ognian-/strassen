"""One binary linear system for pins, pairs, triples, planes and tetrahedra."""

from collections import defaultdict
from functools import reduce
from itertools import combinations, permutations, product
from operator import xor

from ..sixtythree.horizons_polar import C, H
from ._write import emit

R = tuple(range(1, 8))


def dot(v, z):
    return (v & z).bit_count() % 2


def lin(rows):
    ker = {}
    for x, val in rows:
        while x and x.bit_length() in ker:
            a, b = ker[x.bit_length()]
            x ^= a
            val ^= b
        if not x:
            if val:
                return 0
            continue
        ker[x.bit_length()] = x, val
    return 2 ** (21 - len(ker))


def solve(rows):
    I = set(R)
    eq = []
    tot = 0
    kind = []

    def form(r, z):
        return r << (3 * (z - 1)) if z else 0

    for r, g in enumerate(rows, 1):
        if not g:
            kind.append("pin")
            eq.extend((form(r, z), 0) for z in R)
            continue
        D = reduce(xor, g)
        L = {i ^ j for i, j in combinations(g, 2)}
        if len(L) == 6:
            L = set(R)
        I.intersection_update(L)
        tot ^= reduce(xor, (form(r, z) for z in R if dot(g[0], z)), 0)
        if len(g) == 2:
            kind.append("pair")
            for h in (0, 1):
                eq.append((reduce(xor, (form(r, z) for z in R if dot(D, z) == h)), 0))
        elif len(g) == 4 and D:
            kind.append("tetra")
            eq.extend(
                (form(r, i) ^ form(r, j) ^ form(r, i ^ j), 0)
                for i, j in combinations(R, 2)
            )
        else:
            (v,) = (v for v in R if all(not dot(v, l) for l in L))
            eq.extend((form(r, i) ^ form(r, i ^ v) ^ form(r, v), 0) for i in R)
            if len(g) == 4:
                kind.append("plane")
                p = 1 - dot(v, g[0])
                eq.append((form(r, v), p))
            else:
                kind.append("triple")
    eq.append((tot, 0))

    def half(u, w, x, y, z):
        s = 0
        for r, (k, g) in enumerate(zip(kind, rows, strict=True), 1):
            a, b = dot(r, y), dot(r, z)
            s ^= a * b
            if k == "pin":
                continue
            if k == "plane":
                # On a plane row restore ab via its prescribed derivative.
                v = next(v for v in R if all(not dot(v, g[0] ^ i) for i in g))
                p = 1 - dot(v, g[0])
                s ^= p * b if v == u else p * a if v == w else (1 - p) * a
                continue
            t = next(i for i in range(8) if dot(i, u) == a and dot(i, w) == b)
            l = next(i for i in R if not (dot(i, u) or dot(i, w)))
            extra = next(i for i in R if dot(l, i))
            if dot(t, extra) != dot(r, x):
                t ^= l
            e = reduce(xor, g)
            if k == "pair":
                s ^= int(t in g)
            if k == "triple":
                s ^= int(t in g and t ^ l != e)
            if k == "tetra":
                s ^= int(t in g and (l == e or (t ^ l) in g))
        return s

    if any(rows):
        for l in sorted(I):
            u, w, _ = [z for z in R if not dot(z, l)]
            p = half(u, w, 0, 0, 0)
            extra = next(i for i in R if dot(l, i))
            c = sum(form(r, extra) for r in (1, 2, 4) if half(u, w, r, 0, 0) ^ p)
            a = sum(form(r, u) for r in (1, 2, 4) if half(u, w, 0, r, 0) ^ p)
            b = sum(form(r, w) for r in (1, 2, 4) if half(u, w, 0, 0, r) ^ p)
            eq.append((a ^ b ^ c, p))
    n = lin(eq)
    eq.extend(
        (form(r, i) ^ form(r, j) ^ form(r, i ^ j), 0)
        for i, j in combinations(R, 2)
        for r in (1, 2, 4)
    )
    m = lin(eq)
    if I:
        assert bool(m) == bool(n)
    return sorted(I), n, m


def check(rows):
    ids = [0]
    K = [{0}]
    for r, g in enumerate(rows, 1):
        k = set(range(8)) - set(g) if g else {0}
        K.append(k)
        ids.extend(8 * r + i for i in sorted(k))
    lines = sum(
        any(x ^ y in K[i ^ j] for x in K[i] for y in K[j])
        for i, j in combinations(R, 2)
        if i ^ j > j
    )
    I, n, m = solve(rows)
    d = H.saturation(C[ids])
    assert d == (1 if n else 2 if lines else 4), (rows, I, n, m, d, lines)
    return [rows, I, n, m, lines, d]


def run():
    T = []
    for g in combinations(range(8), 4):
        T.append(check([g] + [()] * 6))

    def line(v, p):
        return tuple(j for j in range(8) if dot(j, v) != p)

    for bit in (0, 1, 7, 9, 13, 35, 64, 127):
        for vs in (R, [1] * 7, (1, 1, 1, 2, 2, 2, 3)):
            rows = [line(v, (bit >> i) & 1) for i, v in enumerate(vs)]
            for a in (None, (), (1, 6), (0, 1, 4), (1, 3, 5, 6)):
                T.append(check([a if a is not None else rows[0], *rows[1:]]))
    q = (0, 1, 2, 4)
    for t in (0, 1, 3, 7):
        T.append(check([tuple(j ^ t for j in q)] * 7))
    pol = [tuple(z ^ 3 for z in q), (), (1, 2, 3), (0, 2, 4, 6), (1, 2), (4, 6, 7), q]
    for i in range(24):
        T.append(
            check([tuple(j ^ (i % 8) for j in pol[(i + r) % 7]) for r in range(7)])
        )
    word = [0, 0, 0, 4, 0, 2, 1, 7]
    h = check([line(r, int(r == 7)) for r in R])
    for r, z in product(R, range(8)):
        assert dot(r, word[z] ^ word[z ^ r]) == int(r == 7)
    table = H.frames()["tables"]
    blocks = defaultdict(set)
    receipts = defaultdict(set)
    prices = [check([q, g] + [()] * 5)[-1] for g in (q, tuple(i ^ 3 for i in q))]
    for a, b, c in permutations(R, 3):
        if a ^ b == c:
            continue
        L = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        signs = tuple(H.octonion(L[i], L[j])[0] for i, j in product(range(8), repeat=2))
        words = tuple(tuple((k >> x & 1, k >> (x + 8) & 1) for k in table) for x in L)
        p = tuple(prices[1 - row[0][1]] for row in words[1:])
        assert p.index(1) + 1 == L.index(7)
        blocks[signs].add(p)
        receipts[signs, p].add(words)
    return {
        "examples": T,
        "nonlinear": h,
        "prices": prices,
        "signed": [len(blocks), sorted(set(map(len, blocks.values())))],
        "together": [len(receipts), sorted(set(map(len, receipts.values())))],
    }


if __name__ == "__main__":
    emit(run)
