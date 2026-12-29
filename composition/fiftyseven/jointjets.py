"""Exact second-order singular exponents for a common short frequency list."""

import numpy as np
from sympy import Matrix

from ..fiftysix.siteaddress import schedules, table
from ..fiftysix.sitespectrum import jets
from ..fortyseven.common import get
from .commonlist import PAIRS

REQUIRES = ("commonlist",)


def leading(name, sites):
    v = dict(schedules(4))[name]
    T, _, P, _, _ = table(4)
    e = T.sum(axis=1) - T[0].sum()
    R = np.eye(17, dtype=np.int64)[e].T
    W = (2 * (8 * T - T * T) + 96 * np.array(v)[T]).sum(axis=1)
    A = [Matrix(((R * W**i) @ P).tolist()) for i in range(3)]
    p = 1543
    K = Matrix.eye(14)
    cols = []
    sizes = []
    for i, U in enumerate(A):
        D = U * K
        pivots = D.rref()[1]
        sizes.append(len(pivots))
        # Nonzero scalar denominators are immaterial.
        M = Matrix(
            [[j**i * pow(195, 8 * j * b, p) % p for b in range(17)] for j in sites]
        )
        cols.append(M * D[:, pivots])
        if i < 2:
            K = K * Matrix.hstack(*D.nullspace())
    assert np.cumsum(sizes).tolist() == jets(4, v)
    u = Matrix.hstack(*cols)
    d = u.det(method="domain-ge")
    assert int(d.q) % p
    return sizes, int(d.p) * pow(int(d.q), -1, p) % p


def run(times, inputs):
    choices = get("commonlist", inputs)
    result = {
        label: {k: leading(k, choices[label]["list"]) for k in PAIRS}
        for label in ("first", "joint", *PAIRS)
    }
    assert all(v[1] for v in result["joint"].values())
    return result
