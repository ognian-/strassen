"""Demand separation, packing, and irreversible first colorings."""

from functools import cache
from itertools import combinations

from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.choicescalendars import color_masks, graphs


def bits(m):
    while m:
        i = m & -m
        yield i
        m -= i


def panels(rows, full):
    offer = sorted(
        {q & full for q in rows if q & full}, key=lambda q: (-q.bit_count(), q)
    )
    useful = []
    for q in offer:
        if all(q & u != q for u in useful):
            useful.append(q)
    return useful


def actions(rows, full):
    opts = {b: [x for x in rows if b & x] for b in bits(full)}
    return dict(sorted(opts.items(), key=lambda z: len(z[1])))


def cheapest(rows, full):
    """Prune by containment only before deciding the paid first list."""
    rows = panels(rows, full)
    opts = actions(rows, full)

    @cache
    def cost(d):
        if not d:
            return ()
        b = next(b for b in opts if b & d)
        return min(((x,) + cost(d & ~x) for x in opts[b]), key=len)

    return cost


def packing(rows, full):
    # Duplicate incidence columns need at most one representative.
    cols = {}
    for b in bits(full):
        key = sum(1 << j for j, x in enumerate(rows) if x & b)
        cols.setdefault(key, b)
    universe = sum(cols.values())
    conflicts = {
        b: universe & ~sum(c for r, c in cols.items() if r & q) for q, b in cols.items()
    }

    @cache
    def seek(d):
        if not d:
            return ()
        b = min(bits(d), key=lambda q: (d & conflicts[q]).bit_count())
        a = (b,) + seek(d & conflicts[b])
        if len(a) >= d.bit_count() - 1:
            return a
        return max(a, seek(d ^ b), key=len)

    return seek(universe)


def late(rows, first, full):
    """Minimize the total paid list subject to attaining the first price."""
    rows = panels(rows, full)
    opts = actions(rows, first)
    cost = cheapest(rows, full)

    @cache
    def extend(d):
        if not (first & d):
            return (), cost(d)
        i = next(b for b in opts if b & d)

        def choices():
            for x in opts[i]:
                a, b = extend(d & ~x)
                yield (x,) + a, b

        return min(choices(), key=lambda p: (len(p[0]), len(p[1])))

    return extend(full)


def color_case(P):
    parts = [color_masks(P, v) for v in range(14)]
    bills = []
    for rows, r in parts:
        F = sum(r)
        b = cheapest(rows.values(), F)(F)
        p = packing(panels(rows.values(), F), F)
        a, c = late(rows.values(), r[0], F)
        assert len(a) == len(cheapest(rows.values(), r[0])(r[0]))
        assert len(p) <= len(b) <= len(a) + len(c)
        bills.append([b, p, a, c])
    probes = []
    for i, j in combinations(range(14), 2):
        if j < 3 or (i, j) in P:
            continue
        mandatory = []
        for v, (rows, r) in enumerate(parts):
            if v in (i, j):
                continue
            F = sum(r)
            keep = [x for c, x in rows.items() if c[i] != c[j]]
            private = F
            for z in keep:
                private &= ~z
            if private:
                mandatory.append([v, 0, private])
                break
            pay = cheapest(keep, F)(F)
            if len(pay) > len(bills[v][0]):
                mandatory.append([v, len(pay), 0])
                break
        probes.append([i, j, *mandatory])
    return {
        "bills": bills,
        "proper": [
            subpopulation(panels(rows.values(), sum(r)), sum(r)) for rows, r in parts
        ],
        "inequalities": probes,
        "sums": [sum(len(b[k]) for b in bills) for k in range(4)],
    }


def simplification(rows, full):
    """Eliminate closed neighborhoods contained in one legal answer."""
    rest = full
    removed = []
    while rest:
        for i in bits(rest):
            local = [x & rest for x in rows if x & i]
            union = 0
            for z in local:
                union |= z
            if union in local:
                removed.append(i)
                rest ^= i
                break
        else:
            break
    return rest, removed


def subpopulation(rows, full):
    rest, order = simplification(rows, full)
    classes = {}
    for i in bits(rest):
        m = sum(1 << j for j, t in enumerate(rows) if t & i)
        classes.setdefault(m, i)
    triple = next(
        (
            [classes[i], classes[j], classes[k]]
            for i, j, k in combinations(classes, 3)
            if i & j and j & k and i & k and not i & j & k
        ),
        [],
    )
    assert bool(rest) == bool(triple)
    return [rest, len(classes), triple, order]


def scan(series):
    pairs = series["timing"]["sets"]
    full = (1 << 64) - 1
    val = []
    for cut in sorted({v for _, v in pairs}):
        rows = panels(list(bits(full)) + [x for x, v in pairs if v >= cut], full)
        val.append([cut, *subpopulation(rows, full)])
    return val


def run(times=None, inputs=None):
    return normalized(
        {
            "colors": [color_case(P) for P in graphs()],
            "stock": [scan(s) for s in past(57, "outwalk")],
        }
    )
