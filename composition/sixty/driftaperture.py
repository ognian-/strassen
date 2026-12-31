"""LX. Paying for gain calibration on physical polygon return schedules."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise, product
from math import gcd

import numpy as np
from mpmath.ctx_iv import MPIntervalContext

from .drift import emit

ERROR_SCALE = 4000
RATES = (0, 10, 32, 600, 5000)
SCALE = 10**14
SENSORS = ("height", "integral")
PHASES = ("independent", "chord", "aligned", "fixed")


def sensors(m):
    """Integer enclosures of radius one unit at SCALE."""
    iv = MPIntervalContext()
    iv.dps = 48

    def mark(i):
        z = i * iv.pi / m
        c = iv.cos(z)
        if i == 0:
            b = iv.mpf(1) / 2
        else:
            b = (
                3 * c / 2
                - iv.cos(2 * z)
                + (1 - c)
                * (iv.ln(2 - 2 * c) * iv.cos(2 * z) + (z - iv.pi) * iv.sin(2 * z))
            )
        return (4 + c) / 12, b, 2 - 2 * c

    def snap(x):
        j = round(float(x.a) * SCALE)
        assert j - 1 < x * SCALE < j + 1
        return j

    return tuple(
        tuple(snap(v) for v in column)
        for column in zip(*(mark(i) for i in range(m + 1)), strict=True)
    )


def units(n):
    return tuple(x for x in range(n) if gcd(x, n) == 1)


def histories(m, phase):
    n = 2 * m
    e = np.arange(0, n, 2)
    if phase in ("independent", "chord"):
        pairs = tuple(product(e, range(n)))
    elif phase == "aligned":
        pairs = tuple(zip(e, e, strict=True))
    else:
        assert phase == "fixed"
        pairs = ((0, 0),)
    moves = [
        (2 * g, h)
        for g in units(m)
        for h in units(n)
        if 2 * g < m and (phase == "aligned" or h < m)
    ]
    base = np.array(
        [(s, t, a, b) for (s, t), (a, b) in product(pairs, moves)], dtype=np.int16
    )
    v = np.arange(n, dtype=np.int16)[:, None]

    def points(i):
        z = (base[:, i] + v * base[:, i + 2]) % n
        return np.minimum(z, n - z)

    return base, points(0), points(1)


def schedules(m, ticks):
    n = 2 * m
    u = units(n)
    order = {x: i for i, x in enumerate(u)}

    def distance(x, y):
        t = abs(order[x] - order[y])
        return min(t, len(u) - t)

    for r in product(u, repeat=ticks - 1):
        w = (1, *r)

        def walk(v):
            return sum(distance(a, b) for a, b in pairwise(v)), v

        travel, lift = min(walk(tuple(i * b % n for i in w)) for b in u)
        cost = sum(i != j for i, j in pairwise(w)), len(set(w)), travel
        cells = tuple(j * x % n for j, x in enumerate(w, 1))
        yield cost, lift, cells


def separate(values, ppm):
    """Closed error intervals. Each date and each subject can drift."""

    def sep(a, b):
        margin = (10**6 * abs(a - b) - ppm * (a + b)) - 2 * SCALE * (
            10**6 // ERROR_SCALE
        )
        assert abs(margin) > 2 * (10**6 + ppm)
        return bool(margin > 0)

    return np.array([[sep(x, y) for y in values] for x in values], dtype=bool)


def packed(a):
    return int.from_bytes(np.packbits(a, bitorder="little").tobytes(), "little")


def damaged_levels(values, x, y, panel):
    """Round individual half distances, then take monotone order statistics."""
    scaled = np.array(values)
    d = np.abs(scaled[:, None] - scaled)
    step = 2 * SCALE // 10**9
    assert np.abs((d % step) - step // 2).min() > 2
    t = ((d + step // 2) // step).astype(np.int32)
    col = t[x, y]

    def score(at):
        a, b, c, d = (col[i] for i in at)
        left = np.minimum(a, b)
        right = np.minimum(c, d)
        middle = np.minimum(np.maximum(a, b), np.maximum(c, d))
        return int(np.maximum(np.maximum(left, right), middle).min())

    best = [0] * 4
    for (changes, *_), _word, offsets in panel:
        best[changes] = max(best[changes], score(offsets))
    return np.maximum.accumulate(best).tolist()


def antichain(counter, examples):
    out = []
    for z in sorted(counter):
        if not any(all(i <= j for i, j in zip(rec[0], z, strict=True)) for rec in out):
            out.append((z, counter[z], examples[z]))
    return out


def prices(books, all_bits, add_chord, ticks, schedules):
    """Pass all pairs with at least one, or at least two, non-overlaps."""
    costs = [Counter() for _ in range(3)]
    witnesses = [{} for _ in range(3)]
    failed = [None, None]
    changed = [Counter() for _ in range(3)]
    moved_w = [{} for _ in range(3)]
    calls = ticks + int(add_chord)
    attempts = [s for k in range(calls + 1) for s in combinations(range(calls), k)]
    for base, lift, at in schedules:
        if add_chord:
            at = (*at, -1)

        def buy(idx, dates, base=base, lift=lift, bank=costs, book=witnesses):
            key = base + (len(dates),)
            bank[idx][key] += 1
            book[idx].setdefault(
                key, (lift, tuple(0 if i == ticks else i + 1 for i in dates))
            )

        got = [False, False, False]

        def unsolved(book, dates, at=at):
            a = b = 0
            for i, k in enumerate(at):
                v = book[i in dates][k]
                b |= a & v
                a |= v
            return all_bits ^ (b if ticks == 4 else a)

        moved = [False] * 3
        start = next((i for i in range(1, len(lift)) if lift[i] != lift[0]), ticks)
        stable = tuple(range(start)) + ((ticks,) if add_chord else ())
        for dates in attempts:
            if all(got) and all(moved):
                break
            ok = []
            for j, book in enumerate(books):
                lost = unsolved(book, dates)
                if lost and failed[j] is None:
                    failed[j] = (at, dates, (lost & -lost).bit_length() - 1)
                ok.append(not lost)
            for i, yes in enumerate((*ok, all(ok))):
                if yes and not got[i]:
                    got[i] = True
                    buy(i, dates)
            if not all(moved) and not any(i in dates for i in stable):
                fresh = [not unsolved(b, stable + dates) for b in books]
                for i, yes in enumerate((*fresh, all(fresh))):
                    if yes and not moved[i]:
                        moved[i] = True
                        buy(i, dates, bank=changed, book=moved_w)
    return {
        "fronts": [antichain(c, w) for c, w in zip(costs, witnesses, strict=True)],
        "coverage": [sum(c.values()) for c in costs],
        "first_failure": failed,
        "after_first_move": [
            antichain(c, w) for c, w in zip(changed, moved_w, strict=True)
        ],
    }


def board(m):
    v = sensors(m)
    panel = {i: list(schedules(m, i)) for i in (2, 4)}
    result = {"m": m, "reports": v, "phases": {}}
    for phase in PHASES:
        base, x, y = histories(m, phase)
        all_bits = (1 << len(base)) - 1

        @cache
        def masks(sensor, ppm, xx=x, yy=y):
            if sensor == 2:
                return packed(separate(v[2], ppm)[xx[0], yy[0]])
            return [packed(row) for row in separate(v[sensor], ppm)[xx, yy]] + [
                masks(2, ppm)
            ]

        cases = []
        for ppm in RATES:
            books = [[masks(i, ppm), masks(i, 0)] for i in range(2)]
            for ticks, rows in panel.items():
                answer = prices(books, all_bits, phase == "chord", ticks, rows)
                cases.append(dict(ppm=ppm, ticks=ticks, **answer))
        if phase == "independent":
            result["old"] = [damaged_levels(values, x, y, panel[4]) for values in v[:2]]
        result["phases"][phase] = {"histories": len(base), "cases": cases}
    return result


def run():
    return [board(m) for m in (15, 21)]


if __name__ == "__main__":
    emit(run())
