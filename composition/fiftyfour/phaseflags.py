"""Exact pointwise selection and the comparison of two separate observations."""

import z3 as z

from ..fiftythree._margin import X
from ..fiftythree._phase import generate
from ..fortyseven.common import get
from ._phasebox import S, branches, find, inside, m, zones
from .phaseschedule import cases_price, check_plan

ACTIONS = [(0, 1), (1, 2), (2, 1), (1, 4), (7, 8), (8, 11)]


def run(times, inputs):
    units, rows = generate()
    p = cases_price()
    info = get("phasesets", inputs)
    U = {q: (a, b) for q, a, b in rows}
    assert units == S
    proofs = []
    tests = {}
    log = [[[], []] for i in range(6)]
    for i, (zn, (lo, x, y)) in enumerate(zip(zones(), branches(), strict=True)):
        for k, r in enumerate(ACTIONS[i]):
            j = m <= lo if not k else (m > lo if zn[2] else m >= lo)
            row = check_plan(U, r, z.And(inside(zn), j), p, p, 0)
            proofs.append(row)
            assert row[1] in info["optima"][i][k]
            if i in (0, 1, 3):
                # Strengthen exact incompatibility to a sharp price of
                # using the wrong class anywhere in the window.
                if i == 0:
                    y = x + lo - m if k == 0 else x + 10 * S
                tests[i, k] = z.And(
                    inside(zn),
                    m < lo if not k else m > lo,
                    X[-1] < (y if not k or i == 0 else x),
                )
    for t, (a, b) in U.items():
        for j, k in find(a, b, tests):
            log[j][k].append(t)
    for i in (0, 1, 3):
        a, b = log[i]
        assert a and b and set(a).isdisjoint(b), (i, len(a), len(b), set(a) & set(b))
    return {"proofs": proofs, "strict": log}
