"""Minimum joint impossible nonexpiry after discharging forced singletons."""

from pysat.card import CardEnc
from pysat.solvers import Solver

from ..fortyeight.displacement import run as source


def proof(clauses, expired, payments, extras, ids):
    with Solver(name="cadical195", bootstrap_with=clauses) as s:
        assert s.solve()
        forced = [v for v in payments if not s.solve(assumptions=[-v])]
        rest = [v for v in payments if v not in forced]
        labels = [ids.obj(v)[1:] for v in rest]

        def result(core, cert, cal):
            return {
                "forced": [ids.obj(v)[1:] for v in forced],
                "labels": labels,
                "dual": cert,
                "first": core,
                "calendar": cal,
            }

        def witness():
            model = set(s.get_model())
            return [
                [i, j]
                for v in model
                if v > 0 and (t := ids.obj(v)) and t[0] == "p"
                for i, j in [t[1:]]
            ]

        if s.solve(assumptions=[-v for v in rest]):
            return result(None, [], sorted(witness()))
        cert = []
        for k in range(1, len(rest) + 1):
            with Solver(
                name="cadical195",
                bootstrap_with=cert
                + CardEnc.atmost(list(range(1, len(rest) + 1)), bound=k).clauses,
            ) as h:
                while h.solve():
                    M = set(h.get_model())
                    A = [-v for i, v in enumerate(rest, 1) if i in M]
                    if not s.solve(assumptions=A):
                        assert len(A) == k
                        cal = []
                        for v in A:
                            assert s.solve(assumptions=[x for x in A if x != v])
                            cal.append([ids.obj(-v)[1:], sorted(witness())])
                        return result([ids.obj(-x)[1:] for x in A], cert, cal)
                    for x in rest:
                        if -x not in A and s.solve(assumptions=A + [-x]):
                            A.append(-x)
                    C = [i for i, x in enumerate(rest, 1) if -x not in A]
                    assert C
                    h.add_clause(C)
                    cert.append(C)
    raise AssertionError


def run(times, inputs):
    result = []
    prev = None
    for r in range(5):
        d = source(times, inputs, radius=r, zero=True, audit=proof)
        assert prev is None or set(d["forced"]) <= prev
        prev = set(d["forced"])
        result.append(d)
    return result
