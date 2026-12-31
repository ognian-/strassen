"""Advice about the real charge, before learning the supplementary capacity."""

import json
from fractions import Fraction as Q

REQUIRES = ("coldpages",)


def solve(system):
    # A name may be interpreted separately once the capacity is known.
    # In each case take the longest feasible interval at the current left end.
    def cover(r, limit):
        x = Q(0)
        plan = []
        while x < 9 and len(plan) < limit:
            rights = []
            for bids, target in system:
                floor = min(g + h * x for h, g, *_ in target)
                best = (x, -1)
                for i, (h, g, *_) in enumerate(bids):
                    if h * x + g - floor > r:
                        continue
                    y = min(
                        [Q(9), *((r + b - g) / (h - u) for u, b, *_ in target if h > u)]
                    )
                    best = max(best, (y, i))
                rights.append(best)
            y = min(t[0] for t in rights)
            if y <= x:
                break
            plan.append([x, y, [k for t, k in rights]])
            x = y
        return x == 9, plan

    D = 2 * max(h for trial in system for bank in trial for h, g, *_ in bank)
    unit = D * D + 1
    reports = []
    upper = 2000 * unit
    for k in range(1, 51):
        left = -1
        while upper - left > 1:
            mid = (left + upper) // 2
            feasible, _ = cover(Q(mid, unit), k)
            if feasible:
                upper = mid
            else:
                left = mid
        r = Q(upper + left, 2 * unit).limit_denominator(D)
        ok, plan = cover(r, k)
        assert Q(left, unit) < r <= Q(upper, unit) and ok
        if r:
            impossible, t = cover(r - Q(1, unit), k)
            assert not impossible
        else:
            t = []
        reports.append([r, plan, t])
        if not r or len(plan) < k:
            break
    else:
        raise AssertionError("fee cover")
    return reports


def run(times, inputs):
    S, L = [
        q["offers"]
        for q in json.loads((inputs / "coldpages.json").read_text())["pages"]
    ]
    return {
        "small": solve([(S, S)]),
        "large": solve([(L, L)]),
        "early": solve([(S, S), (L, L)]),
        "fixed": solve([(S, L)]),
    }
