"""Dual bounded hitting sets over feasible deadline calendars."""

from pysat.card import CardEnc
from pysat.solvers import Solver

from ..fortyeight.displacement import run as source


def run(times, inputs):
    def audit(clauses, expired, payments, extras, ids):
        with Solver(name="cadical195", bootstrap_with=clauses) as s:
            cert = []

            def question(n):
                with Solver(
                    name="cadical195",
                    bootstrap_with=CardEnc.atmost(
                        list(range(1, 1 + len(payments))), bound=n
                    ),
                ) as h:
                    for m in cert:
                        h.add_clause(m)
                    while h.solve():
                        A = [
                            -x for i, x in enumerate(payments, 1) if i in h.get_model()
                        ]
                        if not s.solve(assumptions=A):
                            return sorted(ids.obj(-x) for x in A)
                        for x in payments:
                            if -x not in A and s.solve(assumptions=A + [-x]):
                                A.append(-x)
                        C = [i for i, x in enumerate(payments, 1) if -x not in A]
                        h.add_clause(C)
                        cert.append(C)

            for k in range(6, -1, -1):
                z = question(k)
                if z is None:
                    break
            ans = question(k + 1)
            assert ans and len(ans) == k + 1
            near = []
            for x in sorted({ans[0], ans[-1]}):
                for j in (-1, 1):
                    alt = (x[1] + j, x[2] + j)
                    if alt in expired:
                        near.append(
                            [
                                x,
                                alt,
                                s.solve(
                                    assumptions=[-expired[t[1:]] for t in ans if t != x]
                                    + [-expired[alt]]
                                ),
                            ]
                        )
            with Solver(name="cadical195", bootstrap_with=clauses) as fresh:
                assert fresh.solve()
                singletons = [
                    ids.obj(x) for x in payments if not fresh.solve(assumptions=[-x])
                ]
            return {
                "singletons": singletons,
                "size": k + 1,
                "first": ans,
                "near": near,
                "dual": cert,
                "labels": [ids.obj(x) for x in payments],
            }

    return source(times, inputs, radius=3, zero=True, audit=audit)
