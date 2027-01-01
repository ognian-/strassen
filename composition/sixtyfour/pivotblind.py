"""Anonymous null lines, a single reversed chart and moving input labels."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..sixtyone.spinorplanes import L
from ._write import emit


def rank(M):
    """Integer elimination on the real double, fraction-free."""
    Q = np.block([[M.real, -M.imag], [M.imag, M.real]])
    assert np.array_equal(Q, Q.astype(int))
    A = Q.astype(int).tolist()
    d = k = 0
    d = 1
    for j in range(len(A[0])):
        i = next((i for i in range(k, len(A)) if A[i][j]), None)
        if i is None:
            continue
        A[i], A[k] = A[k], A[i]
        for r in range(k + 1, len(A)):
            for s in range(j + 1, len(A[0])):
                a = A[r][s] * A[k][j] - A[r][j] * A[k][s]
                assert a % d == 0
                A[r][s] = a // d
            A[r][j] = 0
        d = A[k][j]
        k += 1
    assert k % 2 == 0
    return k // 2


def run():
    E = np.eye(8, dtype=complex)
    one, a, b, w, p, *_ = E
    J = np.diag([1, *[-1] * 7])
    u, v = a + 1j * b, a - 1j * b

    def left(x):
        return np.einsum("i,ijk->jk", x, L)

    def wedge(x, y):
        return np.outer(x, y) - np.outer(y, x)

    def encode(x):
        return [[int(z.real), int(z.imag)] for z in x]

    U = left(u)
    z = U @ p
    assert np.array_equal(U @ v, -2 * one - 2j * w)
    groups = []
    for c in [0, 1, -1, 1j, 1 - 1j]:
        s = -1j * c
        F = E + 2 * s * wedge(w, u) - 2 * s**2 * np.outer(u, u)
        assert np.array_equal(F.T @ F, E) and np.array_equal(F @ left(F.T @ u) @ F.T, U)
        groups.append((c, F))
    trials = []
    labels = [
        E[i] + 1j * E[j]
        for i in range(1, 8)
        for j in range(1, 8)
        if i != j and (i, j) != (1, 2)
    ]
    labels.extend([u + z, z, p - 1j * E[5], w + 1j * p, v + 2 * w - u, v + 2 * p - u])
    ortho = [h for h in labels if not u @ h]
    for h in labels:
        assert not h @ h and np.any(wedge(h, u))
        fixed = left(h)
        m, r = fixed, -J @ fixed @ J
        crosses = rank(U @ m), rank(U @ r)
        assert crosses[0] % 2 == 0 and crosses[1] % 2 == 1
        assert np.array_equal(U @ m + m @ U, -2 * (u @ h) * E)
        assert not np.array_equal(U @ r + r @ U, -2 * (u @ h) * E)
        if u @ h:
            assert crosses[0] == 4
            assert np.array_equal(m @ U @ m, -2 * (u @ h) * m)
            trials.append([encode(h), crosses, None])
            continue
        assert crosses[0] == 2
        k = 0 if np.any(U @ h) else 1
        for c, F in groups:
            g = h + c * (U @ h)
            assert not g @ g and not g[0]
            N = F @ left(F.T @ g) @ F.T
            assert np.array_equal(N, m @ (E - c * U))
            assert not np.any(N @ m)
            val = (one, v)[k]
            assert bool(np.any(wedge(m @ val, N @ val))) == bool(c)
            assert all((h + c * U @ h) @ (y + c * U @ y) == h @ y for y in ortho)
        trials.append([encode(h), crosses, k])

    # Collapse of a line-valued probe pair, keeping only their unordered span.
    bad = -left(v) @ z
    assert np.array_equal(U @ bad, 4 * z) and not bad @ bad
    h = u + 4 * z
    for c, F in groups:
        M = F @ left(F.T @ h) @ F.T
        assert np.array_equal(M @ bad, 4 * z)
        assert np.array_equal(M @ v, U @ v + 4 * bad + 16 * c * z)
        for t in (0, 1, 3, 7):
            assert np.array_equal(
                M @ (v + t * bad), U @ v + 4 * bad + 4 * (t + 4 * c) * z
            )
    schedules = []
    for roster in [(0, 1, 2), (0, 1, 3), (0, 1, 2, 3), (0, 1, 3, 7)]:
        diffs = Counter(x - y for x in roster for y in roster if x != y)
        for d in range(len(roster)):
            seen = {}
            witnesses = []
            for c in range(-8, 9):
                for I in combinations(roster, len(roster) - d):
                    q = tuple(x + c for x in I)
                    if q in seen and seen[q] != c:
                        witnesses.append([seen[q], c, q])
                    seen[q] = c
            assert bool(witnesses) == (max(diffs.values()) >= len(roster) - d)
            schedules.append([roster, d, len(seen), witnesses[:1]])
    # A clock is instantiated by (U+a t^d I) on the complement im L_v.
    for d, alpha in [(1, 2), (2, -1), (7, 1j), (29, 2 - 3j)]:
        for x in left(v).T:
            initial = U @ x
            slope = alpha * x
            assert np.array_equal(U @ slope, alpha * initial)
    return {
        "planes": trials,
        "laws": [[int(c.real), int(c.imag)] for c, _ in groups],
        "orthogonal": len(ortho),
        "lost": schedules,
        "deadlines": [1, 2, 7, 29],
    }


if __name__ == "__main__":
    emit(run)
