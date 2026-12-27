"""The smallest missed common insertion condition on polynomial traces and RDIC."""

from itertools import combinations

import numpy as np
import sympy as sp

from ..liv_pilot.branches import reduce_rows
from .branchstates import literal, panels


def evaluations(c, n=5):
    # Constant term through fourth powers of X, with four powers of t.
    a = np.zeros((n, 4), dtype=int)
    a[:, 1] = range(n)
    a[2, 3] = c
    A = np.zeros((4 * n, 4 * n), dtype=int)
    for i, b in enumerate(a):
        u = np.array([1, 0, 0, 0])
        for j in range(n):
            for k in range(4):
                A[4 * i + k : 4 * i + 4, 4 * j + k] = u[: 4 - k]
            u = np.convolve(u, b)[:4]
    return A


def run(times, inputs):
    panel = panels(5, 4, (2,), (15, 20))
    assert panel["partitions"] == [[1, 25], [5, 5], [5, 5], [25, 1]]
    # Every singleton address, including arbitrary later coefficients.
    singles = [5 * z + 25 * j for z in (3, 4) for j in range(25)]
    now = set()
    either = set()
    both = set()
    J = sp.Matrix([[-1, 1, -1], [-1, -3, 3], [2, 0, 0], [-1, 1, -1]])
    S = sp.Matrix([[-1, 0, 0, 1]])
    v = sp.Matrix([0, 1, 1])
    assert (J * v).is_zero_matrix and (S * J).is_zero_matrix
    w = sp.Matrix([1, -4, 6, -4, 1])
    W = sp.zeros(20, 1)
    for i, x in enumerate(w):
        W[4 * i + 3] = x
    zero = sp.Matrix(evaluations(0))
    assert zero.rank() == 10 and (W.T * zero).is_zero_matrix
    projected = []
    for c in range(5):
        old = (0, 5, 10 + 125 * c)
        now.add(literal(5, 4, old))
        either.add(tuple(literal(5, 4, (*old, u)) for u in singles))
        both.add(literal(5, 4, (*old, 15, 20)))
        A = sp.Matrix(evaluations(c))
        assert A.rank() == 10
        y = A[:, 4]
        assert W.dot(y) == 6 * c
        err = W * (W.dot(y) / W.dot(W))
        assert zero.row_join(y - err).rank() == 10
        assert err.dot(err) * v.dot(v) == sp.Rational(36 * c * c, 35)
        # Direct sums of the actual regular complex in every degree.
        T = [sp.kronecker_product(A, sp.eye(k)) for k in (3, 4, 1)]
        for t, B in enumerate((J, S)):
            D = sp.kronecker_product(sp.eye(20), B)
            assert D * T[t] == T[t + 1] * D
        # Every deletion makes the two images agree, over Q and F5.
        for nodes in combinations(range(5), 4):
            keep = [4 * i + j for i in nodes for j in range(4)]
            G = A[keep, :]
            H = zero[keep, :]
            assert G.row_join(H).rank() == G.rank() == H.rank() == 10
            assert reduce_rows(G.T.tolist(), 5) == reduce_rows(H.T.tolist(), 5)
        projected.append([c, int(W.dot(y)), str(err.dot(err) * v.dot(v))])
    assert (len(now), len(either), len(both)) == (1, 1, 5)
    return {
        "panel": panel,
        "letters": len(singles),
        "choices": [len(now), len(either), len(both)],
        "weights": list(map(int, w)),
        "scores": projected,
        "complex_dimensions": [60, 80, 20],
        "trace_rank": 10,
    }
