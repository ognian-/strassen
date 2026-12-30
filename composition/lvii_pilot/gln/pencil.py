"""Finite twist models with common global packets but incompatible local labels.

A linear coordinate is recorded as a full histogram of exponents of p-th roots.
All routine checks below are over the integers and the prime grid.
"""

from collections import Counter
from itertools import permutations

import numpy as np

from .affine import grids
from .positive import coordinates, inverse


def code(p, x):
    return (x % p) @ (p ** np.arange(x.shape[-1] - 1, -1, -1))


class Grid:
    def __init__(self, p, r):
        self.p = p
        self.r = r
        self.q = p**r
        self.m = p ** (r - 1)
        self.x = np.array(grids(p, r))
        self.ell = np.array(coordinates(p, r))
        self.values = (self.ell @ self.x.T) % p
        self.inc = (self.values[:, None, :] == np.arange(p)[None, :, None]).astype(
            np.int64
        )
        self.prof = self.inc.reshape(-1, self.q)

    def verify(self, A, Y, S, variable=False):
        """Check all coordinates, nonzero scalings, twists and packet slots.

        The representatives suffice, since multiplication by a unit just
        permutes the bins. A has shape i×r×r, Y is i×direction×bin.
        """
        p, r, m, q = self.p, self.r, self.m, self.q
        n = len(A)
        assert (
            A.shape == (n, r, r)
            and Y.shape == (n, len(self.ell), p)
            and S.shape == (q, q)
        )
        assert all(np.issubdtype(Z.dtype, np.integer) for Z in (A, Y, S))
        assert Y.min() >= 0 and S.min() >= 0
        shifts = self.x @ A.transpose(0, 2, 1) % p
        for i in range(n):
            for j in range(i):
                assert len(set(code(p, shifts[i] - shifts[j]))) == q
        shifts_mod = shifts @ self.ell.T % p
        pushed = (S @ self.prof.T).reshape(q, len(self.ell), p)
        expect = np.zeros_like(pushed)
        for k in range(n):
            take = (np.arange(p)[None, None, :] - shifts_mod[k, :, :, None]) % p
            expect += Y[k][np.arange(len(self.ell))[None, :, None], take]
        assert np.array_equal(pushed, expect)
        # Compare unit rescalings separately on the profile values.
        for c in range(1, p):
            reorder = (np.arange(p) * pow(c, -1, p)) % p
            assert np.array_equal(
                self.inc[:, reorder, :],
                (c * self.values[:, None, :]) % p == np.arange(p)[None, :, None],
            )
        ranks = Y.sum(axis=2)
        data = {
            "p": p,
            "r": r,
            "labels": n,
            "twists": q,
            "profiles_checked": q * len(self.ell),
            "local_powers": bool(n <= 1 or ranks.max() < p),
            "mass": int(S[0].sum()),
        }
        if variable:
            assert not np.all(ranks == ranks[:, :1])
            return dict(data, inconsistent_sizes=True)
        assert np.all(ranks == ranks[:, :1])
        W = np.array([inverse(p, r, row) for row in Y])
        assert np.array_equal(W @ self.prof.T, m * Y.reshape(n, -1))
        assert np.array_equal(W.sum(axis=1), m * ranks[:, 0])
        M = data["mass"]
        assembled = np.zeros_like(S)
        for i in range(n):
            # Independently sum the real packet along each trajectory.
            forward = code(p, self.x[None, :, :] + shifts[i, :, None, :])
            backward = code(p, self.x[None, :, :] - shifts[i, :, None, :])
            along = S[np.arange(q)[:, None], forward].sum(axis=0)
            assert np.array_equal(along, p * W[i] + M - ranks[i, 0])
            assembled += W[i][backward]
        assert np.array_equal(assembled, m * S)
        data.update(
            ranks=ranks[:, 0].tolist(),
            numerator_minima=W.min(axis=1).tolist(),
            signed_denominator=m,
            feasible=bool(np.all(W >= 0) and np.all(W % m == 0)),
        )
        if p == r == 2:
            data.update(
                shifts=A.tolist(),
                profiles=Y.tolist(),
                packets=S.tolist(),
                signed_numerators=W.tolist(),
            )
        return data

    def from_signed(self, A, W):
        """Construct data from a proposed signed numerator and retest from scratch."""
        p, q, m = self.p, self.q, self.m
        obs = (W @ self.prof.T).reshape(len(A), -1, p)
        S = np.zeros((q, q), dtype=int)
        for B, w in zip(A, W, strict=True):
            move = self.x @ B.T % p
            S += w[code(p, self.x[None, :, :] - move[:, None, :])]
        assert not np.any(S % m) and not np.any(obs % m)
        return self.verify(A, obs // m, S // m)


def pencil(p, perm=None, variable=False):
    """Cover both projective lines independently, with maps of rank one."""
    G = Grid(p, 2)
    if perm is None:
        perm = range(p + 1)
    A = np.stack([np.outer(u, G.ell[j]) % p for u, j in zip(G.ell, perm, strict=True)])
    who = (G.ell @ A) % p
    erased = np.all(who == 0, axis=2)
    assert np.all(erased.sum(axis=0) == 1) and np.all(erased.sum(axis=1) == 1)
    Y = np.zeros((len(A), len(G.ell), p), dtype=int)
    S = np.zeros((G.q, G.q), dtype=int)
    c = np.array([1, 0])
    S[:, code(p, c)] = 1
    if not variable:
        for B in A:
            S[np.arange(G.q), code(p, G.x @ B.T)] += 1
        S[:, 0] -= 1
        Y[:, :, 0] = 1
    for i, j in zip(*np.nonzero(erased), strict=True):
        Y[i, j, 0] = 0
        Y[i, j, G.ell[j] @ c % p] = 1
    data = G.verify(A, Y, S, variable)
    if not variable:
        assert data["numerator_minima"].count(-1) == p
        assert data["numerator_minima"].count(0) == 1
    return data


def axes(p, r, n):
    if not 2 <= n <= p:
        raise ValueError
    G = Grid(p, r)
    A = np.arange(n)[:, None, None] * np.eye(r, dtype=int)
    W = np.zeros((n, G.q), dtype=int)
    W[0] = G.m * (np.count_nonzero(G.x, axis=1) <= 1) - 1
    W[1] = 1
    W[2:, 0] = G.m
    data = G.from_signed(A, W)
    assert data["mass"] == r * (p - 1) + n - 1
    assert not data["feasible"] and not data["local_powers"]
    return data


def parallel(p, short=False):
    """Planar examples with p or p-1 labels, satisfying the local order test."""
    G = Grid(p, 2)
    rosters = np.arange(int(short), p)
    A = rosters[:, None, None] * np.eye(2, dtype=int)
    W = np.zeros((len(A), p, p), dtype=int)
    for w, i in zip(W, rosters, strict=True):
        if not short:
            w[1, :] += 1
            w[0, :] -= 1
            for y in {0, i}:
                w[0, y] += p
        else:

            def B(j):
                return {0, (j - 1) % p} | ({p - 1} if j % p == p - 1 else set())

            w[0, :] += 1
            w[1, :] -= 1
            w[-i, :] -= 1
            w[1 - i, :] += 1
            for y in B(i):
                w[1, y] += p
            for y in B(-i):
                w[-i, y] += p
    data = G.from_signed(A, W.reshape(len(A), -1))
    assert not data["feasible"] and data["local_powers"]
    return data


def honest(p, r, n):
    G = Grid(p, r)
    A = np.arange(n)[:, None, None] * np.eye(r, dtype=int)
    W = np.zeros((n, G.q), dtype=int)
    for i in range(n):
        W[i, i] = G.m * (p - 1)
    data = G.from_signed(A, W)
    assert data["feasible"] and data["local_powers"]
    return data


def assignments(p):
    C = Counter()
    for perm in permutations(range(p + 1)):
        data = pencil(p, perm)
        C[data["feasible"]] += 1
    assert C[True] == 0
    return C[False]


def run():
    return {
        "pencils": [pencil(p) for p in (2, 3, 5, 7, 11)],
        "variable": [pencil(p, variable=True) for p in (2, 3, 5, 7)],
        "all_assignments": {p: assignments(p) for p in (2, 3)},
        "axes": [
            axes(*v) for v in [(2, 2, 2), (2, 3, 2), (2, 4, 2), (3, 3, 3), (5, 3, 4)]
        ],
        "p_labels": [parallel(p) for p in (3, 5, 7, 11)],
        "fewer": [parallel(p, True) for p in (5, 7, 11)],
        "positive": [honest(p, 3, p) for p in (2, 3, 5)],
    }
