"""Six column singletons on a cap in the binary affine four-space."""

from itertools import combinations

import sympy as sp

CAP = (0, 1, 2, 4, 8, 15)
A = sp.Matrix([[(-1) ** ((i & j).bit_count()) for i in range(16)] for j in CAP])


def hit(U, Vs):
    # Simultaneous representations of a common full-support target by
    # nonzero coefficients on every selected row address.
    system = []
    for j, V in enumerate(Vs):
        system.append(
            A[:, U]
            .row_join(sp.zeros(6, 3 * j))
            .row_join(-A[:, V])
            .row_join(sp.zeros(6, 3 * (len(Vs) - 1 - j)))
        )
    K = sp.Matrix.vstack(*system).nullspace()
    if not K:
        return None
    K = sp.Matrix.hstack(*K)
    C = A[:, U] * K[: len(U), :]
    if any(not any(r) for r in C.tolist() + K.tolist()):
        return None
    return C


def run(times, inputs):
    # Under even sign changes and coordinate permutations the other
    # fifteen lines are the two-subsets of six positions.
    parts = set()
    for i in range(1, 16):
        w = [j for j in range(6) if A[j, i] < 0]
        if len(w) > 3:
            w = [j for j in range(6) if j not in w]
        parts.add(tuple(w))
    assert parts == set(combinations(range(6), 2))
    ans = []
    for U in ((0, 1), (0, 1, 2), (0, 1, 6)):
        possible = [
            V
            for V in combinations([i for i in range(16) if i not in U], 3)
            if hit(U, [V]) is not None
        ]
        triples = []
        for V, W in combinations(possible, 2):
            if set(V) & set(W):
                continue
            C = hit(U, [V, W])
            if C is None:
                continue
            assert C.rank() == 1
            L = C.rref()  # Find a nonzero column.
            v = C[:, L[1][0]]
            vertex = next(i for i in range(16) if A[:, i] * v[0] == v)
            assert vertex not in U + V + W
            triples.append([V, W, vertex])
        ans.append([U, possible, triples])
    assert not ans[0][1]
    return ans
