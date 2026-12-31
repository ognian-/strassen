"""LX. One early axis response changes which of two later menus is cheaper."""

import itertools as it

import numpy as np
from sympy import Matrix

from .lieorders import emit
from .lieproducts import E, I, off, rank

H = [0, 1, 4, 5]
C = [6, 7, 2, 3]
J, K, L, D = (4, 5), (4, 6), (5, 6), (6, 7)
ALL = list(it.combinations(range(4, 8), 2)) + [(4, 5, 6, 7)]


def axes():
    eq = {}
    for key in ALL:
        M = []
        for pi in it.permutations(C):
            for signs in it.product([-1, 1], repeat=4):
                U = I.copy()
                U[C] = I[list(pi)] * np.array(signs)[:, None]
                # e4 * e5 = e1 remains fixed on the quaternion block.
                out = I
                for k in key:
                    A = U @ np.einsum("i,ijk->jk", U[k], E) @ U.T
                    out = out @ A
                M.append(off(out))
        eq[key] = np.array(M)
    return eq


def edge(i, j):
    return [I[i] + I[j], I[j] - I[i]]


def directed(i, j):
    return [I[i], I[j]]


def complex_terms(first):
    terms = []
    for a in [1, -1]:
        for x, y in [(1, 0), (0, 1), (1, 1)] if a == 1 else [(1, 0), (1, 1)]:
            # Repack the complex products with no complex rounding.
            c = complex(a, 1)
            t = complex(x, y)
            X = t
            U = -2 * t / c
            V = c / t
            Y = 1 / t
            r = [X.real, X.imag, U.real, U.imag]
            s = [V.real, V.imag, Y.real, Y.imag]
            u = np.array(r, dtype=int) @ I[H]
            v = np.array([2 * w for w in s], dtype=int) @ I[H]
            assert np.array_equal(u[H], r) and np.array_equal(v[H], np.array(s) * 2)
            terms.append([u, v])
    return first + terms


def pair_terms(first):
    # Right-multiplication skew matchings in columns (1,w,u,v).
    base = I[H]
    # The other two edges act by I2 and J2 between the blocks.
    q = base[[0, 2, 3, 1]]
    for signs in it.product((-1, 1), repeat=4):
        t = q * np.array(signs)[:, None]
        e, f, g, h = t
        J = -np.outer(f, e) + np.outer(e, f) - np.outer(h, g) + np.outer(g, h)
        K = np.outer(e, g) - np.outer(g, e) - np.outer(f, h) + np.outer(h, f)
        R0 = np.array([[0, 0, -1, 0], [0, 0, 0, -1], [1, 0, 0, 0], [0, 1, 0, 0]])
        R1 = np.array([[0, 0, 0, -1], [0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0]])
        if np.array_equal(J[np.ix_(H, H)], R0) and np.array_equal(K[np.ix_(H, H)], R1):
            break
    else:
        raise AssertionError
    v = np.eye(4, dtype=int)
    u, w, s, r = v[0] - v[1], v[2] - v[3], v[0] - v[2], v[1] - v[3]
    vectors = [-u + 2 * w, u - w, -s - 2 * r]
    return first + [[m * [2, -2, -2, 1] @ t, m * [2, 2, 2, 1] @ t] for m in vectors]


def lists():
    base = [edge(H[0], H[1]), edge(H[2], H[3])]
    six = [edge(i, j) for i, j in it.combinations(C, 2)]
    cross = [edge(i, j) for i in H for j in C]
    late = [directed(i, j) for i in C[:2] for j in C[2:]]
    mix = [edge(4, 6)] + [edge(i, j) for i in [0, 1, 5] for j in C[1:]]
    return {
        "first": base + six,
        "complement": pair_terms(base) + six,
        "overlap": base + six + mix,
        "three": base
        + six
        + [edge(i, j) for i in H for j in C if j != 6 or i in (4, 5)],
        "four": complex_terms(base) + six + cross + late,
    }


def run():
    tables = axes()
    # Row spaces computed exactly over the rationals. Unique rows suffice.
    requests = {
        "first": [J],
        "complement": [J, D],
        "overlap": [J, K],
        "three": [J, K, L],
        "four": ALL,
    }
    checks = {}
    for key, terms in lists().items():
        needed = np.unique(np.vstack([tables[k] for k in requests[key]]), axis=0)
        A = np.array([off(np.outer(u, v)) for u, v in terms])
        W = needed.T
        Q = Matrix(A).T
        r = rank(needed)
        assert r + 1 == len(A)
        piv = list(Q.T.rref()[1])
        V = Q[piv, :].inv()
        den = int(np.lcm.reduce([int(x.q) for x in V]))
        Z = np.array((den * V).tolist(), dtype=int)
        coefficients = Z @ W[piv]
        assert np.array_equal(A.T @ coefficients, den * W)
        checks[key] = {
            "directions": r,
            "slots": len(A),
            "distinct": len(needed),
            "left": [u for u, v in terms],
            "right": [v for u, v in terms],
            "divisor": den,
        }
    return checks


if __name__ == "__main__":
    emit(run)
