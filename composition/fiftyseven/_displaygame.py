"""Finite public-flag game with unequal route gains in a calibrated band."""

from functools import cache
from itertools import product

from ..fiftysix.menuclock import CALLS, CHANGES, alternatives, offer
from .calibrate import MS, key

INF = 10**30
QUOTES = (0, 1, 2)


def bands(data, common, group, kind):
    env = {
        tuple(k): (lo, hi, d)
        for c, g, k, _, lo, hi, d in data["envelopes"]
        if c == common and g == group
    }

    def points(i, n):
        if group == "nominal":
            lo, hi, d = (45 * n - 1) * MS, (55 * n - 1) * MS, 0
        else:
            lo, hi, d = env[key(i, n, group)]
        delta = {"common": 0, "rectangle": hi - lo, "observed": d}[kind]
        return tuple(
            sorted(
                {
                    (lo, lo),
                    (hi, hi),
                    (lo, lo + delta),
                    (hi, hi - delta),
                    (lo + delta, lo),
                    (hi - delta, hi),
                }
            )
        )

    return tuple(points(i, n) for i, n in enumerate(CALLS))


def service(gains, fee, choice):
    v = [0, *[g - f * MS for g, f in zip(gains, fee, strict=True)]]
    return max(v) - v[choice]


def prices(grid):
    costs = []
    for i, points in enumerate(grid):
        known = [
            tuple(max(service(g, fee, a) for g in points) for a in QUOTES)
            for fee in alternatives(i)
        ]
        costs.append((*known, tuple(map(max, zip(*known, strict=True)))))
    return tuple(costs)


def solve(costs, h, budget, stop=None, *, prep=None, refresh=False, mode="joint"):
    """Moves are measured in ms, loss in half-ns. A price of None disables revision."""
    masks = (0,) if mode in ("late", "defer") else range(4)
    can_revise = mode not in ("early", "defer")
    new_ask = mode not in ("pending", "defer")
    old_ask = mode not in ("immediate", "defer")

    # Use the first deterministic minimizer in the LVI order.
    def pick(values):
        return min(values, key=lambda z: z[0], default=(INF, None))

    @cache
    def V(i, b, k, token):
        if i == h:
            return (-stop[i] if stop else 0), None
        options = []
        for mask, pending in product(masks, range(1 + int(i > 0 and old_ask))):
            start = 40 * mask.bit_count() + 35 * pending
            if b < start:
                continue
            # A pre-flag purchase may depend on the paid advisory answer.
            menu = QUOTES if pending else (3,)

            def decision(advice, pending=pending, mask=mask, start=start):
                adds = [0]
                if pending and token and b >= start + prep:
                    adds.extend(x for x in (1, 2) if not x & mask)
                for extra in adds:
                    spent = start + (prep if extra else 0)
                    flags = range(1 + int(i > 0 and k > 0))
                    branches = tuple(
                        second(
                            i,
                            b - spent,
                            k - f,
                            token - int(bool(extra)),
                            mask | extra,
                            advice if not f else 3,
                            bool(refresh and f),
                        )
                        for f in flags
                    )
                    score = max(x[0] for x in branches) + spent * MS
                    if stop and i:
                        score = max(score, (spent * MS if pending else 0) - stop[i])
                    yield score, (extra, tuple(x[1] for x in branches))

            cases = [pick(decision(j)) for j in menu]
            options.append(
                (max(x[0] for x in cases), (mask, pending, tuple(x[1] for x in cases)))
            )
        return pick(options)

    @cache
    def second(i, b, k, token, mask, known, compulsory):
        options = []
        for ask in range(int(compulsory), 1 + int(new_ask and b >= 100 and known == 3)):
            possible = QUOTES if ask else (known,)
            decisions = []
            for j in possible:
                values = []
                for a in QUOTES:
                    fee = 70 if a and not a & mask else 0
                    left = b - 100 * ask - fee
                    if left < 0 or (fee and not can_revise):
                        continue
                    tail = V(i + 1, left, k, token)[0]
                    values.append((tail + costs[i][j][a] + fee * MS, a))
                decisions.append(pick(values))
            options.append(
                (
                    max(x[0] for x in decisions) + 100 * ask * MS,
                    (ask, tuple(x[1] for x in decisions)),
                )
            )
        return pick(options)

    count = int(prep is not None)
    value = V(0, budget, 2, count)[0]
    plan = []
    if value < INF // 2:
        b, k = budget, 2
        for i in range(h):
            mask, pending, before = V(i, b, k, count)[1]
            old = alternatives(i).index(offer(i, True))
            extra, replies = before[old if pending else 0]
            count -= int(bool(extra))
            flag = int(i in CHANGES)
            k -= flag
            ask, choices = replies[flag]
            actual = alternatives(i).index(offer(i))
            a = choices[actual if ask else 0]
            late = int(bool(a and not a & (mask | extra)))
            activation = 40 * mask.bit_count() + (prep if extra else 0)
            spent = activation + 35 * pending + 100 * ask + 70 * late
            b -= spent
            assert b >= 0 and (not refresh or not flag or ask)
            plan.append([mask, pending, extra, ask, late, a, activation, spent, b])
    V.cache_clear()
    second.cache_clear()
    return (value if plan else None), plan


def both(costs, credit, **kwargs):
    vals = [0]
    for h in range(1, len(CALLS) + 1):
        v, last = solve(costs, h, credit, **kwargs)
        assert v is not None
        vals.append(v)
    premium, plan = solve(costs, len(CALLS), credit, tuple(vals), **kwargs)
    return [vals, premium, last, plan]
