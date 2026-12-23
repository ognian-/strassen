from itertools import combinations

from ..fortythree import dispatch, recovery


def run(times, inputs):
    out = []
    for loc, fee in [(False, 0), (True, 0), (True, 1)]:
        tests = dispatch.run(times, inputs, loc, fee)
        out.append([loc, fee, tests])
    repairs = [
        [pair, recovery.solve_all(1, 1, True, pair)]
        for pair in combinations(recovery.r.BITS, 2)
    ]
    return dict(openings=out, repairs=repairs)
