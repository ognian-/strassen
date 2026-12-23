"""Joint fourth-edit floors and physical openings. No dependence on compiler-generated estimates."""

from functools import cache
from itertools import combinations

from ..fortyfour.compiler import alternatives, c
from ..thirtyfour.compiler import model
from .common import get


def plan(edits):
    t = next(iter(c.schedules()))[2]
    for e in edits:
        t = next(u for a, u in alternatives(t) if a == e)
    return t


def physical(plan, order, capacity):
    ops, full, _, users = model(plan, 0)
    c.replay(plan, order)
    left = full
    previous = {0: (0, [])}
    bill = 0
    for i in [*order, 0]:
        live = [b for b, h in users.items() if not b & left and h & (left | 1)]
        assert len(live) <= 17
        demand = max(0, len(live) - capacity)
        bill += demand
        candidates = [b for b in live if not b & ops.get(i, 0)]
        options = [sum(p) for p in combinations(candidates, demand)]
        # Every absent value at a full cut must avoid the next operands.
        nxt = {}
        for mask in options:
            score, path = min(
                (s + (mask & ~prev).bit_count(), p) for prev, (s, p) in previous.items()
            )
            nxt[mask] = (score, path + [mask])
        previous = nxt
        if i:
            assert left >> i & 1 and not left & ops[i]
            left ^= 1 << i
    assert left == 0
    openings, masks = previous[0]
    assert sum(m.bit_count() for m in masks) == bill
    assert sum((m & ~p).bit_count() for m, p in zip(masks, [0] + masks)) == openings
    return [bill, openings, masks]


def graph(program):
    ops, full, _, users = model(program, 0)

    @cache
    def live(m):
        return {
            b.bit_length() - 1: (u & (m | 1)).bit_count()
            for b, u in users.items()
            if not b & m and u & (m | 1)
        }

    @cache
    def edges(m):
        return [
            (i, m ^ 1 << i)
            for i, a in ops.items()
            if m >> i & 1 and not a & m and len(live(m ^ 1 << i)) <= 17
        ]

    @cache
    def value(m):
        p = len(live(m))
        a, b = max(0, p - 14), max(0, p - 15)
        if not m:
            return (a, b, a + b)
        costs = [value(y) for _, y in edges(m)]
        return tuple(
            min(999, d + min((v[j] for v in costs), default=999))
            for j, d in enumerate((a, b, a + b))
        )

    return full, live, edges, value


def route(G):
    m, _, edges, value = G
    out = []
    while m:
        i, m = min(edges(m), key=lambda t: (value(t[1])[2], t[0]))
        out.append(i)
    return out


def run(times, inputs):
    z = get("third")

    def gates(i):
        return {j for e in z["cases"][i][1:] for j in e[:2]}

    cost, j = min(
        (r[-1][3], int(k))
        for k, (_, _, r) in z["records"].items()
        if r and not gates(7) & gates(int(k))
    )
    parents = [7, j]
    rows = []
    seen = set()
    for i in parents:
        edits = z["cases"][i][1:]
        t = plan(edits)
        for e, u in alternatives(t):
            key = tuple(map(tuple, u["ops"]))
            if key in seen:
                continue
            seen.add(key)
            G = graph(u)
            dist = G[-1](G[0])
            rows.append([i, e, dist, G[-1].cache_info().currsize])
    best = min([t for t in rows if t[1]], key=lambda t: t[2][-1])
    i, e, vals, _ = best
    prog = plan(z["cases"][i][1:] + [e])
    seq = route(graph(prog))
    bills = [physical(prog, seq, k) for k in (14, 15)]
    assert sum(t[0] for t in bills) == vals[-1]
    return dict(
        parents=parents,
        control=cost,
        rows=rows,
        best=best,
        order=seq,
        bills=bills,
        program=prog,
    )
