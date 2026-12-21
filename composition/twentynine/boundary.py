"""Recompose every ordered pair and force a six-wire intermediate boundary."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product

from ..twentyeight import compiler as c


def boundary(x, y):
    units = sorted(c.units, reverse=True)
    inv = list(units)
    for i, j, s in (x, y):
        inv[j] = tuple(a - s * b for a, b in zip(inv[j], inv[i]))
    for row in units:
        z = c.shear(y, c.shear(x, row))
        assert tuple(sum(a * b for a, b in zip(z, t)) for t in zip(*inv)) == row
    return tuple(sorted(c.p.orient(v) for v in inv)), inv == units


@cache
def schedule(have, need, cap):
    start = set(have)
    want = set(need) - start
    if len(want) > cap:
        return None

    def close(start, extra):
        v = set(start)
        seq = []
        while True:
            opts = sorted(
                (r, u, w, s)
                for u, w in combinations_with_replacement(sorted(v), 2)
                for s in (1, -1)
                if u != w or s == 1
                if (r := c.combine(u, w, s)) in (want | extra) - v
            )
            if not opts:
                return seq, v
            r, u, w, s = opts[0]
            seq.append([r, u, w, s])
            v.add(r)

    direct, all0 = close(start, set())
    if all0 >= want:
        return direct
    if len(want) == cap:
        return None
    assert len(want) + 1 == cap
    for u, w in combinations_with_replacement(sorted(all0), 2):
        for s in (-1, 1):
            if s == -1 and u == w:
                continue
            v = c.combine(u, w, s)
            if v in all0:
                continue
            plan, done = close(start, {v})
            if done >= want:
                return plan
    return None


def analyze(rows, inv, b):
    # At most one extra operation on either side because the old joint
    # target count is already at least b-1.
    U = tuple(sorted(c.units))
    first = set(inv) - c.units
    other = set(rows) - set(inv)
    if len(first) + len(other) > b + 1:
        return [None, None]

    def trial(carry):
        keep = tuple(sorted(set(inv) | ({carry} if carry else set())))
        low1 = len(set(keep) - c.units)
        low2 = len(set(rows) - set(keep))
        if low1 + low2 > b:
            return
        a = schedule(U, keep, b - low2)
        if a is None:
            return
        z = schedule(keep, rows, b - len(a))
        if z is None:
            return
        assert len(a) + len(z) == b
        return [carry, a, z]

    zero = trial(None)
    if zero:
        return [zero, zero]
    # An unlisted carry made before the boundary can be produced from
    # the six inputs and the already available inverse rows.
    options = other | c.units
    if len(first) + len(other) < b:
        v = c.units | first
        options = options | {
            c.combine(a, d, s)
            for a, d in combinations_with_replacement(v, 2)
            for s in [1, -1]
            if a != d or s == 1
        }
    return [
        None,
        next((q for u in sorted(options - set(inv)) if (q := trial(u))), None),
    ]


def run(times, inputs):
    panel = c.get("compiler", c.XXV)
    lib = list(c.blocks())
    groups = Counter()
    for pos, *_ in c.get("order", c.XXVI):
        row = panel["records"][pos]
        base, slots = c.make(lib, row)
        ids = list(c.p.indices(row[0]))
        rows = tuple(
            sorted({c.p.orient(tuple(w[i] for i in ids)) for w in slots.values()})
        )
        s = next(i for i, t in enumerate(base["ops"]) if t[0] == "*")
        groups[rows, row[7] - s - len(slots) + 6] += 1
    cuts = Counter(boundary(x, y) for x, y in product(c.steps, repeat=2))
    hist = Counter()
    examples = {}
    successes = []
    for (rows, b), count in sorted(groups.items()):
        for (inv, identity), mult in sorted(cuts.items()):
            value, extra = c.reach(
                tuple(sorted(set(rows) - c.units)), tuple(sorted(set(inv) - c.units)), b
            )
            if value != b:
                continue
            if identity:
                hist["identity"] += count * mult
                continue
            a, q = analyze(rows, inv, b)
            tag = "direct" if a else "one" if q else "fail"
            hist[tag] += count * mult
            examples.setdefault(tag, [rows, inv, b, q])
            if q:
                successes.append([rows, inv, b, count * mult, q])
    assert sum(hist.values()) == 611712
    return dict(hist=hist, examples=examples, winners=successes)
