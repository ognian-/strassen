"""Linear rank certificates on a catalogue of realizable Jones tuples."""

from string import ascii_lowercase
from heapq import heapify, heappop, heappush
from ..seventeen import schedules as j


def rows():
    rows = sorted(set(j.trade(j.TOGGLES, 0)) | set(j.trade(j.TOGGLES, 1)))
    by_mask = {}
    for q in rows:
        mask = sum(1 << i for i, x in enumerate(j.p.constraints(q)) if x)
        by_mask[mask] = q
    if len(by_mask) != 8193:
        raise ArithmeticError("trade")
    for mask, q in list(by_mask.items()):
        if not mask & 16:
            continue
        # The small branch admits two more statuses for Q5 and Q11.
        d = dict(zip(ascii_lowercase, q))
        if mask & 8:
            v = dict(d, e=0, o=1)
            by_mask[mask ^ 16] = tuple(v.values())
        if not d["u"]:
            d["u"] = 2
        d["c"] += 2**20
        by_mask[mask | 1024] = tuple(d.values())
    if set(by_mask) != {f for f in range(16384) if f & 1048}:
        raise ArithmeticError("patterns")
    return by_mask


def vector(f, costs):
    # For each T=F union U subtract the component of its last label.
    by = {}
    for u, c in costs.items():
        t = f | u
        if t == u:
            continue
        a = by.setdefault(t, [0] * 14)
        for i in j.indices(u):
            a[i] += c
    return {
        t * 16 + i: a[i] - a[t.bit_length() - 1]
        for t, a in by.items()
        for i in j.indices(t)
        if a[i] != a[t.bit_length() - 1]
    }


def certify(table):
    p = 1000000007
    pivots = {}
    for f, row in sorted(table.items(), reverse=True):
        keys = list(row)
        heapify(keys)
        while row:
            k = heappop(keys)
            if k not in row:
                continue
            if k not in pivots:
                h = pow(row[k], -1, p)
                pivots[k] = {i: v * h % p for i, v in row.items()}
                break
            c = row[k]
            for i, v in pivots[k].items():
                r = (row.get(i, 0) - c * v) % p
                if r:
                    if i not in row:
                        heappush(keys, i)
                    row[i] = r
                else:
                    row.pop(i, None)
    return len(pivots)


def run(times, inputs):
    panel = rows()
    g, roots, _ = j.p.graph()
    cal = j.calibration()
    tables = {k: {} for k in ["nodes", "width", "calibrated"]}
    for start in range(0, len(panel), 128):
        masks = list(panel)[start : start + 128]
        qs = [panel[f] for f in masks]
        flags, w, width = j.t.compile_batch(g, roots, qs)
        if j.failures(flags, len(qs)) != masks:
            raise ArithmeticError("tuple")
        cost, _ = j.e.charge(g, [dict(zip(ascii_lowercase, q)) for q in qs], cal)
        groups = j.grouped(w)
        for f, x, y in zip(masks, width, cost):
            for mode, z in zip(tables, (None, x, y)):
                tables[mode][f] = vector(
                    f,
                    {
                        u: len(ids) if z is None else sum(z[i] for i in ids)
                        for u, ids in groups.items()
                    },
                )
    return dict(count=len(panel), ranks={k: certify(t) for k, t in tables.items()})
