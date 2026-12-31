"""A marked reading of a product, with fresh gains after each observation."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from ..fiftynine.jacobi import area, matrix
from ..fiftynine.twisted import H, S, T, original, quotient, section_rows
from ..fortyseven.common import past


def rank(rows):
    d = {}
    for n in rows:
        while n:
            k = n.bit_length() - 1
            if k not in d:
                d[k] = n
                break
            n ^= d[k]
    return len(d)


V = range(8)
I = tuple(1 << j for j in V)


def mv(A, z):
    return sum(((x & z).bit_count() % 2) << j for j, x in enumerate(A))


def transpose(A):
    return tuple(mv(A, j) for j in I)


def times(A, B):
    B0 = transpose(B)
    return tuple(mv(B0, r) for r in A)


def concat(F):
    A = I
    for B in F:
        A = times(A, B)
    return A


def plus(A, B):
    return tuple(x ^ y for x, y in zip(A, B, strict=True))


def derivative(A, B):
    L = transpose(A)
    return [sum(r << (8 * i) for i in V if u >> i & 1) for u, r in product(L, B)]


def compare(F):
    widths = []
    shifts = []
    for i in range(len(F)):
        x = concat(F[:i])
        y = concat(F[i + 1 :])
        widths.append([rank(x), rank(y)])
        shifts.append(derivative(x, y))
    joint = rank(z for cols in shifts for z in cols)
    formula = sum(
        (a - c) * b
        for (a, b), (c, d) in zip(widths, widths[1:] + [[0, 0]], strict=True)
    )
    assert formula == joint
    costs = [a * b for a, b in widths]
    simultaneous = [0] * 64
    for t in shifts:
        simultaneous = plus(simultaneous, t)
    return [widths, joint, sum(costs), rank(simultaneous)]


def order(G, g):
    h = g
    n = 1
    while h:
        h = G[h][g]
        n += 1
    return n


def action():
    G, P, *_ = original()
    old = past(59, "twisted")
    split = quotient(G, P)[2]
    items = []
    for group, tag in [(G, "historical"), (split, "split")]:
        section = old[tag]["transport"]["minimum"]["chosen"]
        c = section_rows(group, P, section)
        count = Counter()
        for i, k, g in product(V, range(16), range(16)):
            j = P[k][i]
            q = group[g][k]
            assert c[i][q] == (c[i][k] ^ c[j][g])
            for a, b in product((0, 1), repeat=2):
                k1 = group[k][H if a else 0]
                g1 = group[g][H if b else 0]
                t = group[g1][k1]
                assert t == group[q][H if a != b else 0]
                assert c[i][k1] == (c[i][k] ^ a)
                count[(c[i][k1], c[j][g1], c[i][t])] += 1
        items.append([tag, sorted(count.items()), [order(group, i) for i in range(16)]])
    perm = [transpose(tuple(1 << j for j in v)) for v in P]
    repeated = []
    for g, B in enumerate(perm):
        d = next(i for i in (1, 2, 4) if concat([B] * i) == I)
        prices = []
        # Normalization by the last permutation turns each step into conjugation.
        delta = [0] * 64
        small = [0] * 8
        inv = transpose(B)
        for n in range(1, 17):
            U = concat([B] * (n - 1))
            W = concat([inv] * (n - 1))
            delta = plus(delta, derivative(U, W))
            small = plus(small, U)
            price = rank(delta)
            v = n & -n
            assert price == 64 // d * max(0, d + 1 - v) == 8 * rank(small)
            prices.append(price)
        repeated.append([g, d, prices])
    X = plus(perm[S], I)
    Y = plus(perm[T], I)
    paths = []
    for j in (0, 1):
        for h in range(1, 11):
            F = [(X, Y)[(i + j) % 2] for i in range(h)]
            paths.append([j, h, *compare(F)])
    return {"signs": items, "repeated": repeated, "paths": paths}


def probes():
    p = 13
    matrices = []
    for w, *_ in past(59, "colourcheck")["quartet"]["readings"]:
        assert len(w) == 202
        matrices.append(matrix(w))
    vectors = list(product(range(p), repeat=2))
    E = {z: [area(M, z, p) for M in matrices] for z in vectors}
    assert [E[1, 0], E[1, 2]] == [[7] * 4, [4, 10, 6, 5]]
    words = {}
    counts = Counter()
    common = Counter()

    def zero(u, r):
        return sum(1 << j for j, x in enumerate(E[u]) if (x + r) % p == 0)

    for z in vectors:
        kinds = {tuple(v for v in range(4) if x == E[z][v]) for x in E[z]}
        if z != (0, 0):
            assert min(E[z]) > 0
        common[len(kinds)] += 1
        for a, b in vectors:
            v, w = (z[0] - a) % p, (z[1] - b) % p
            t = ((a * w - b * v) * 7) % p
            x = zero(z, t)
            counts[x] += 1
            if (a, b) != (0, 0) and (v, w) != (0, 0):
                words.setdefault(x, [[a, b], [v, w], t, E[z], zero(z, -t)])

    def separate(a, b):
        return len({(a >> i & 1, b >> i & 1) for i in range(4)}) == 4

    crossed = [[a, b] for a, b in combinations(sorted(words), 2) if separate(a, b)]
    return {
        "masks": sorted(counts.items()),
        "witnesses": sorted(words.items()),
        "pairs": crossed,
        "fibres": sorted(common.items()),
    }


def powers():
    rows = []
    for k in range(1, 9):
        counts = []
        for n in range(1, 17):
            U = 2**k
            h = len({(1 - (1 - 2 * y) ** n) // 2 % U for y in range(U)})
            v = (n & -n).bit_length() - 1
            assert h == (U if v == 0 else 1 << max(0, k - 1 - v))
            counts.append(h)
        rows.append([k, counts])
    return rows


def wild():
    out = []
    for p in (3, 5, 7, 11, 13):

        def w(u, p=p):
            return ((1 - pow(u, p - 1, p * p)) // p) % p

        readings = [w(1 + p * i) for i in range(p)]
        assert readings == list(range(p))
        for i, j in product(range(p), repeat=2):
            assert w((1 + p * i) * (1 + p * j)) == (i + j) % p
        tests = []
        for e in range(1, 2 * p + 1):
            words = {
                tuple(int((x * e + i) % p == 0) for i in range(p - 1)) for x in range(p)
            }
            tests.append(len(words))
        out.append([p, readings, tests])
    return out


def run():
    return {"arrows": action(), "parity": powers(), "braid": probes(), "unit": wild()}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
