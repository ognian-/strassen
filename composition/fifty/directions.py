"""Minimum number of the 98 inherited normals certifying width ten impossible."""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from .common import old


def minimum(n, cuts, demand, upper=None):
    rows = np.array([[m >> i & 1 for i in range(n)] for m in cuts])
    z = milp(
        np.ones(n),
        constraints=LinearConstraint(rows, demand, np.inf),
        integrality=1,
        bounds=Bounds(0, 1),
        options={"mip_rel_gap": 0},
    )
    assert z.success
    v = sum(1 << int(i) for i in np.flatnonzero(z.x > 0.5))
    assert all((v & m).bit_count() >= demand for m in cuts)
    return v


def run(times, inputs):
    z = old("banks")
    C = [r[-1] for r in z["proof"]]
    ids = [i for i, a in enumerate(C) if not any(b != a and b & a == b for b in C)]
    D = [C[i] for i in ids]
    history = []
    A = [(1 << len(D)) - 1]
    while True:
        use = minimum(len(D), A, 1)
        core = [i for j, i in enumerate(ids) if use >> j & 1]
        v = minimum(66, [C[i] for i in core], 3)
        if v.bit_count() > 10:
            break
        violations = sum(1 << j for j, m in enumerate(D) if (m & v).bit_count() < 3)
        assert violations and violations not in A
        A.append(violations)
        history.append([use, v, violations])
    return {"ids": ids, "core": core, "history": history, "witness": v}
