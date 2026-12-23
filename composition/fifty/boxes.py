"""Small inclusion-minimal certificate of impossible zero misses."""

from pysat.solvers import Solver

from ..fortyeight.displacement import run as source


def run(times, inputs):
    def audit(clauses, expired, payments, extras, ids):
        with Solver(name="cadical195", bootstrap_with=clauses) as s:
            U = [-x for x in payments]
            assert not s.solve(assumptions=U)
            C = list(s.get_core())
            for q in C[:]:
                if not s.solve(assumptions=[x for x in C if x != q]):
                    C.remove(q)
            return [len(U), [ids.obj(-x) for x in C]]

    return source(times, inputs, radius=3, zero=True, audit=audit)
