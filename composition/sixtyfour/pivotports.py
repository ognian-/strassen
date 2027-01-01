"""Unordered ports on three laws, with whole-port errors and withdrawals."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..sixtyone.spinorplanes import L
from ._write import emit


def run():
    E = np.eye(8, dtype=complex)
    one, a, b, w, p, *_ = E

    def left(x):
        return np.einsum("i,ijk->jk", x, L)

    u, v = a + 1j * b, a - 1j * b
    U = left(u)
    z = U @ p

    def wedge(x, y):
        return np.outer(x, y) - np.outer(y, x)

    C = [-1, 0, 1, 1j]
    docs = []
    for h in [u + z, z, w + 1j * p, p - 1j * E[5]]:
        m = left(h)
        assert not u @ h and not h @ h
        operators = []
        for c in C:
            s = -1j * c
            F = E + 2 * s * wedge(w, u) - 2 * s**2 * np.outer(u, u)
            x = h + c * U @ h
            N = F @ left(F.T @ x) @ F.T
            assert np.array_equal(N, m @ (E - c * U))
            operators.append(N)
        readings = []
        for t in range(5):
            x = one + t * v
            ans = [N @ x for N in operators]
            good = bool(np.any(m @ U @ x))
            assert all(
                bool(np.any(wedge(y, z))) == good for y, z in combinations(ans, 2)
            )
            readings.append(good)
        assert sum(readings) >= 4
        for e in range(5):
            for bad in range(5):
                if e == bad:
                    continue
                votes = Counter(
                    1 if i == bad else 0 for i, q in enumerate(readings) if q and i != e
                )
                assert votes[0] > votes[1]
        docs.append(readings)
    return docs


if __name__ == "__main__":
    emit(run)
