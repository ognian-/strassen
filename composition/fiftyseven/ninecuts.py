"""A cut at the second threshold crossing and a test of the full-range alternative."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import prod

from ..liv_pilot.punctures import cells


def cut_cost(a, b):
    """Twice the area of P(a) union -P(b)."""
    total = 2 * sum(a[i] * a[j] + b[i] * b[j] for i, j in combinations(range(3), 2))
    for i, j, k in permutations(range(3)):
        d = min(a[i], b[k])
        total -= (
            d * d
            - max(0, d - a[j]) ** 2
            - max(0, d - b[j]) ** 2
            + max(0, d - a[j] - b[j]) ** 2
        )
    return total


def shapes(m, s, t):
    assert 0 < s < t < m
    return [
        ((m, s, s), (m - t, m - s, m)),
        ((t, t, s), (m - s, m - s, m)),
    ]


def threshold(m):
    for ds, dt in product(range(2), repeat=2):
        s, t = 45 * m // 100 + ds, 64 * m // 100 + dt
        bill = [cut_cost(*v) for v in shapes(m, s, t)]
        if max(bill) <= 3 * m * m:
            return [s, t, bill]
    raise AssertionError(m)


def volume(box):
    return prod(b - a + 1 for a, b in box)


def price(m, box):
    h = sum(b for _, b in box)
    lags = [m + b - a for a, b in box]
    return (
        h * h
        - sum(max(0, h - j) ** 2 for j in lags)
        + sum(max(0, h - sum(lags) + j) ** 2 for j in lags)
    )


def certificate(m):
    """Search only for positive witnesses. Validate the partitions independently."""
    cap = 3 * m * m

    def solve(box, k):
        if price(m, box) <= cap:
            return ()
        if k > 1:
            return branch(tuple(sorted(box)), k)

    @cache
    def branch(box, k):
        for u in [*range(k // 2, 0, -1), *range(k // 2 + 1, k)]:
            for j, (a, b) in enumerate(box):
                if (j and box[j - 1] == (a, b)) or a == b:
                    continue

                def fits(c, j=j, a=a, u=u):
                    return solve(box[:j] + ((a, c),) + box[j + 1 :], u) is not None

                if not fits(a):
                    continue
                lo, hi = a, b
                while lo + 1 < hi:
                    mid = (lo + hi) // 2
                    if fits(mid):
                        lo = mid
                    else:
                        hi = mid
                other = box[:j] + ((lo + 1, b),) + box[j + 1 :]
                if solve(other, k - u) is not None:
                    return (u, j, lo)

    def decode(box, k):
        v = solve(box, k)
        assert v is not None
        if not v:
            return [box]
        u, j, c = v
        t = box.index(sorted(box)[j])
        a, b = box[t]
        return decode(box[:t] + ((a, c),) + box[t + 1 :], u) + decode(
            box[:t] + ((c + 1, b),) + box[t + 1 :], k - u
        )

    result = decode(((0, m),) * 3, 9)
    branch.cache_clear()
    return result


def verify(m, boxes):
    bills = [price(m, box) for box in boxes]
    assert len(boxes) <= 9 and max(bills) <= 3 * m * m
    assert all(len(box) == 3 and all(0 <= a <= b <= m for a, b in box) for box in boxes)
    assert sum(map(volume, boxes)) == (m + 1) ** 3
    for A, B in combinations(boxes, 2):
        assert any(b < c or d < a for (a, b), (c, d) in zip(A, B, strict=True))
    assert any(all(b >= 1 and a < m for a, b in box) for box in boxes)
    return bills


def requests(g):
    """Insist on EVERY triangle of each range polygon, with no box restriction."""
    y = [(a - b, b, -a) for (a, b), *_ in cells(g)]
    costs = {}
    for p in product(range(g + 1), repeat=3):
        if g <= sum(p) <= 2 * g:
            t = sum(
                1 << j
                for j, z in enumerate(y)
                if all(-3 * p[a] < z[a] < 3 * (g - p[a]) for a in range(3))
            )
            assert t.bit_count() == price(g, [(i, i) for i in p])
            costs[t] = p
    return costs


def cover(g):
    """Exact four-panel search with the first empty panel representing all empties."""
    used = Counter()
    cap = 3 * g * g
    costs = requests(g)

    def branch(panels, remaining, level):
        used[level] += 1
        pending = []
        best = None
        for t in remaining:
            if any(not t & ~v for v in panels):
                continue
            candidates = [
                (i, (t | v).bit_count())
                for i, v in enumerate(panels)
                if (i == 0 or v or panels[i - 1]) and (t | v).bit_count() <= cap
            ]
            if not candidates:
                return
            pending.append(t)
            metric = (
                len(candidates),
                -min(q for i, q in candidates),
                -sum(q for i, q in candidates),
            )
            if best is None or metric < best:
                best, choice, slots = metric, t, candidates
        if not pending:
            return panels
        for i, _ in sorted(slots, key=lambda x: x[1] - panels[x[0]].bit_count()):
            out = branch(
                panels[:i] + (choice | panels[i],) + panels[i + 1 :], pending, level + 1
            )
            if out:
                return out

    ts = sorted(
        costs, key=lambda t: sum(abs(g - 2 * x) for x in costs[t]), reverse=True
    )
    found = branch((0,) * 4, ts, 0)
    if found:
        assert max(t.bit_count() for t in found) <= cap and all(
            any(not t & ~p for p in found) for t in ts
        )
    return {
        "g": g,
        "requests": len(ts),
        "nodes": sum(used.values()),
        "depth": sorted(used.items()),
        "menus": found,
    }


def run(times, inputs):
    small = []
    for m in range(2, 41):
        parts = certificate(m)
        small.append([m, parts, verify(m, parts)])
    thresholds = [[m, *threshold(m)] for m in range(41, 553)]
    unit = [cut_cost(*v) for v in shapes(100, 45, 64)]
    assert unit == [29855, 29832] and (30000 - max(unit)) * 552 >= 8 * 10000
    restrict = [cover(g) for g in (2, 3, 4)]
    assert [bool(a["menus"]) for a in restrict] == [True, True, False]
    return {"range": small, "crossings": thresholds, "unit": unit, "four": restrict}
