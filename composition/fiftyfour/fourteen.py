"""A signed 14-product list. Height one for the full array, two for an exposed unit."""

from itertools import product

import numpy as np
from sympy import Matrix

from ..fiftythree.rigidboxes import evaluation, target
from ._paired import height, pack
from ._veronese import (
    build,
    change,
    components,
    contraction,
    crossed,
    integer,
    raw_four,
    serialize,
    squares,
)
from .editbound import binary_rank

EXPOSE = np.array([[0, 1, 0, 0], [1, -1, 1, 1], [0, 0, 1, 0], [0, 0, 0, 1]])
MIDDLE = np.array([[1, 0], [1, -1]])


def frames(P):
    W = np.vstack([w.reshape(2, -1) for _, _, w in P])
    N = np.vstack([n.reshape(2, -1) for _, n, _ in P])
    # The two full terms contain every coordinate row, up to permutation.
    I = np.eye(4, dtype=int)
    assert np.array_equal(W[-4:], I) and np.array_equal(N[-4:], I[[0, 1, 3, 2]])
    nonzero = [x for x in product(range(-1, 2), repeat=4) if any(x)]
    X = [x for x in nonzero if next(v for v in x if v) > 0 and abs(W @ x).max() <= 1]
    Y = [x for x in nonzero if abs(N @ x).max() <= 1]
    L = np.array(X) @ np.array(Y).T
    edges = list(zip(*np.where(L == 1), strict=True))

    def search(prefix, candidates):
        if len(prefix) == 4:
            yield np.array([X[i] for i, j in prefix]).T
            return
        for k, (i, j) in enumerate(candidates):
            yield from search(
                [*prefix, (i, j)],
                [
                    (a, b)
                    for a, b in candidates[k + 1 :]
                    if L[i, b] == 0 and L[a, j] == 0
                ],
            )

    systems = list(search([], edges))
    assert len(systems) == 1
    return {
        "columns": X,
        "dual": Y,
        "compatible": len(edges),
        "ordered_signed": 384,
    }, systems[0]


def commutant(P, mode):
    """The centralizer in the common block space, grouping equal short labels."""
    m = len(P[0][1]) // 2
    G = {}
    for i, (s, n, w) in enumerate(P):
        if mode == "binary":
            key = pack(s)
            scale = 1
        elif mode == "rational":
            # All the supplied short factors here are primitive.
            scale = int(np.sign(s[np.flatnonzero(s)[0]]))
            key = tuple(scale * s)
        elif mode == "terms":
            key = i
            scale = 1
        else:
            raise ValueError(mode)
        Z = np.einsum("bi,dj->bdij", w.reshape(2, -1), n.reshape(2, -1))
        G[key] = G.get(key, 0) + scale * Z
    E = np.eye(m, dtype=int)
    T = np.vstack(
        [
            np.kron(H, E) - np.kron(E, H.T)
            for M in G.values()
            for H in M.reshape(-1, m, m)
        ]
    )
    dimension = m * m - (Matrix(T).rank() if mode == "rational" else binary_rank(T))
    return [len(G), int(dimension)]


def details(P):
    Z = contraction(P)
    return {
        "factors": serialize(P),
        "height": height(P),
        "groups": {k: commutant(P, k) for k in ("rational", "binary", "terms")},
        "edges": [
            [i, j] for i in range(len(P)) for j in range(len(P)) if (Z[i, j] % 2).any()
        ],
        "components_mod_2": components(Z, 2),
        "components": components(Z),
    }


def expose(P):
    F = change(P, EXPOSE, V=MIDDLE)
    missing = F.pop(3)
    assert all(np.count_nonzero(v) == 1 for v in missing)
    M = target(4)
    M[1, 4, 0] = 0
    assert np.array_equal(evaluation(F), M)
    return F, missing


def run(times, inputs):
    R, A, C = raw_four()
    P, L, G, B = build(R, A, C)
    full = crossed(P)
    assert full == [1] * 12 + [2] * 2
    coordinates, X = frames(P)
    small = change(P, X)
    T, missing = expose(P)
    assert np.array_equal(evaluation(small), target(4))
    assert height(small) == 1 and height(T) == 2
    assert crossed([*T, missing]) == [1] * 11 + [2, 2, 1]
    axes = [
        (i, int(Matrix(b.reshape(2, 4)).rank()), int(Matrix(w.reshape(2, 4)).rank()))
        for i, (s, b, w) in enumerate(P)
        if np.count_nonzero(s) == 1
    ]
    assert len(axes) == 4 and all(max(r, c) == 2 for _, r, c in axes)
    a, b = details(small), details(T)
    assert a["groups"]["rational"] == [14, 1] and b["groups"]["rational"] == [13, 1]
    assert a["groups"]["binary"][1] == 2 and b["groups"]["binary"][1] == 1
    return {
        "veronese": [integer(squares(F)).tolist() for F in (A, C)],
        "inverse": integer(L).tolist(),
        "determinant": int(L.det()),
        "coefficients": integer(G).tolist(),
        "block_ranks": list(B.values()),
        "normalized": serialize(P),
        "crossed_ranks": full,
        "unit_axes": axes,
        "basis_count": coordinates,
        "height_one_frame": X.tolist(),
        "full": a,
        "expose": [MIDDLE.tolist(), EXPOSE.tolist()],
        "removed": serialize([missing])[0],
        "edited": b,
        "cells": int(target(4).size),
    }
