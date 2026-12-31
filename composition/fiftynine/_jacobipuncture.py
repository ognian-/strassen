"""Charge every puncture, retaining all original coloring choices."""

from itertools import combinations

from ..fiftyeight.choicescover import (
    bits,
    cheapest,
    color_masks,
    graphs,
    panels,
    past,
    simplification,
    subpopulation,
)
from ..fiftyfive.splitcores import OLD, colors


def profile(P):
    parts = [color_masks(P, v) for v in range(14)]
    bills = [len(cheapest(rows.values(), sum(r))(sum(r))) for rows, r in parts]
    triples = [
        subpopulation(panels(rows.values(), sum(r)), sum(r))[2] for rows, r in parts
    ]
    cert = []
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
            elif len(pay := cheapest(keep, F)(F)) > bills[v]:
                mandatory.append([v, len(pay), 0])
        assert mandatory
        cert.append([i, j, mandatory])

    def optimize(orphan):
        watch = [
            sum(1 << v for v, fee, k in row if k or not orphan) for i, j, row in cert
        ]
        missing = [[i, j] for (i, j, row), u in zip(cert, watch, strict=True) if not u]
        if missing:
            return {"missing": missing}
        minimals = sorted(
            {w for w in watch if not any(w != v and w & v == v for v in watch)}
        )
        feasible = []
        for m in range(1 << 14):
            if all(m & x for x in minimals):
                feasible.append(
                    (m.bit_count(), sum(bills[i] for i in range(14) if m >> i & 1), m)
                )
        ans = {}
        for label, j in [("count", 0), ("price", 1)]:
            k = min(v[j] for v in feasible)
            where = [r for r in feasible if r[j] == k]
            ans[label] = [k, len(where), min(where)[2]]
        return {"cuts": minimals, "total": len(feasible), "best": ans}

    return {
        "bills": bills,
        "triples": triples,
        "forcing": cert,
        "all": optimize(False),
        "orphan": optimize(True),
    }


def spindle(P):
    """Replace the missing edge by a paid ambiguity with one edge deleted."""
    x, t = next(e for e in P if min(e) >= 3)
    y, a, b, c, d, v = range(14, 20)
    core = (
        (x, a),
        (x, b),
        (a, b),
        (y, c),
        (y, d),
        (c, d),
        (v, a),
        (v, b),
        (v, c),
        (v, d),
    )
    # With all paid edges in the splice the outside forces x=y. The
    # closing edge (t,y) is legal exactly when the selected terminals agree.
    for i, Q in enumerate((OLD, *((e,) for e in OLD))):
        assert not next(colors(14, P + Q), None)
    base = tuple(e for e in P if e != (x, t))
    assert next(colors(14, base + OLD), None)
    assert all(z[x] == z[t] for z in colors(14, base + OLD))
    assert all(len(set(z[:3])) == 1 and z[x] != z[t] for z in colors(14, P))
    short = tuple((u, w) for u, w in core if v not in (u, w))
    names = [x, y, a, b, c, d, v]

    def local(edges):
        return tuple((names.index(u), names.index(w)) for u, w in edges)

    assert not next(colors(7, local(core + ((x, y),))), None)
    assert all(
        next(colors(7, local(tuple(e for e in core if e != r) + ((x, y),))), None)
        for r in core
    )
    offers = []
    for z in colors(6, local(short + ((x, y),)), start=(0, 1)):
        mask = 0
        for split in range(1, 15):
            sides = [
                {z[j + 2] for j in range(4) if (split >> j & 1) == k} for k in (0, 1)
            ]
            if max(map(len, sides)) <= 2:
                mask |= 1 << (split - 1)
        offers.append(mask)
    assert len(set(offers)) == 4
    # All four completion groups can be served by the same triangle assignment.
    full = (1 << 56) - 1
    rows = [sum(m << (14 * i) for i in range(4)) for m in offers]
    rest, _removed = simplification(rows, full)
    cols = {sum(1 << j for j, z in enumerate(rows) if z & k) for k in bits(full)}
    assert rest == full and all(
        a & b & c or not (a & b and b & c and c & a)
        for a, b, c in combinations(cols, 3)
    )
    return {
        "join": [x, t, y],
        "core": core,
        "offer": offers,
        "distinct": sorted(cols),
        "optimum": len(cheapest(rows, full)(full)),
    }


def punctures():
    A = [profile(P) for P in graphs()]
    assert [sum(map(bool, P["triples"])) for P in A] == [9, 8, 10]
    # The archived stock at the exceptional date supplies the opposite control.
    original = past(58, "choicescover")["stock"]
    exceptions = [r[:4] for rows in original for r in rows if r[3]]
    assert len(exceptions) == 1 and exceptions[0][0] == 43
    return {"profiles": A, "stock": exceptions, "extension": spindle(graphs()[0])}
