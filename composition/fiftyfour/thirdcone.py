"""Independent exact check of the order-three anonymous cone with linear real arithmetic."""

import z3 as z

from ..fiftythree._join import d, p, u, v
from ..fiftythree._joined import diff, thresholds
from ..fiftythree.descent import unsat


def upper():
    F, h, t = thresholds(3)
    s = z.SolverFor("QF_LRA")
    s.add(*F)
    for condition in (4 * d <= 1, 3 * d >= 1, p <= 16):
        unsat(s, t == h, condition)
    s.add(4 * d > 1, 3 * d < 1, p > 16)
    for condition in (2 * (t - h) >= 4 * d - 1, t - h >= 1 - 3 * d, t - h >= p - 16):
        unsat(s, condition)


def witness():
    mark, hidden = diff(3, 0)
    q = z.Real("q")
    s = z.SolverFor("QF_LRA")
    s.add(4 * d >= 1 + 2 * q, 3 * d <= 1 - q, q >= 0)

    def sub(y):
        return z.simplify(
            z.substitute(y, (p, 16 + q), (u, 10 + 2 * q), (v, z.RealVal(12)))
        )

    U = sub(mark)
    V = [sub(t) for t in hidden]
    unsat(s, U != 137 + 2 * q)
    unsat(s, z.Or([t < 137 + 3 * q for t in V]))
    unsat(s, z.And([t > 137 + 3 * q for t in V]))
    return len(V)


def run(times, inputs):
    w = witness()
    upper()
    return {
        "order": 3,
        "skeletons": w,
        "window": ["1/4", "1/3"],
        "peak": ["3/10", "1/10"],
        "base": 137,
    }
