"""Terminals that cannot lift to the polynomial on the two physical readings."""

from functools import cache, reduce
from operator import xor

from ..sixtyfour.observations_digits import D, design, past
from ._write import emit

RAW = [
    [3, 0, 3, 4, 4, 1, 4, 1, 6, 0, 6, 4, 4, 6, 4, 6],
    [1, 4, 6, 5, 1, 4, 6, 5, 0, 1, 0, 0, 1, 1, 1, 0],
    [5, 1, 6, 0, 5, 6, 6, 6, 3, 1, 3, 0, 6, 2, 6, 2],
    [5, 2, 5, 6, 2, 5, 3, 3, 2, 2, 2, 6, 2, 5, 5, 5],
    [1, 3, 1, 3, 0, 3, 1, 4, 1, 3, 2, 3, 0, 3, 2, 4],
    [4, 2, 4, 1, 3, 2, 5, 0, 4, 4, 4, 1, 3, 4, 5, 0],
    [4, 5, 0, 0, 6, 2, 0, 0, 4, 5, 5, 5, 6, 2, 3, 3],
    [1, 6, 2, 2, 1, 0, 2, 2, 5, 6, 2, 2, 5, 0, 0, 0],
]


def depth(row):
    @cache
    def tree(S, d):
        t = 127
        for z in S:
            t &= row[z]
            if not t:
                break
        if t:
            return t
        if not d:
            return None
        for h in range(10):
            U = tuple(z for z in S if z >> h & 1)
            if len(U) in (0, len(S)):
                continue
            L = tree(U, d - 1)
            if L:
                R = tree(tuple(z for z in S if not z >> h & 1), d - 1)
                if R:
                    return [h, R, L]
        return None

    S = tuple(z for z in range(len(row)) if row[z] != 127)
    for d in range(5):
        if r := tree(S, d):
            return [d, r]
    raise ValueError


def run():
    L = past(65, "observations_digits")["schedule"]
    M = [[127] * 1024 for _ in D]
    Y = []
    for A in L:
        C, X = design(*A["pair"])
        index = {p: i for i, p in enumerate(C)}
        exact = {}
        for i, T in enumerate(D):
            for z, m in T.items():
                for e in range(2):
                    k = RAW[i][z % 16]
                    c = 2 * m + e
                    t = X[z + e * 1024]
                    assert exact.setdefault((t, k), c) == c
        fail = []
        for k, W in enumerate(A["decoder"]):
            out = [sum((v >> j & 1) << index[p] for p, v in W) for j in range(10)]
            for t, x in enumerate(X):
                y = sum(((w & x).bit_count() & 1) << j for j, w in enumerate(out))
                for i, T in enumerate(D):
                    if (m := T.get(t % 1024)) is not None and 2 * m + t // 1024 != y:
                        M[i][t % 1024] &= ~(1 << k)
            points = [
                (z + e * 1024, 2 * m + e)
                for i, T in enumerate(D)
                for z, m in T.items()
                if RAW[i][z % 16] == k
                for e in range(2)
            ]
            base = {}
            for j, (z, t) in enumerate(points):
                h = 1 << j
                x = X[z]
                while x and x.bit_length() in base:
                    a, b, c = base[x.bit_length()]
                    x ^= a
                    t ^= b
                    h ^= c
                if x:
                    base[x.bit_length()] = x, t, h
                elif t:
                    w = [p for j, p in enumerate(points) if h >> j & 1]
                    assert not reduce(xor, (X[z] for z, _ in w)) and reduce(
                        xor, (t for _, t in w)
                    )
                    fail.append([k, len(base), w])
                    break
        Y.append(
            [
                A["pair"],
                len(C),
                len(exact),
                [q[0] for q in fail],
                min(fail, key=lambda p: len(p[-1])),
            ]
        )
    return {
        "raw": [depth([1 << k for k in row]) for row in RAW],
        "failures": Y,
        "installed": [depth(r) for r in M],
        "plan": RAW,
    }


if __name__ == "__main__":
    emit(run)
