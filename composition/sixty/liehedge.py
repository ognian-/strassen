"""LX. A universal four-slot first purchase over F3 with three-term repair."""

import numpy as np
from sympy import Matrix

from .lieorders import echelon, emit
from .lieproducts import OMEGA, I, P, canonical, inv, pack


def formula(J, K):
    T, A, B = canonical(J, K)
    h = np.array([1] * 7 + [-1])
    d = h * np.tile([1, -1, -1, 1], 2)
    D = np.diag([1, -1, 1, 1])
    U = (I[::2] - I[1::2]).T
    Q = np.array([[1, -1, 0, 0], [0, 0, 1, 1], [1, 0, 0, 1], [0, 1, 1, 0]]).T
    X = np.diag(h) @ U @ Q
    Y = np.diag(d) @ U @ D @ inv(Q).T

    def complete(M, r):
        F = h[:, None] * M * r
        F = F - np.diag(F.sum(axis=0))
        return h[:, None] * F * r

    data = pack(X.T @ T, Y.T @ T, [[1, 1, 1, 1, 1]], [J], 3)
    assert np.array_equal(X @ Y.T % 3, complete(A, d) % 3)
    omega = np.diag([1] * 4 + [-1] * 4)
    assert np.array_equal(omega, OMEGA) or np.array_equal(omega, -OMEGA)
    S = X @ np.diag([0, 0, 1, -1]) @ Y.T
    cases = {
        "K": (B, d, 1),
        "Kpartner": (omega @ B, d, 1),
        "L": (-A @ B, h * np.tile([1, -1, 1, -1], 2), 1),
        "Lpartner": (-omega @ A @ B, h * np.tile([1, -1, 1, -1], 2), -1),
        "Jpartner": (omega @ A, d, 0),
    }
    data["continuations"] = {}
    for name, (M, r, k) in cases.items():
        R = (complete(M, r) - (k * S if k else X @ Y.T)) % 3
        red, n = echelon(R[None], 3)
        size = int(n[0])
        assert size == (3 if k else 2)
        V = red[0, :size]
        W = R[:, (V != 0).argmax(axis=1)]
        assert np.array_equal(W @ V % 3, R)
        data["continuations"][name] = {
            "paid_mix": [0, 0, k, -k] if k else [1] * 4,
            "left": W.T @ T,
            "right": V @ T,
            "diagonal": np.diag(T.T @ (M - complete(M, r)) @ T) % 3,
        }
    assert int(Matrix(Q).det()) % 3
    return data


def run():
    data = {}
    for i, j in P:
        other = next(a for a in range(4, 8) if a not in (i, j))
        K = P[tuple(sorted([i, other]))]
        data[f"{i}{j}"] = {"K": sorted([i, other]), "plan": formula(P[i, j], K)}
    return data


if __name__ == "__main__":
    emit(run)
