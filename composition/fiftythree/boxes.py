"""Deadline antichains, tied read assignments and tight physical scratch bills."""

from ..fortyeight.displacement import solve
from ._expiry import (
    WINDOWS,
    actual,
    families,
    interval,
    layout,
    physical,
    schedule,
    slot_groups,
)
from .common import old


def special():
    pos = layout(0, 3, 67)
    pos[64], pos[65] = pos[65], pos[64]
    return pos


def proof(w, r):
    forced, L = families(w, r)
    G, H, n, named = slot_groups(L, forced)
    dirty = 16 - max(q.bit_count() for q in G)
    rows = []
    for a, b, g, p in L:
        pos = layout(w, r, p)
        changed = [[i, j] for i, j in enumerate(pos) if i != j]
        new = actual(pos)
        if p:
            assert new[5][0] == p + 1
        rows.append([changed, new])
    witnesses = []
    for q in G:
        j = next(
            j
            for j, (a, b, g, p) in enumerate(L)
            if (q & interval(a, b)).bit_count() <= g
        )
        order, paid = schedule(rows[j][1], forced, q)
        assert len(paid) == forced + 2 * (16 - q.bit_count())
        witnesses.append((q, j, order, paid))
    repairs = []
    for k in sorted(H, key=lambda m: (m.bit_count(), m)):
        repairs.append(
            [
                k,
                [
                    next(i for i, q in enumerate(G) if k & ~q == 1 << j)
                    for j in range(16)
                    if k >> j & 1
                ],
            ]
        )

    # An early leading return avoids holding the mandatory miss together
    # with a later group. The first maximal-tie construction need not do so.
    if r == 3 and w != 2:
        pos = special()
        rows.append([[[i, j] for i, j in enumerate(pos) if i != j], actual(pos)])
    _, _, _, peak, pool = physical()
    bills = []
    for c in (2, 3):
        target = 16 * (2 * dirty + forced) - (c - 1) * (2 * (dirty > 0) + forced)
        values = [solve(new, pool, peak + c - 2) for delta, new in rows]
        m, j = min((v[0], j) for j, v in enumerate(values))
        assert m == target
        bills.append([c, m, j, values[j][1], [v[0] for v in values]])
    return {
        "range": WINDOWS[w],
        "radius": r,
        "forced": forced,
        "intervals": L,
        "slots": n,
        "named": named,
        "layouts": rows,
        "maximal": witnesses,
        "minimal": repairs,
        "bills": bills,
    }


def run(times, inputs):
    result = [[proof(w, r) for r in range(8)] for w in range(3)]
    for j, z in enumerate(old("boxes")):
        q = result[0][j]
        assert bool(z["forced"]) == q["forced"]
        if not z["first"]:
            assert not q["minimal"]
        else:
            assert len(z["first"]) == q["minimal"][0][0].bit_count()
            assert sum(1 << k for i, k in z["first"]) in [m for m, t in q["minimal"]]
    return result
