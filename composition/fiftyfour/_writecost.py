"""Binary bases, actual long factors and scalar-write costs on independent labels."""

from functools import cache
from itertools import combinations, permutations, product

import numpy as np

from ..fiftythree._pairing import coefficients
from ._paired import canonical, groups
from .ternary import binary


@cache
def bases(n):
    """Output coordinates in increasing binary column order, then their inverse."""
    result = {}
    for masks in combinations(range(1, 1 << n), n):
        span = {0}
        for v in masks:
            span |= {u ^ v for u in span}
        if len(span) < 1 << n:
            continue
        A = np.array([[v >> i & 1 for v in masks] for i in range(n)])
        I = np.eye(n, dtype=int)
        U = coefficients(A, I)
        assert np.array_equal(A @ U % 2, I)
        result[masks] = (A, U)
    return (
        list(result),
        np.array([a for a, b in result.values()]),
        np.array([b for a, b in result.values()]),
    )


@cache
def junction(n):
    """Same graph for unordered columns and for the rows of an intact frame."""
    words, _M, _U = bases(n)
    index = {t: j for j, t in enumerate(words)}
    moves = list(permutations(range(n), 2))
    link = []
    for row in words:
        line = []
        for i, j in moves:
            t = list(row)
            t[i] ^= t[j]
            line.append(index[tuple(sorted(t))])
        assert len(set(line)) == len(line)
        link.append(line)
    return moves, np.array(link, dtype=int)


def placement(c):
    """Every allowed final common split, as one unordered basis per label."""
    G = groups(canonical(c))
    masks = [np.flatnonzero(np.array(c) == v) for v in sorted(set(c))]
    out = []
    for choice in product(*(bases(len(ix))[1] for ix in masks)):
        Z = np.zeros((len(c), len(c)), dtype=int)
        for ix, U in zip(masks, choice, strict=True):
            Z[np.ix_(ix, ix)] = U
        row = []
        for k in G.values():
            ix = [j // 6 for j in k]
            assert len(set(ix)) == len(ix)
            row.append(bases(len(k))[0].index(binary(Z[np.ix_(ix, ix)])))
        out.append(row)
    assert len(set(map(tuple, out))) == len(out)
    return np.array(out, dtype=int)


def legs(c):
    """Broadcast over intact row bases and the columns for just one label."""
    E = canonical(c)
    h = len(c)
    _, X, Y = bases(h)
    X, Y = [Z.transpose(0, 2, 1) for Z in (X, Y)]
    for s, k in groups(E).items():
        W0 = np.column_stack([E[i][2] for i in k]) % 2
        B0 = np.vstack([E[i][1] for i in k]) % 2
        _, T, V = bases(len(k))
        W = (W0 @ T)[None].repeat(len(X), axis=0) % 2
        B = (V @ B0)[None].repeat(len(X), axis=0) % 2
        for bit in (h, 3 * h):
            W[:, :, bit : bit + h] = X[:, None] @ W[:, :, bit : bit + h] % 2
            B[:, :, :, bit : bit + h] = B[:, :, :, bit : bit + h] @ Y[:, None] % 2
        yield s, W, B


def charges(h, W, B):
    r, n = W.shape[1], W.shape[3]
    assert r == len(bases(n)[0])
    toll = []
    for a, b in junction(h)[0]:
        toll.append(
            sum(
                W[:, :, d + b, :].sum(-1) + B[:, :, :, d + a].sum(-1)
                for d in (h, 3 * h)
            )
        )
    C = W.sum(2)
    D = B.sum(3)
    cost = (
        np.stack([C[:, :, b] + D[:, :, a] for a, b in junction(n)[0]], axis=-1)
        if n > 1
        else np.zeros((*C.shape[:2], 0), int)
    )
    return cost, np.array(toll).transpose(1, 0, 2)


def distances(cost, n):
    """Exact unit-addition distance between every pair of local bases, X fixed."""
    p, r, _m = cost.shape
    d = np.full((p, r, r), 10000, dtype=int)
    i = np.arange(r)
    d[:, i, i] = 0
    d[:, i[:, None], junction(n)[1]] = cost
    assert np.array_equal(d, d.transpose(0, 2, 1))
    for j in range(r):
        d = np.minimum(d, d[:, :, j, None] + d[:, None, j, :])
    assert np.max(d) < 10000
    return d


@cache
def costs(c):
    h = len(c)
    assert h in (2, 3)
    data = {}
    for s, W, B in legs(c):
        cost, C = charges(h, W, B)
        data[s] = distances(cost, W.shape[-1]), C
    return data


def word(c, x, p):
    """Build the actual list with a specified frame and local basis numbers."""
    F = canonical(c)
    G = groups(F)
    for (s, W, B), r in zip(legs(c), p, strict=True):
        for j, k in enumerate(G[s]):
            F[k] = (F[k][0] % 2, B[x, r, j].copy(), W[x, r, :, j].copy())
    return F


def labeled(c, G):
    """Index a supplied list, forgetting the order of the intact blocks and products."""
    from ._paired import coordinate_matrices

    X, _Y, H = coordinate_matrices(c, G)
    E = groups(canonical(c))
    return bases(len(c))[0].index(binary(X.T)), [
        bases(len(k))[0].index(binary(H[s][0])) for s, k in E.items()
    ]


def terminal(data, Z, x):
    return [d[x][:, Z[:, s]] for s, (d, a) in enumerate(data.values())]


def hamming(W, B):
    """Minimum final Hamming bill under reorderings of each local product list."""
    t, r, n = W.shape[0], W.shape[1], W.shape[3]
    A = np.concatenate([W.transpose(0, 1, 3, 2), B], axis=3)
    M = np.full((t, r, r), 10000, dtype=int)
    # Work in packed binary, so that comparisons include zero entries.
    Z = np.sum(A * (1 << np.arange(A.shape[-1])), axis=3)
    for p in permutations(range(n)):
        X = Z[:, :, None, :] ^ Z[:, None, :, p]
        M = np.minimum(M, np.bitwise_count(X).sum(-1).astype(int))
    return M
