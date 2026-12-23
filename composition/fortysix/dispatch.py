"""Minimize a conflicting set of redirects and free a single literal."""

from ..fortyfive.dispatch import run as solve


def run(times, inputs):
    results = {}

    def core(solver, seals):
        def possible(G):
            return solver.solve(assumptions=list(G))

        assert not possible(seals)
        C = sorted(solver.get_core())
        assert not possible(C)
        for t in C[:]:
            if not possible(set(C) - {t}):
                C.remove(t)
        assert not possible(C)
        assert all(possible(set(C) - {x}) for x in C)
        singles = [seals[x] for x in C if possible(set(seals) - {x})]
        results.update(
            core=[[*seals[x], x > 0] for x in C], singles=singles, frozen=len(seals)
        )

    assert not solve(times, inputs, deviation=set(), diagnose=core)
    solution = solve(times, inputs, deviation={232})
    assert solution
    return dict(sealed=False, free=232, witness=solution, **results)
