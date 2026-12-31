"""Integral population decoders and the projections of all physical rows."""

import numpy as np
from gmpy2 import gcd, invert, mpz

from ..fiftyeight import calibrations_joint as old
from ..fiftyfive import _oddminor as om
from ..fiftysix import readback
from ..fortyseven.common import past


def rounding(A):
    # Recover an integral matrix within a fixed residue class by rounding.
    n = len(A)
    B = np.linalg.inv(A)
    for bits in (27, 32, 36, 39, 42):
        z = 1 << bits
        if n * float(np.max(abs(B))) * z >= 2**62:
            continue
        Q = np.rint(z * B).astype(np.int64)
        u, v = np.divmod(Q, 1 << 23)
        P = om.exact(A, u)
        assert np.max(abs(P)).item() < 1 << 38
        R = (P << 23) + om.exact(A, v) - z * np.eye(n, dtype=np.int64)
        assert int(np.max(abs(R))) * n < 2**62
        h = max(int(np.max(abs(Q).sum(axis=r))) for r in (0, 1))
        f = max(int(np.max(abs(R).sum(axis=r))) for r in (0, 1))
        if f < z and 2 * h * f < z * (z - f):
            return Q, z, (h + z - f - 1) // (z - f), [h, f, bits]
    raise ArithmeticError("need a sharper approximation")


class Instrument:
    def __init__(self, p):
        U, chosen = old.receiver(p)
        n = len(chosen)
        meta = past(57, "binthree")[str(p)]["anchors"]
        extras = meta["entrants"]
        physical = chosen + extras
        A = U[chosen]
        d = mpz(past(56, "binpairs")[str(p)]["physical"]["determinant"])
        z, drop = meta["drop"]
        assert physical[z] == drop and len(set(physical)) == n + 2
        self.n = n
        self.physical = physical
        self.U = U
        self.p = p
        self.d = d
        self.z = z
        self.Q, self.Z, self.h, self.round = rounding(A)
        rows = []
        for m, t in om.lifted(A, U[extras], int(d)):
            assert d % m == 0
            rows.append([mpz(k) * (d // m) for k in t])
        self.G = G = rows[0] + [-d, mpz(0)]
        self.H = H = rows[1] + [mpz(0), -d]
        assert gcd(G[z], d) == 1
        self.C = C = [(G[z] * b - H[z] * a) // d for a, b in zip(G, H, strict=True)]
        assert all(
            G[z] * b - H[z] * a == d * c for a, b, c in zip(G, H, C, strict=True)
        )
        self.index = [int(gcd(a, b, c)) for a, b, c in zip(G, H, C, strict=True)]
        self.before = past(58, "calibrations_joint")[p - 6]
        assert self.index == self.before["indices"]
        column = readback.column(A, z, int(d))
        v = invert(G[z], d)
        self.r = [(v * x) % d for x in column]
        self.D = d * self.Z

    def entry(self, j, i):
        if i >= self.n:
            return self.r[j] if i == self.n else mpz(0)
        return (
            (int(self.Q[j, i]) + self.Z // 2) * self.d - self.Z * self.r[j] * self.G[i]
        ) // self.D

    def row(self, j):
        k = self.r[j] * self.Z
        h = self.Z // 2
        return [
            ((q + h) * self.d - k * a) // self.D
            for q, a in zip(self.Q[j].tolist(), self.G[: self.n], strict=True)
        ] + [self.r[j], mpz(0)]

    def residues(self):
        # The entire character matrix. Column i identifies the quotient of
        # the full population lattice by all installed readings except i.
        t = np.array(self.index, np.int64)
        J = np.flatnonzero(t > 1)
        if not len(J):
            raise ValueError("the experiment assumes an obstructed loss")
        k = self.Z // 2
        cols = [(self.G[i], self.index[i]) for i in J]
        assert max(J) < self.n

        def compress(j):
            c = self.Z * self.r[j]
            return [
                int((((q + k) * self.d - c * g) // self.D) % b)
                for q, (g, b) in zip(self.Q[j, J].tolist(), cols, strict=True)
            ]

        R = np.array([compress(j) for j in range(self.n)], dtype=np.int64)
        values = om.exact(self.U, R) % t[J]
        desired = np.zeros((len(t), len(J)), np.int64)
        desired[J, np.arange(len(J))] = 1
        assert np.array_equal(values[self.physical], desired)
        return J, values
