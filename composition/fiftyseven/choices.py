"""Independent credit arrays. Reveal a job's concurrency just before installation."""

import numpy as np

from ..fortyseven.common import get
from ._displaygame import MS, bands, prices
from .forecast import alternate

REQUIRES = ("calibrate", "forecast", "validation")
INF = 10**17


def spend(values, p):
    if p == 0:
        return values
    z = np.full_like(values, INF)
    if p < values.shape[-1]:
        z[..., p:] = np.minimum(INF, values[..., :-p] + p * MS)
    return z


def stage(grid, tail, i, pending=35, current=100):
    # Axes of the value function are remaining expiry count and credit.
    # An expiry can be used even if no advisory price is read.
    base = np.full_like(tail, INF)
    extra = spend(tail, 70)
    for mask in range(4):
        options = [tail, tail if mask & 1 else extra, tail if mask & 2 else extra]
        after = np.minimum.reduce(
            [x[None, ...] + grid[:, j, None, None] for j, x in enumerate(options)]
        )
        seen = np.max(after[:3], axis=0)
        blind = np.minimum(after[3], spend(seen, current))
        if i:
            skip, buy = blind.copy(), seen.copy()
            skip[1:] = np.maximum(blind[1:], blind[:-1])
            buy[1:] = np.maximum(seen[1:], blind[:-1])
            candidate = np.minimum(skip, spend(buy, pending))
        else:
            candidate = blind
        base = np.minimum(base, spend(candidate, 40 * mask.bit_count()))
    return base


def backward(cost, charges, disclosure=None, h=9):
    u = np.zeros((3, 601), dtype=np.int64)
    for i in reversed(range(h)):
        g = [cost[i]]
        if disclosure and i in disclosure:
            g = disclosure[i]
        u = np.maximum.reduce(
            [stage(np.asarray(item), u, i, *charges[i]) for item in g]
        )
    return u[2]


def clipped(flags):
    # Use the per-date larger measured query price as an ex post tariff.
    # Round up to milliseconds. The cap remains exact on this integer grid.
    return [
        [max((side[i][j] + 999_999) // 1_000_000 for side in flags) for j in (3, 4)]
        for i in range(9)
    ]


def prices_of_information(cost, fees):
    value = int(backward(cost, fees)[-1])
    changes = []
    for i in range(9):
        penalty = []
        for mask in (1, 2, 3):
            revised = list(fees)
            revised[i] = tuple(
                601 if (mask >> j) & 1 else p for j, p in enumerate(fees[i])
            )
            penalty.append(int(backward(cost, revised)[-1]) - value)
        assert 0 <= max(penalty[:2]) <= penalty[2]
        changes.append(penalty)
    return [value, changes]


def run(times, inputs):
    cal = get("calibrate", inputs)
    replay = get("validation", inputs)
    prior = get("forecast", inputs)
    original = [(35, 100)] * 9
    real = clipped([replay[x]["old"]["runs"] for x in "ab"])
    nominal = prices(bands(cal, False, "nominal", "common"))
    ref = next(x[1] for x in prior["controls"] if x[0] == "joint")
    assert all(
        int(backward(nominal, original, h=h)[-1]) == ref[h] for h in range(1, 10)
    )
    variants = []
    for common in (False, True):
        X, Y = (alternate(cal, common, "rectangle", i) for i in range(2))
        cost = np.maximum(np.asarray(X), np.asarray(Y))
        base, trials = prior["pilot"][int(common)]
        assert int(backward(cost, original)[-1]) == base
        tables = [backward(cost, original, {i: (X[i], Y[i])}) for i in range(9)]
        rows = []
        for f, known, _ in trials:
            actual = [int(a[600 - f]) + f * MS for a in tables]
            assert all(y >= x for x, y in zip(known, actual, strict=True))
            rows.append([f, actual, min(base, *actual)])
        largest = [
            max(
                (f for f in range(601) if int(a[600 - f]) + f * MS < base), default=None
            )
            for a in tables
        ]
        before = prices(bands(cal, common, "concurrency", "rectangle"))
        variants.append([common, rows, largest, prices_of_information(before, real)])
    return {
        "ceil_ms": real,
        "posted": prices_of_information(nominal, original),
        "reconstructed": prices_of_information(nominal, real),
        "timely": variants,
    }
