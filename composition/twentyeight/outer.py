"""Two maximizing subsets and all additions of a missing direction to a peer."""

from ..twentyseven.matrix import instances
from ..twentyseven.outer import valid
from .common import XXVI, batch, get


def second(vs, adj, best):
    n = len(vs)
    # First seek an exchange on the same cardinality layer.
    side = [i for i, x in vs]
    for i in range(n):
        for j in range(n):
            if (best >> i & 1) and not (best >> j & 1):
                group = best ^ (1 << i) ^ (1 << j)
                if valid(side, adj, group):
                    return group

    def find(kept, rest):
        if kept.bit_count() == best.bit_count():
            return kept if kept != best else None
        while (kept | rest).bit_count() >= best.bit_count():
            x = rest & -rest
            rest -= x
            if valid(side, adj, kept | x):
                t = find(kept | x, rest)
                if t is not None:
                    return t

    return find(0, (1 << n) - 1)


def tasks():
    labels = {(r[0], r[1]): r[4:6] for r in get("retained", XXVI)["records"]}
    for k, m, base, old, vs, adj in instances():
        if len(vs) == 7:
            continue
        count, chosen = labels[k, m]
        choices = [chosen]
        if count > 1:
            t = second(vs, adj, chosen)
            assert t and t != chosen
            choices.append(t)
        moves = sorted(
            {
                (mask, leg, x ^ y)
                for mask in choices
                for j, (leg, x) in enumerate(vs)
                if not mask >> j & 1
                for d, y in vs
                if leg == d and y != x
            }
        )
        assert set(old) <= set(moves)
        yield k, m, base, vs, adj, choices, moves


def run(times, inputs):
    data = list(tasks())
    prior = {
        (k, m): {tuple(t[:3]): t[3] for t in rows} for k, m, rows in get("matrix")[31:]
    }
    jobs = [
        (k, [m, *base[3:], len(moves), *(x for t in moves for x in t)])
        for k, m, base, vs, adj, c, moves in data
    ]
    raw = batch("outer", jobs, times, 5)
    it = {k: iter(g) for k, g in raw.items()}
    out = []
    assert len(data) == 664
    for k, m, base, vs, adj, c, moves in data:
        rows = []
        for t in moves:
            r = next(it[k])
            assert r[:4] == [m, *t]
            mask, leg, x, ok, total, fresh, *v = r[1:]
            if t in prior[k, m]:
                assert prior[k, m][t] == ok
            n = len(vs)
            a = adj + [0]
            for i, h, j in zip(*[iter(v)] * 3, strict=True):
                a[i] |= 1 << n
                a[n] |= 1 << i
            assert valid([q for q, w in vs] + [leg], a, mask | 1 << n) == ok
            rows.append(r[1:])
        out.append([k, m, c, rows])
    return out
