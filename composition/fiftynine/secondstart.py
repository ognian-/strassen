"""Resolve survivors of the two-origin and open deletion tests."""

from ..fiftyseven.rightsets import read
from . import shiftcaps as s


def restart(w, t, cap):
    G = s.network(*s.split(w), cap)
    origin = G[t][0]
    inv = tuple(origin.index(i) for i in range(16))
    data = {}
    counts = {(0, 0): 1}
    rows = s.atlas()[0]
    for v, (P, arcs) in G.items():
        if (v[0] - t[0]) * (v[1] - t[1]) < 0:
            continue
        Q = tuple(inv[i] for i in P)
        if s.price(Q) > cap:
            continue
        choices = [
            (u, a, rows.get(r, 0), rows.get(s.mask(Q, a), 0))
            for u, a, r in arcs
            if u in data
        ]
        if choices or sum(v) == 0:
            data[v] = choices
            if choices:
                counts[v] = sum(counts[u] for u, *_ in choices)
    final = next(reversed(G))
    # Work backwards from the same common endpoint, removing vertices at
    # which the two height budgets can only be met separately.
    bound = {final: (0, 0, 0, 0)}
    for v in reversed(data):
        if v not in bound:
            continue
        a, b, c, d = bound[v]
        for u, _, r, q in data[v]:
            x, y, z, j = bound.get(u, (0, 0, 0, 0))
            bound[u] = max(x, a + bool(r)), max(y, b + bool(q)), z | c | r, j | d | q
    reached = {(0, 0): {(0, 0): ()}}
    total = 0
    for v, arcs in data.items():
        if not sum(v) or v not in bound:
            continue
        terms = {}
        h, k, f, g = bound[v]
        for u, a, r, q in arcs:
            for (A, B), prefix in reached[u].items():
                R, Q = A | r, B | q
                if (
                    min(
                        R.bit_count() + h,
                        Q.bit_count() + k,
                        (R | f).bit_count(),
                        (Q | g).bit_count(),
                    )
                    >= 30
                ):
                    terms.setdefault((R, Q), prefix + (a,))
        reached[v] = terms
        total += len(terms)
        if total > 120000:
            return [list(t), counts[final], total, "ceiling"]
    best = 0
    for (R, Q), prefix in reached[final].items():
        j = min(s.rank(R), s.rank(Q))
        best = max(j, best)
        if j == 30:
            d = sum(t)
            assert s.positions(prefix)[d] == origin
            w2 = prefix[d:] + prefix[:d]
            return [
                list(t),
                counts[final],
                total,
                j,
                list(prefix),
                s.checked(prefix, cap),
                s.checked(w2, cap),
            ]
    return [list(t), counts[final], total, best]


def reduced(w):
    A, B = s.split(w)
    seen = set()
    remaining = []
    for i in range(len(w)):
        a = tuple(x for j, x in enumerate(A) if i != j)
        b = tuple(x for j, x in enumerate(B, len(A)) if i != j)
        if (a, b) in seen:
            continue
        seen.add((a, b))
        if s.merge(a, b, 10, "Z", max_nodes=2400)[1] != "ceiling":
            continue
        d = s.merge(a, b, 10, "Z", max_nodes=150000)
        remaining.append([i, *d, s.checked(d[-1], 10) if d[-1] else None])
    assert len(remaining) == 4
    return remaining


def run(times, inputs):
    u = next(r["source"] for r in read("resets", 58) if r["peak"] == 13)
    results = [restart(u, t, 13) for t in ((2, 0), (15, 24))]
    assert [r[1] for r in results] == [1932702822, 155951449]
    return {
        "origins": results,
        "open": reduced(read("shallow", 57)["open_upper"]["10"]["word"]),
    }
