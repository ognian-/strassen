"""Replay both receipts after fitting on A. All losses count half-nanoseconds."""

from fractions import Fraction

from ..fiftysix._menuprofiles import detail
from ..fiftysix.menuclock import offer
from ..fortyseven.common import get
from ._displaygame import bands, service
from .calibrate import GROUPS, MS, PHYSICAL, gain, key

REQUIRES = ("forecast", "calibrate")


def fitcheck(data, runs):
    records = []
    for common in (False, True):
        for group in GROUPS:
            env = {
                tuple(k): (lo, hi, d)
                for c, g, k, _, lo, hi, d in data["envelopes"]
                if c == common and g == group
            }
            samples = []
            for i, (n, pair, *_) in enumerate(runs):
                lo, hi, d = env[key(i, n, group)]
                x, y = sorted(gain(pair, common))
                samples.append(
                    [
                        x,
                        y,
                        max(0, lo - x, y - hi),
                        max(0, y - x - d),
                        max(y - x, lo - x, y - hi),
                    ]
                )
            records.append([common, group, samples])
    return records


def distance(p, q, lo, hi, width):
    """Distance to the clipped diagonal band in the oscillation norm."""
    assert p <= q and lo <= hi and 0 <= width <= hi - lo
    rise = min(q - p, width)
    x = max(lo, min(p, hi - rise))
    errors = [0, p - x, q - x - rise]
    bound = max(0, q - hi, lo - p, q - p - width)
    assert max(errors) - min(errors) == bound
    return bound


def charge(plan, runs, common, limit, grid):
    b = raw = service_cost = promised = spread = 0
    series = []
    vertex_bound = 0
    for i, (r, command) in enumerate(zip(runs, plan, strict=True)):
        _, pair, _, early, now = r
        mask, pending, extra, ask, late, a, install, spent, balance = command
        assert spent == install + pending * 35 + ask * 100 + late * 70
        assert not a or a & (mask | extra) or late
        raw += (install + late * 70) * MS + 2 * (early * pending + now * ask)
        b += spent * MS
        assert b + balance * MS == 600 * MS
        g = gain(pair, common)
        service_cost += service(g, offer(i), a)
        predicted = max(service(v, offer(i), a) for v in grid[i])
        promised += predicted

        # The paired points are correlated. The extremal perturbation
        # to any single feasible common prediction bounds each regret.
        def delta(point, g=g):
            v = [0, g[0] - point[0], g[1] - point[1]]
            return max(v) - min(v)

        drift = min(map(delta, grid[i]))
        p, q = sorted(g)
        lo, hi = min(grid[i])[0], max(grid[i])[0]
        drift = min(drift, max(q - p, lo - p, q - hi))
        vertex_bound += drift
        width = max(abs(x - y) for x, y in grid[i])
        exact = distance(p, q, lo, hi, width)
        assert exact <= drift
        spread += exact
        assert service_cost <= promised + spread
        extra_now = extra_bill = 0
        if limit[i] is not None and i < 8 and plan[i + 1][1]:
            extra_now = (plan[i + 1][6] + 35) * MS
            extra_bill = plan[i + 1][6] * MS + 2 * runs[i + 1][3]
        posted = b + extra_now
        measured = raw + extra_bill
        cap = limit[i]
        if cap is not None:
            assert promised + posted <= cap
            assert service_cost + measured <= cap + spread + measured - posted
        series.append(
            [posted, measured, promised, service_cost, cap, spread, vertex_bound]
        )
    return series


def oldstop(data):
    costs = []
    for mode, c, which, common, series in data["prefixes"]:
        over = [j for j, _, raw, _, _, _, _, _ in series if raw > c * 10**6]
        missed = [j for j, *_, flag in series if flag]
        lim = [j for j, _, _, _, _, _, a, b in series if b and not a]
        costs.append([mode, c, which, common, over, missed, lim])
    # The receipt checker prices exact jobs, all builds and every stop.
    t = data["timers"]
    return {
        "runs": t["runs"],
        "builds": t["build"],
        "pending": t["overlap"],
        "physical": t["summary"],
        "all_fees": t["costs"],
        "stops": costs,
        "installed": data["installed"],
    }


def solvency(series, runs, plan):
    # The largest scalar on every present read preserving credit at all
    # stops of this frozen policy. No changes to the issued commands.
    charges = []
    for k, line in enumerate(series):
        fixed = sum((p[6] + 70 * p[4]) * MS for p in plan[: k + 1])
        paid = sum(
            2 * (runs[i][3] * p[1] + runs[i][4] * p[3])
            for i, p in enumerate(plan[: k + 1])
        )
        if k < 8 and plan[k + 1][1] and line[4] is not None:
            paid += 2 * runs[k + 1][3]
            fixed += MS * plan[k + 1][6]
        assert fixed + paid == line[1]
        if paid:
            charges.append([(600 * MS - fixed), paid, k + 1])
    return min(charges, key=lambda a: Fraction(a[0], a[1])) if charges else None


def audit(data, forecasts, receipt):
    profile = detail(receipt)
    runs = profile["timers"]["runs"]
    updates = []
    for common, group, kind, optional, forced in forecasts["calibrated"]:
        grid = bands(data, common, group, kind)
        for flag, program in ((False, optional), (True, forced)):
            if not program:
                continue
            values, premium, last, plan = program
            for early, script in ((False, last), (True, plan)):
                limits = (
                    [t + premium for t in values[1:]]
                    if early
                    else [None] * 8 + [values[9]]
                )
                series = charge(script, runs, common, limits, grid)
                sd = solvency(series, runs, script)
                updates.append([common, group, kind, flag, early, sd, series])
    return {
        "old": oldstop(profile),
        "comparison": fitcheck(data, runs),
        "changes": updates,
    }


def run(times, inputs):
    data = get("calibrate", inputs)
    plans = get("forecast", inputs)
    return {
        side: audit(data, plans, PHYSICAL / f"menuclock.{side}.json") for side in "ab"
    }
