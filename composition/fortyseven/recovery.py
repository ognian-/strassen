"""Allow a new probe in just the first position."""

from itertools import combinations

from ..fortyfive.recovery import r, solve_all


def run(times, inputs):
    from ..fortyfive.recovery import earlier

    panel = earlier("recovery")
    # Probe 3 gives one on state 1, zero on state 4. Both can arrive
    # at either ordinary answer after at most one flip.
    cases = []
    for small in (26, 27, 30, 31):
        for d in (0, 1):

            def ok(m):
                return all(
                    not m & u
                    or r.bill(m & u, d)[0][0]
                    <= panel["panels"][d]["cases"][u - 1]["target"]
                    for u in (small, small + 32)
                )

            assert ok(2) and ok(16) and not ok(18)
            assert all((a >> 1 & 1) != (a >> 4 & 1) for a in (3, 21))
            cases.append([small, d, 1, 4, 3, 21])
    return dict(
        cases=cases,
        rows=[
            [
                x,
                pair,
                solve_all(
                    1, 1, True, pair, cores=True, extra=(x, x), first=range(1, 32)
                ),
            ]
            for x in range(3)
            for pair in combinations(r.BITS, 2)
        ],
    )
