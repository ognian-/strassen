"""Affine independent extensions, transported grades and true edit residuals."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations, permutations, product
from math import gcd
from operator import xor

import numpy as np

from ..fiftynine.addressjets import old
from ..fiftyseven.horizons_geometry import octonion
from .horizons import emit


def parity(x):
    return x.bit_count() & 1


def matrix(d, types):
    live = {1 << i: b for i, b in enumerate(types)}
    entries = [(0, 0)]
    for i in range(1, 8):
        entries.extend((i, j) for j in live.get(i, (0,)))
    H = lambda k: np.array(
        [[1 - 2 * parity(i & j) for i in range(k)] for j in range(k)]
    )
    return np.kron(H(8), H(1 << d))[[i * (1 << d) + j for i, j in entries]]


def saturation(A):
    B = A.copy()
    H = {}
    for i in range(len(B)):
        while True:
            x = int.from_bytes(np.packbits(B[i] & 1, bitorder="little"), "little")
            h = 1 << i
            while x and x.bit_length() in H:
                a, b = H[x.bit_length()]
                h ^= b
                x ^= a
            if x:
                H[x.bit_length()] = x, h
                break
            v = B[[j for j in range(i + 1) if h >> j & 1]].sum(0)
            assert not (v % 2).any()
            B[i] = v // 2
    sums = B.reshape(len(B), 8, -1).sum(1)
    assert (sums == sums[:, 0, None]).all()
    return gcd(*map(int, sums[:, 0]))


def obstruction(B, n):
    x = [v ^ B[0] for v in B[1:]]
    choices = [
        i
        for i in range(1 << len(x))
        if reduce(xor, (v for j, v in enumerate(x) if i >> j & 1), 0) == B[0]
    ]
    assert len(choices) == 1
    k = choices[0]
    pairs = list(combinations(range(n), 2))
    ans = 0
    for i, j in combinations(range(len(x)), 2):
        if (k >> i) & (k >> j) & 1:
            a, b = x[i], x[j]
            ans ^= sum(
                (((a >> r) & (b >> s)) ^ ((b >> r) & (a >> s))) % 2 << t
                for t, (r, s) in enumerate(pairs)
            )
    return ans


def compare():
    x, y, z = (1, 2, 3), (1, 4, 5), (1, 6, 7)
    a = (1, 2, 4, 8, 15)
    records = []
    for d, T in [
        (3, [x, y]),
        (3, [x, y, z]),
        (4, [a]),
        (4, [a, a]),
        (4, [tuple(range(1, 16))]),
    ]:
        v = saturation(matrix(d, T))
        w = reduce(xor, (obstruction(b, d) for b in T), 0) if len(T[0]) <= 5 else None
        if w is not None:
            assert v == 1 + bool(w)
        records.append([d, T, w, v])
    # All affinely independent five-element lists in four nuisance bits.
    # Pin a linear choice to zero with the other four characters.
    pool = []
    for b in combinations(range(1, 16), 5):
        if reduce(xor, b) != 0:
            continue
        if (
            len({reduce(xor, s, 0) for i in range(5) for s in combinations(b[:4], i)})
            != 16
        ):
            continue
        pool.append(b)
    outcomes = Counter(obstruction(b, 4) for b in pool)
    assert 0 not in outcomes
    for w in sorted(outcomes):
        b = next(b for b in pool if obstruction(b, 4) == w)
        assert saturation(matrix(4, [b])) == 2
    return {
        "representatives": records,
        "forms": sorted(outcomes.items()),
        "pop": len(pool),
    }


def frames():
    source = old(60, "observations_controller")
    tables = [t[0] for t in source["types"]]
    assert tables[0] == 32768 and sum(t[1] for t in source["types"]) == 3404

    def cross(z):
        return (z & 6 == 6) + 2 * (z & 5 == 5) + 4 * (z & 3 == 3)

    def residual(z):
        return tuple((w >> z & 1, w >> (z + 8) & 1) for w in tables)

    grades = {}
    examples = []
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        T = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)

        def covector(x, T=T):
            return sum(parity(T[1 << i] & x) << i for i in range(3))

        X = tuple(covector(cross(T[z])) for z in range(8))
        E = tuple(cross(z) ^ X[z] for z in range(8))
        assert all(E[x] ^ E[y] == E[x ^ y] for x, y in product(range(8), repeat=2))
        u = T.index(7)
        assert all(
            parity(r & (X[z] ^ X[z ^ r])) == (r == u)
            for r, z in product(range(8), repeat=2)
        )
        signs = tuple(octonion(T[i], T[j])[0] for i, j in product(range(8), repeat=2))
        grades[T] = (signs, E, u, tuple(residual(z) for z in T))
        if (a, b, c) in ((1, 2, 4), (2, 1, 4), (1, 2, 5)):
            examples.append([a, b, c, u, E])
    assert len(grades) == 168

    def census(table):
        seen = defaultdict(list)
        for t, (s, e, u, out) in grades.items():
            seen[tuple((s, e, u, out)[i] for i in table)].append((t, e, u, out))
        alltypes = Counter()
        for v in seen.values():
            costs = [len({row[i] for row in v}) for i in range(1, 4)]
            states = len({tuple(row[-1][i] for row in v) for i in range(8)})
            alltypes[(*costs, states)] += 1
        return [table, len(seen), sorted(alltypes.items())]

    identity = tuple(range(8))
    g = grades[identity]
    v = next(t for t, x in grades.items() if x[0] == g[0] and x[2] != g[2])
    return {
        "acts": source["acts"],
        "tables": tables,
        "examples": examples,
        "witness": v,
        "panels": [census(q) for q in ([], [0], [1], [2], [3], [0, 1], [0, 2])],
    }


def run():
    return {"cubes": compare(), "frames": frames()}


if __name__ == "__main__":
    emit(run)
