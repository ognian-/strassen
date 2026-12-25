"""First serial separation in the paired-response problem and its sharp price."""

import z3 as z

from ._join import bound, common, d, p, u, v
from ._joined import diff, thresholds
from ._serial import graph


def unsat(s, *conditions):
    ans = s.check(*conditions)
    assert ans == z.unsat, (ans, s.model() if ans == z.sat else None)


def upper():
    F, h, t = thresholds(1)
    s = z.SolverFor("QF_LRA")
    s.add(*F)
    for condition in (2 * d <= 1, d >= 1, p <= 16, p >= 17):
        unsat(s, t == h, condition)
    interior = (2 * d > 1, d < 1, p > 16, p < 17)
    for value in (d - z.RealVal("1/2"), 1 - d, p - 16):
        unsat(s, *interior, t - h >= value)


def witness():
    mark, hidden = diff(1, 0)
    q = z.Real("q")
    s = z.SolverFor("QF_LRA")
    s.add(2 * d >= 1 + 2 * q, d <= 1 - q, q >= 0)

    def sub(y):
        return z.simplify(
            z.substitute(y, (p, 16 + q), (u, 10 + 2 * q), (v, z.RealVal(12)))
        )

    U = sub(mark)
    V = [sub(t) for t in hidden]
    unsat(s, U != 87 + 2 * q)
    unsat(s, z.Or([t < 87 + 3 * q for t in V]))
    unsat(s, z.And([t > 87 + 3 * q for t in V]))
    return len(V)


def first():
    for k in (0, 1):
        s = z.SolverFor("QF_LRA")
        s.add(*bound(), common(k, False))
        unsat(s)
    for anon in (False, True):
        P, _H = graph(0, anon)
        if anon:
            assert all(m != 1 for f, m, c in P)
    return True


def run(times, inputs):
    upper()
    count = witness()
    return {
        "preceding": first(),
        "anonymous": [1, 0],
        "binary": [0, 2],
        "skeletons": count,
        "inequalities": ["d > 1/2", "d < 1", "p > 16", "p < 17"],
        "envelope": ["d-1/2", "1-d", "cap-16"],
        "prices": ["87+2q", "87+3q"],
    }
