"""Whole dyadic balls by division-free elimination on polynomial matrices."""

from math import comb

import numpy as np

from ..fiftysix import gainlaw as g
from ..fortyseven.common import get
from .gainprojection import source

REQUIRES = ("gainbox",)


def initial(k, labels, beta, r, cap):
    # Rows as polynomials in a free integer T, beta replaced by beta+2^r T.
    # Initial high coefficients vanish modulo 2^cap by the binomial theorem.
    d = (cap - 1) // r + 1
    m = 1 << cap
    z = [*labels, 0, *[2 * x + t for x in labels for t in (0, 1)]]
    result = np.zeros((d, len(z), k * k), dtype=np.uint64)
    for i, x in enumerate(z):
        f = [
            sum(
                comb(j, t) * pow(beta, j - t, m)
                for j in range(t, x.bit_length())
                if x >> j & 1
            )
            * (1 << (r * t))
            % m
            for t in range(d)
        ]
        v = [1] + [0] * (d - 1)
        for t in range(k):
            for e in range(k):
                w = pow(x, e, m)
                result[:, i, e * k + t] = [(w * c) % m for c in v]
            v = [sum(v[j] * f[u - j] for j in range(u + 1)) % m for u in range(d)]
    return result


def certify(k, basis, beta, r):
    _, E, L = basis
    cap = E[-1] + 1
    assert cap <= 64
    A = initial(k, L, beta, r, cap)
    path = []
    prior = 0
    for i, v in enumerate(E):
        d = v - prior
        rows = k * k - i
        if d:
            if np.any(A & np.uint64((1 << d) - 1)):
                return None
            A >>= d
        prior = v
        # The pivot belongs to one of the proposed generating rows.
        eligible = (A[0, :rows, :] & 1) & ~(
            np.bitwise_or.reduce(A[1:, :rows, :], axis=0) & 1
        )
        if not np.any(eligible):
            return None
        e, j = map(int, divmod(np.argmax(eligible), rows))
        path.append([e, j, len(A)])
        if rows == 1:
            break
        A[:, [0, e]] = A[:, [e, 0]]
        A[:, :, [0, j]] = A[:, :, [j, 0]]
        B = np.zeros((2 * len(A) - 1, A.shape[1] - 1, rows - 1), dtype=np.uint64)
        # Clear by multiplying each other row by a unit and subtracting a
        # polynomial multiple of the pivot row. Do not truncate in T.
        for t, z in enumerate(A):
            B[t : t + len(A)] += A[:, 1:, 1:] * z[0, 0] - A[:, 1:, :1] * z[0, 1:]
        B &= np.uint64((1 << (cap - v)) - 1)
        live = np.flatnonzero(np.any(B != 0, axis=(1, 2)))
        assert len(live)
        A = B[: int(live[-1]) + 1]
    return path


def proof(k, basis, beta, r=4):
    p = certify(k, basis, beta, r)
    if p is not None:
        return [[beta % (1 << r), r, p]]
    if r >= 8:
        return []
    out = []
    for b in (beta, beta + (1 << r)):
        row = proof(k, basis, b, r + 1)
        if not row:
            return []
        out.extend(row)
    return out


def run(times, inputs):
    panel = get("gainbox", inputs)
    result = []
    for k in range(2, 11):
        for m in (0, 1):
            basis = panel[str(k)]["3" if m else "None"]
            beta = g.phase(*source(3), 64) if m else -2
            receipt = proof(k, basis, beta)
            assert len(receipt) == 1 and receipt[0][:2] == [6 if m else 14, 4]
            assert len(receipt[0][2]) == k * k
            result.append([k, m, receipt])
    return result
