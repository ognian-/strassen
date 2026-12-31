"""LX. Rectangular readouts with eight sunk terms, active axes and disclosure."""

import itertools as it

import numpy as np
from sympy import Matrix

from .lieorders import cd, echelon, emit

I = np.eye(8, dtype=int)
E = cd(8).transpose(0, 2, 1)
PAIRS = list(it.combinations(range(4, 8), 2))
P = {k: E[k[0]] @ E[k[1]] for k in PAIRS}
OMEGA = P[4, 5] @ P[6, 7]
EDGES = list(it.combinations(range(8), 2))


def edges(M):
    return [(i, j) for i, j in EDGES if M[i, j]]


def canonical(J, K):
    """Put the anticommuting pair in standard form on each orbit."""
    assert np.array_equal(J @ K, -K @ J)
    g = []
    for i in [0, 4]:
        x = I[i]
        g.extend([x, -J @ x, -K @ x, J @ K @ x])
    T = np.array(g)
    A = T @ J @ T.T
    B = T @ K @ T.T
    for i in [0, 4]:
        assert A[i, i + 1] == A[i + 2, i + 3] == B[i, i + 2] == -B[i + 1, i + 3] == 1
    assert np.array_equal(T.T @ T, I)
    return T, A, B


def pack(U, V, readout, M, p=None):
    """Actual integer products. readout[k] returns numerator of target k."""
    outer = U[:, :, None] * V[:, None, :]
    outputs = []
    for row, target in zip(readout, M, strict=True):
        den = row[0]
        delta = den * target - np.einsum("i,ijk->jk", row[1:], outer)
        diag = np.diag(delta)
        off = delta - np.diag(diag)
        assert not np.any(off if p is None else off % p)
        outputs.append({"divisor": den, "terms": row[1:], "coordinate_terms": diag})
    return {"x": U, "y": V, "read": outputs}


def six(J, K):
    T, A, B = canonical(J, K)
    h = np.tile([1, -1, -1, 2], 2)
    d = np.tile([1, 1, 1, 2], 2)
    A = h[:, None] * A * d
    B = h[:, None] * B * d
    vectors = []
    for i in (0, 4):
        u, v, s, t = (
            I[i] - I[i + 1],
            I[i + 2] - I[i + 3],
            I[i] - I[i + 2],
            I[i + 1] - I[i + 3],
        )
        a, b, c, f = -A[i, i + 1], -A[i + 2, i + 3], -B[i, i + 2], -B[i + 1, i + 3]
        vectors.extend([a * u + b * v, u - v, c * s + f * t])
    # a=-1,b=2,c=-1,f=-2. Undo both diagonal scalings with integral lifts.
    U = np.array(vectors) * (2 // h) @ T
    V = np.array(vectors) * (2 // d) @ T
    readout = [[4, 1, -2, 0, 1, -2, 0], [12, 0, -2, -1, 0, -2, -1]]
    return pack(U, V, readout, [J, K])


def inv(X):
    return np.array(Matrix(X).inv_mod(3).tolist(), dtype=int) % 3


def chains(M):
    # Generalized eigenbases at 0 and 1, each a double and a simple block.
    Y = np.array(list(it.product(range(3), repeat=6)))
    rows = []
    for e in [0, 1]:
        C = M - e * np.eye(6, dtype=int)
        Z = Y @ C.T % 3
        ker = (Z == 0).all(axis=1)
        assert ker.sum() == 9
        k = np.flatnonzero(~ker & ((Z @ C.T % 3 == 0).all(axis=1)))[0]
        pair = Z[k]
        other = next(
            x
            for x in Y[ker]
            if np.any(x) and np.any((x - pair) % 3) and np.any((x + pair) % 3)
        )
        rows.extend([pair, Y[k], other])
    return np.array(rows).T


def seven(J, K):
    T, A, B = canonical(J, K)
    h = np.array([1, 1, 1, 1, 1, 1, 1, -1])
    d = h * np.tile([1, -1, -1, 1], 2)
    cols = [0, 1, 2, 4, 5, 6]
    Q = np.array([I[i] - I[(i // 4) * 4 + 3] for i in cols]).T

    def quotient(M):
        D = h[:, None] * M * d
        A = D - np.diag(D.sum(axis=0))
        X = A[np.ix_(cols, cols)]
        assert np.array_equal(Q @ X @ Q.T, A)
        return X % 3

    a, b = quotient(A), quotient(B)
    e = np.eye(6, dtype=int)
    U = np.vstack((e, [1, 1, 1, 1, 0, 0]))
    V = np.vstack((e, [1, -1, 1, -1, 0, 0]))
    j, k = np.array([1, 1, 0, 0, 1, 0, 1]), np.array([0, 0, 1, 1, 0, 1, 1])
    X, Y = (U.T * w @ V % 3 for w in [j, k])
    H = chains(inv(a + b) @ a) % 3 @ inv(chains(inv(X + Y) @ X)) % 3
    L = (a + b) @ H @ inv(X + Y) % 3
    R = inv(H)
    assert np.array_equal(L @ X @ R % 3, a) and np.array_equal(L @ Y @ R % 3, b)
    u = U @ L.T @ Q.T @ np.diag(h) @ T % 3
    v = V @ R @ Q.T @ np.diag(d) @ T % 3
    return pack(u, v, [[1, *j], [1, *k]], [J, K], 3)


def ten(J, K):
    """Three requests with an integer five-slot design in each block."""
    T, A, B = canonical(J, K)
    M = np.array([A, B, -A @ B])
    F = M - np.array([np.diag(X.sum(axis=0)) for X in M])
    D = np.array([[1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1], [1, 1, 1, -1]]).T
    dual = np.array((2 * Matrix(D).inv()).tolist(), dtype=int)
    assert np.array_equal(dual @ D, 2 * np.eye(4, dtype=int))
    U, V = [], []
    for i in (0, 4):
        v = I[i : i + 4]
        vec = v.T @ D
        out = F @ vec
        for j in range(3):
            assert not np.any(np.delete(out[:, :, j], j, axis=0))
            U.append(out[j, :, j] // 2)
            V.append(dual[j] @ v)
        assert np.array_equal(out[0, :, 3] + out[2, :, 3], out[1, :, 3])
        for j in [0, 2]:
            U.append(out[j, :, 3] // 2)
            V.append(dual[3] @ v)
    readout = [[1] + u * 2 for u in ([1, 0, 0, 1, 0], [0, 1, 0, 1, 1], [0, 0, 1, 0, 1])]
    return pack(np.array(U) @ T, np.array(V) @ T, readout, [J, K, -J @ K])


def off(M):
    return M[~np.eye(8, dtype=bool)]


def edge_rows(M):
    return [off(np.outer(I[i] + I[j], I[i] - I[j])) for i, j in edges(M)]


def installed(rows):
    return [off(np.outer(u, v)) for u, v in zip(rows["x"], rows["y"], strict=True)]


def rank(rows, p=101):
    return int(echelon(np.array([rows]), p)[1][0])


def control(J, K, L):
    # Under the adapted scheme, the first two slots per component read J.
    adapted = installed(six(J, K))
    both = adapted[:2] + adapted[3:5]
    hedge = adapted[:2] + installed(six(J, L))[3:5]
    for M, other, i in [(K, L, 0), (L, K, 1)]:
        plus = (
            installed(six(J, M))[3 * i + 2 : 3 * i + 3]
            + edge_rows(M)[(1 - i) * 2 : (1 - i) * 2 + 2]
        )
        assert len(plus) == 3
        assert rank(hedge + [off(J)]) == 4 and rank(hedge + plus + [off(M)]) == 7
    assert rank(both + [off(J)]) == 4
    assert rank(both + [off(K)]) == 5
    assert rank(adapted + [off(K), off(K @ OMEGA), off(J @ OMEGA)]) == 6
    assert rank(adapted + [off(L)]) == 7
    # Legal intermediate T on the 1x8,8x8,8x2,2x1 chain.
    # In the independent y1+y2, y2 coordinates, use six modules on
    # the sum channel but only the first four on the second.
    z = np.zeros(56, dtype=int)

    def closure(M, paid):
        row = np.r_[off(M), z]
        second = np.r_[z, off(M)]
        r = rank(paid)
        return [r, rank(paid + [row]), rank(paid + [row, second])]

    paid = [np.r_[v, z] for v in adapted] + [np.r_[z, v] for v in both]
    before = [closure(M, paid) for M in (J, K, L)]
    after = [
        closure(M, paid + [np.r_[z, v] for v in (adapted[2], adapted[5])])
        for M in (J, K, L)
    ]
    assert before == [[10, 10, 10], [10, 10, 11], [10, 11, 12]]
    assert after == [[12, 12, 12], [12, 12, 12], [12, 13, 14]]
    return {"before": before, "after": after}


def rotations():
    examples = {}
    n = 0
    for pair, pair2 in it.permutations(PAIRS, 2):
        J, K = P[pair], P[pair2]
        if set(pair).isdisjoint(pair2):
            assert edges(J) == edges(K)
            assert rank(edge_rows(J) + [off(J), off(K)]) == 4
            continue
        L = -J @ K
        a, b, c = six(J, K), seven(J, K), ten(J, K)
        assert rank(installed(b), 3) == 7
        assert rank(installed(c)) == 10
        seq = control(J, K, L)
        if not n:
            examples = {
                "axes": [pair, pair2],
                "rational": a,
                "field3": b,
                "integral_three": c,
                "rectangular": seq,
            }
        n += 1
    assert n == 24
    return {"ordered_nonpartners": n, "ordered_partners": 6, "example": examples}


def transported():
    # labels[k,i] gives the old coordinate assigned to the new axis i.
    labels = np.array([(0, *pi) for pi in it.permutations(range(1, 8))])
    counts = {}
    keys = [*PAIRS, (4, 5, 6, 7)]
    data = {}
    for key in keys:
        W = E[labels[:, key[0]]]
        for j in key[1:]:
            W = W @ E[labels[:, j]]
        W = W[np.arange(len(W))[:, None, None], labels[:, :, None], labels[:, None, :]]
        assert np.array_equal(W.transpose(0, 2, 1), W if len(key) == 4 else -W)
        hits = np.array([(W[:, i, j] != 0).sum() for i, j in EDGES])
        data[key] = {pair for pair, n in zip(EDGES, hits, strict=True) if n}
        if len(key) == 4:
            assert data[key] == set(it.product(range(4), range(4, 8)))
        else:
            assert data[key] == {(i, j) for i, j in EDGES if (i in key) == (j in key)}
        counts["".join(map(str, key))] = {
            "support": [list(pair) for pair in sorted(data[key])],
            "hits_in_edge_order": hits,
        }
    result = []
    for mask in range(16):
        inactive = {4 + i for i in range(4) if mask >> i & 1}
        skew = set().union(*(data[key] for key in PAIRS if set(key) <= inactive))
        sym = data[keys[-1]] if len(inactive) == 4 else set()
        axes = [E[i] for i in range(1, 8) if i not in inactive]
        basis = [
            I,
            *[P[k] for k in PAIRS if set(k) <= inactive],
            *([OMEGA] if len(inactive) == 4 else []),
        ]
        for M in basis:
            assert all(np.array_equal(M @ A, A @ M) for A in axes)
        com = np.vstack([np.kron(I, A.T) - np.kron(A, I) for A in axes])
        # Solve the full commutant independently. At two we record but do
        # not buy the new commutant in lieu of the named reductions.
        dims = [64 - rank(com, q) for q in (2, 3, 5, 7, 11)]
        assert all(d == len(basis) for d in dims[1:])
        result.append(
            {
                "inactive": sorted(inactive),
                "dimensions": dims,
                "late_fixed_axes": len(skew) + len(sym),
                "late_moving_axes": (28 if skew else 0) + (21 if sym else 0),
            }
        )
    dates = {}
    for i, j in it.combinations(PAIRS, 2):
        dates[f"{i[0]}{i[1]}/{j[0]}{j[1]}"] = len(data[i] | data[j])
    # A query-free decoder cannot support these two different targets.
    g = np.diag([1, -1, 1, 1, 1, 1, 1, 1])
    J = P[4, 5]
    assert (J[0, 1], (g @ J @ g)[0, 1]) == (1, -1) or (J[0, 1], (g @ J @ g)[0, 1]) == (
        -1,
        1,
    )
    return {
        "permutations": len(labels),
        "support": counts,
        "masks": result,
        "late_pairs": dates,
        "indistinguishable_e0_e1": [J[0, 1], (g @ J @ g)[0, 1]],
    }


def fresh():
    out = {}
    for p in (3, 5, 7, 11, 13):
        roots = [i for i in range(p) if (i * i + 1) % p == 0]
        if roots:
            # Eight spectral products from inverse eigenframes on each pair.
            for J in P.values():
                U = np.array(
                    [I[i] - J[i, j] * r * I[j] for i, j in edges(J) for r in roots]
                )
                D = np.diag(np.tile(roots, 4))
                assert np.array_equal(U @ J % p, D @ U % p)
                assert rank(U, p) == 8
                V = np.array(Matrix(U).inv_mod(p).tolist(), dtype=int)
                assert np.array_equal(V @ D @ U % p, J % p)
        else:
            for J in P.values():
                u = np.array([I[i] + I[j] for i, j in edges(J)])
                v = np.array([I[i] - I[j] for i, j in edges(J)])
                pack(u, v, [[1, *[-J[i, j] for i, j in edges(J)]]], [J], p)
        out[str(p)] = {"roots": roots, "fresh": 12 - 2 * len(roots)}
    return out


def run():
    return {"transport": transported(), "public": rotations(), "spectral": fresh()}


if __name__ == "__main__":
    emit(run)
