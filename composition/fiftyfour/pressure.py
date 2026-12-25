"""Time cuts, split capacities and certificates for whole reservations."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product

from ..fiftythree.relays import oracle
from .common import old


def sweep(trace):
    ends = sorted({x for l, r, _ in trace for x in (l, r)})
    return tuple(
        tuple((ends.index(l), ends.index(r)) for l, r, t in trace if t == x)
        for x in (0, 1)
    ), len(ends) - 1


def loads(F, m):
    return tuple(sum(l <= i < r for l, r in F) for i in range(m))


@cache
def envelope(F, k, m):
    """Minimal window requirements (cut, cap), before imposing lower bounds."""
    need = {}
    for mask in range(1, 1 << (m + 1)):
        inside = lambda t, mask=mask: mask >> t & 1
        enter = tuple(i for i in range(m) if not inside(i) and inside(i + 1))
        cap = k * sum(inside(i) and not inside(i + 1) for i in range(m))
        cap += sum(inside(r) and not inside(l) for l, r in F)
        if enter and cap < k * len(enter):
            need[enter] = min(need.get(enter, (cap, mask)), (cap, mask))
    return sorted(need.items())


def passes(F, k, d):
    return all(sum(d[t] for t in E) <= q for E, (q, _) in envelope(F, k, len(d)))


def demands(F, k, m):
    X = loads(F, m)
    return [min(k, x) for x in X]


def split(trace, a, b, c):
    (A, B), m = sweep(trace)
    X, Y = loads(A, m), loads(B, m)
    data = [range(max(0, x - a), c - max(0, y - b) + 1) for x, y in zip(X, Y)]
    if not all(data):
        return None, 0
    extremal = [passes(F, k, demands(F, k, m)) for F, k in ((A, a), (B, b))]
    if any(extremal):
        t = 0 if extremal[0] else -1
        data = [(w[t],) for w in data]
    tries = 0
    for z in product(*data):
        tries += 1
        if passes(A, a, [max(0, x - v) for x, v in zip(X, z)]) and passes(
            B, b, [max(0, y - c + v) for y, v in zip(Y, z)]
        ):
            return z, tries
    return False, tries


def run(times, inputs):
    hist = []
    first = {}
    for dates, n in ((3, 6), (4, 4)):
        slots = [
            (l, r, t)
            for l in range(dates)
            for r in range(l + 1, dates + 1)
            for t in (0, 1)
        ]
        tally = Counter()
        for F in combinations_with_replacement(slots, n):
            peak, test = oracle(F)
            (A, B), m = sweep(F)
            for a, b, c in ((1, 1, 1), (0, 1, 2), (1, 2, 1), (1, 1, 2), (2, 2, 1)):
                if peak > a + b + c:
                    continue
                z, k = split(F, a, b, c)
                ans = test(a, b, c - 1)
                assert bool(z) == (ans is not None)
                H = sum(passes(J, x, demands(J, x, m)) for J, x in ((A, a), (B, b)))
                tally[
                    H, ("slice" if z is None else "fixed" if z else "obstruction")
                ] += 1
                if k > 1 and bool(z) not in first:
                    first[bool(z)] = [F, a, b, c, z, k]
        hist.append([dates, n, sorted(tally.items())])
        envelope.cache_clear()
    F = old("relays")["stagger"][0]
    (A, B), m = sweep(F)
    assert split(F, 1, 1, 1)[0] is False and split(F, 0, 1, 2)[0]
    return {
        "complete": hist,
        "trials": sorted(first.items()),
        "six": [F, loads(A, m), loads(B, m), envelope(A, 1, m), envelope(B, 1, m)],
    }
