"""Coordinates for the LIII six-product pairs. Inputs are rows, outputs columns."""

from functools import cache
from itertools import pairwise, product

import numpy as np

from ..fiftythree._pairing import change_basis, coefficients, pack, paired, recover
from ..fiftythree.rigidboxes import evaluation
from .common import old


@cache
def six():
    return old("tradeoff")["integral"]["six"]


def canonical(corners):
    def normal(s, b, w):
        unit = s[np.flatnonzero(s)[0]]
        return s * unit, b * unit, w

    return [normal(*t) for t in paired(corners, six())]


def groups(F):
    G = {}
    for i, (s, _, _) in enumerate(F):
        G.setdefault(pack(s), []).append(i)
    return G


def sampled(H=4):
    """Repeat the prior 340 binary lists, in the original product order."""
    rng = np.random.default_rng(50153)
    for h in range(1, H + 1):
        for corners in product(range(4), repeat=h):
            F = canonical(corners)
            L = np.eye(h, dtype=int)
            R = L.copy()
            if h > 1:
                for _ in range(5 * h + 1):
                    i, j = rng.choice(h, size=2, replace=False)
                    L[i] ^= L[j]
                    R[:, j] ^= R[:, i]
            G = change_basis(F, L, R)
            for slots in groups(G).values():
                for j, k in pairwise(slots):
                    G[j][1][:] ^= G[k][1]
                    G[k][2][:] ^= G[j][2]
            yield corners, G, L, R


def factors(F):
    return [tuple(map(pack, t)) for t in F]


def height(F):
    return int(max(np.abs(v).max() for t in F for v in t))


def frame(h, i, edited=False):
    a = h * (2 * i + (not edited))
    return slice(a, a + h)


def act(F, X, Y, Z=None, V=None):
    """Common basis action. Y = X^-1 and optionally V = Z^-1 on the edited basis."""
    h = len(X)
    assert np.array_equal(X @ Y, np.eye(h))
    H = []
    for s, b, w in F:
        m, n = b.copy(), w.copy()
        for i in range(2):
            k = frame(h, i)
            m[k], n[k] = m[k] @ Y, X @ n[k]
            if Z is not None:
                e = frame(h, i, True)
                m[e], n[e] = m[e] @ V, Z @ n[e]
        H.append((s.copy(), m, n))
    return H


def coordinate_matrices(corners, F):
    """Recover the binary bases in canonical edited coordinates. Check both long legs."""
    Y, X = recover(corners, F)
    A = change_basis(F, Y, X)
    G = canonical(corners)
    base = groups(G)
    H = {}
    for s, slots in groups(F).items():
        r = base[s]
        W, B, w, b = [
            np.column_stack([D[i][l] for i in ix])
            for D, ix in ((G, r), (A, slots))
            for l in (2, 1)
        ]
        T = coefficients(W, w)
        U = coefficients(B, b).T
        assert np.array_equal(T @ U % 2, np.eye(len(r)))
        assert np.array_equal(W @ T % 2, w) and np.array_equal(B @ U.T % 2, b)
        H[s] = T, U
    return X, Y, H


def check(corners, F, binary=None):
    """Exact equality includes every off-target zero."""
    E = canonical(corners)
    assert np.array_equal(evaluation(F), evaluation(E))
    if binary is not None:
        assert factors(F) == factors(binary)
