"""LXI. Nonstationary two-block interventions on the pooled golden readings."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ..sixty.calibrationsparity import (
    ATOMS,
    LEGENDS,
    T,
    array,
    atom,
    dot,
    operator,
    saturated,
)
from ..sixty.calibrationssupport import add, mul
from ..sixty.calibrationsunions import MASKS, modulo
from .calibrations import save


def basis(rows):
    B = {}
    for v in rows:
        add(B, v)
    return tuple(B.values())


def merge(X):
    return basis(v for A in X for v in A)


def physical(data, a, b):
    return basis(
        r for (i, j, k, h), r in data.items() if a >> i & a >> j & b >> k & b >> h & 1
    )


def join(A, B):
    return basis(mul(x, y) for x, y in product(A, B))


def parity():
    W = np.array([atom(X) for X in product(LEGENDS[:3], repeat=4)], np.int32) @ (
        1 << np.arange(16)
    )
    levels = np.array([0])
    hist = []
    for _ in range(5):
        levels = np.unique(np.r_[levels, (levels[:, None] ^ W).ravel()])
        hist.append(len(levels))
    U = set(range(65536)) - set(map(int, levels))
    a = sum((x % 2) << i for i, x in enumerate(T))
    b = sum((i.bit_count() % 3 != 0) << i for i in range(16))
    assert {x for x in U if x ^ b in U} == {a, a ^ b}
    return [hist, sorted(U), a, b]


def run():
    data = operator()
    F = [physical(data, *m) for m in MASKS]
    G = physical(data, 31, 31)
    pos = ((0, 0), (0, 1), (0, 3))
    D = [data[i, i, j, j] for i, j in pos]
    assert len(basis(D)) == len(G) == 3 and len(basis(G + tuple(D))) == 3
    doubled = [mul(D[i], D[j]) for i, j in ((0, 0), (0, 1), (1, 1))]
    assert len(basis(doubled)) == 3 and len(basis(doubled + D)) == 3
    for i, v in enumerate([*D, *doubled]):
        assert v[0] * v[10] - v[2] * v[8] == (50 if i == 2 else 0)
        assert dot(T, v) == (5 if i < 3 else 25)
        assert all(not x or j in {0, 2, 8, 10} for j, x in enumerate(v))
    U = {(i, j): join(F[i], [D[j]]) for i, j in product(range(4), range(3))}
    for H in F:
        assert len(join(H, H)) == 15
    for (i, j), A in U.items():
        assert A == join([D[j]], F[i])
        assert len(A) == len(F[i])
        assert len(join(A, F[i])) == 15

    # Counting directed histories modulo their common row span.
    census = []
    for k in range(1, 5):
        groups = Counter(len(merge(U[g] for g in C)) for C in combinations(U, k))
        census.append(sorted(groups.items()))
    blocks = {}
    sparse = [
        [52, 69, 137, -188],
        [1, -10, -105, -200, -209],
        [4, 92, 117, 152, 186],
        [52, 69, 137, -188],
    ]
    for i, H in enumerate(F):
        A = join(G, H)
        V = merge(U[i, j] for j in range(3))
        assert len(A) == len(V) == len(basis(A + V)) == 14
        P = sparse[i]
        terms = []
        for z in P:
            f = list(ATOMS[abs(z) - 1])
            if i == 3:
                a, b = f[0]
                f[0] = (a + b, a + 2 * b)
            terms.append((1 if z > 0 else -1, *f))
        R = array(terms)
        assert all(dot(v, R) == dot(v, T) for v in V)
        w = [(1, 2), (0, 1), (2, 3), (3, 5)][i]
        a, b = w
        assert abs(a * (a + b) - b * b) == 1
        assert all(v[5] * a + (v[7] + v[13]) * b + v[15] * (a + b) == 0 for v in V)
        assert modulo(saturated(V)) == len(P)
        blocks["ABCD"[i]] = [w, terms, R]
    quartet = [(0, 0), (0, 1), (0, 2), (1, 0)]
    faces = []
    for k in range(1, 5):
        for C in combinations(quartet, k):
            A = merge(U[g] for g in C)
            faces.append([C, len(A), modulo(saturated(A))])
    assert faces[-1][1:] == [15, 6]
    return {
        "masks": MASKS,
        "shifts": [[i, j, list(D[k])] for k, (i, j) in enumerate(pos)],
        "doubled": doubled,
        "stages": census,
        "three": blocks,
        "four": faces,
        "binary": parity(),
    }


if __name__ == "__main__":
    save(run())
