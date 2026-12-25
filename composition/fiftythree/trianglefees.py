"""Second substitution order, including a uniform cap and one further control."""

import z3 as z

from ._join import d, p, u, v
from ._joined import diff, thresholds
from .descent import unsat


def upper():
    F, h, t = thresholds(2)
    s = z.SolverFor("QF_LRA")
    s.add(*F)
    for condition in (3 * d <= 1, 2 * d >= 1, p <= 16):
        unsat(s, t == h, condition)
    s.add(3 * d > 1, 2 * d < 1, p > 16)
    for condition in (2 * (t - h) >= 3 * d - 1, t - h >= 1 - 2 * d, t - h >= p - 16):
        unsat(s, condition)


def witness():
    mark, hidden = diff(2, 0)
    q = z.Real("q")
    s = z.SolverFor("QF_LRA")
    s.add(3 * d >= 1 + 2 * q, 2 * d <= 1 - q, q >= 0)

    def sub(y):
        return z.simplify(
            z.substitute(y, (p, 16 + q), (u, 10 + 2 * q), (v, z.RealVal(12)))
        )

    U = sub(mark)
    V = [sub(t) for t in hidden]
    unsat(s, U != 112 + 2 * q)
    unsat(s, z.Or([t < 112 + 3 * q for t in V]))
    unsat(s, z.And([t > 112 + 3 * q for t in V]))
    return len(V)


def run(times, inputs):
    w = witness()
    upper()
    return {
        "order": 2,
        "skeletons": w,
        "window": ["1/3", "1/2"],
        "peak": ["3/7", "1/7"],
        "base": 112,
    }
