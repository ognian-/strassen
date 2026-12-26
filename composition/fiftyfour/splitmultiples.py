"""Minimum batch size at the sharp weighted price, by forced tight rows."""

from fractions import Fraction as F
from math import lcm

import numpy as np
from sympy import Matrix

from ..fortyseven.common import get
from .splitratio import edges


def denominator(U, active, w):
    # At a tight edge, every split used in the upper certificate attains
    # the same initial value. Pool rows identical on these differences.
    reps = []
    tags = []
    for j, (A, J) in enumerate(zip(U, active, strict=True)):
        local = {}
        for i in J:
            v = [int(k == j) for k in range(len(U))]
            v += [int(A[i, b] - A[i, w[0][0]]) for b, a in w[1:]]
            local.setdefault(tuple(v), []).append(int(i))
        reps.extend(local)
        tags.extend(local.values())
    A = Matrix(reps).T
    rhs = Matrix([1] * len(U) + [0] * (len(w) - 1))
    # Every active signature is forced. Compute an exact, checkable minor.
    rows = A.T.rref()[1]
    assert len(rows) == len(reps)
    B = A.extract(rows, range(len(reps)))
    z = B.inv() * rhs.extract(rows, [0])
    assert A * z == rhs and all(x >= 0 for x in z)
    Q = lcm(*(int(x.q) for x in z))
    return {
        "period": Q,
        "rows": list(rows),
        "minor": int(B.det()),
        "signatures": tags,
        "counts": [int(x * Q) for x in z],
    }


def audit(S, R):
    c = tuple(map(int, S["corners"]))
    r = F(S["rate"])
    D = {(x, a, z): w for x, a, z, w in S["upper"]}
    if not S["dual"]:
        assert r == F(R["rate"])
    obligations = 0
    tight = []
    for x, a, y, P, U, V in edges(c):
        for z in range(len(V[0][0])):
            obligations += 1
            key = x, a, z
            if key in D:
                w = D.pop(key)
            else:
                g = sum(
                    (
                        r.denominator * (v - q[:, z, None]) - r.numerator * t[:, None]
                    ).max(0)
                    for t, v, q in zip(P, U, V, strict=True)
                )
                w = [(int(g.argmin()), 1)]
            mass = sum(n for i, n in w)
            assert all(t > 0 for i, t in w)
            W = np.zeros(len(V[0][0]), int)
            for i, n in w:
                W[i] += n
            values = [
                r.denominator * (A @ W - mass * B[:, z]) - r.numerator * mass * p
                for A, B, p in zip(U, V, P, strict=True)
            ]
            t = sum(int(q.max()) for q in values)
            assert t <= 0
            if t == 0 and S["dual"]:
                J = [np.flatnonzero(A == A.max()) for A in values]
                tight.append(
                    {
                        "edge": list(key),
                        "active": [list(map(int, j)) for j in J],
                        **denominator(U, J, w),
                    }
                )
    assert not D and obligations == R["trials"]
    m = 1
    if S["dual"]:
        m = S["dual"]["multiplicity"]
        assert m > 1 and tight and all(t["period"] == m for t in tight)
    return {
        "corners": S["corners"],
        "rate": str(r),
        "obligations": obligations,
        "period": m,
        "tight": tight,
    }


def run(times, inputs):
    S = get("splitduals", inputs)
    R = get("splitratio", inputs)
    return {"cases": [audit(s, r) for s, r in zip(S["cases"], R["cases"], strict=True)]}
