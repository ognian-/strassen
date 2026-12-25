"""Two-product batches. Charge 2, 1, 2 product slots on three successive cuts."""

from functools import cache
from itertools import product

from ._loads import INC, MASK, skyline, table, union

LOCAL = -1
IDLE = -2


@cache
def exposed(a, p):
    x = {INC[p]}
    for m in set(a):
        x.update({z | m for z in x})
    return sorted(x)


@cache
def triples(a, p, events):
    """Lower counts with arbitrary delayed products before the batch."""
    found = {}
    for x in exposed(a, p):
        pending = [t for t in a if t & ~x]
        initial = union(pending)
        first = (x & (initial | INC[7 - p])).bit_count()
        # A local product already contained in x acts as an idle step in
        # this lower bound. Keeping the idle option is always safe.
        for term in set(pending) | {0} if LOCAL in events else (0,):
            y, q, rest = x, p, initial
            cuts = [first]
            for event in events:
                if event >= 0:
                    y |= MASK[event]
                    q |= 1 << event
                elif event == LOCAL and term:
                    y |= term
                    waiting = pending.copy()
                    waiting.remove(term)
                    rest = union(waiting)
                cuts.append((y & (rest | INC[7 - q])).bit_count())
            found[tuple(cuts)] = ()
    return sorted(skyline(found))


def peak(*families):
    # Subtract a common product slot from the whole problem.
    return min(
        max(
            sum(t) + weight
            for t, weight in zip(zip(*chosen, strict=True), (1, 0, 1), strict=True)
        )
        for chosen in product(*families)
    )


def increments(a, b):
    f, g = table(a)[0], table(b)[0]
    single = {}
    for p, q, c in product(range(8), range(8), range(3)):
        if (p | q) >> c & 1:
            continue
        single[p, q, c] = min(
            peak(triples(a, p, x), triples(b, q, y))
            for u, v in ((LOCAL, IDLE), (IDLE, LOCAL))
            for x, y in [((u, c), (v, c)), ((c, u), (c, v))]
        )
    checks = []
    for side, (l, r) in enumerate(((a, b), (b, a))):
        sizes = table(r)[0]

        def one(p, q, c, side=side):
            return single[q, p, c] if side else single[p, q, c]

        # Distinct adjacent mixed calls. One endpoint sees both.
        for c, d in product(range(3), repeat=2):
            if c == d:
                continue
            for p, q, t in product(range(8), repeat=3):
                if (p | q) >> c & 1 or (p | t) >> d & 1:
                    continue
                actual = peak(
                    triples(l, p, (c, d)),
                    triples(r, q, (c, IDLE)),
                    triples(r, t, (IDLE, d)),
                )
                forward = max(
                    one(p, q, c) + sizes[t], one(p | 1 << c, t, d) + sizes[q | 1 << c]
                )
                reverse = max(
                    one(p, t, d) + sizes[q], one(p | 1 << d, q, c) + sizes[t | 1 << d]
                )
                assert min(forward, reverse) <= actual
                checks.append([side, c, d, p, q, t, actual, forward, reverse])
    assert len(single) == 48 and len(checks) == 384
    assert all(
        v >= 1 + max(f[p] + g[q], f[p | 1 << c] + g[q | 1 << c])
        for (p, q, c), v in single.items()
    )
    return single, checks


def witnesses(records, loads):
    import json
    from pathlib import Path

    items = json.loads(Path(__file__).with_name("_batch_orders.json").read_text())
    overrides = {(p, n): w for p, n, w in items}
    rows = []
    for p, _, _, small, _, large, _ in records:
        for index, base in enumerate((small[-1], large[-1])):
            seq = base
            if p:
                w = overrides[p, index]
                assert sorted(w) == list(range(len(base)))
                stock = sorted(base)
                seq = [stock[i] for i in w]
            h = list(loads(seq))
            assert len(seq) % 2 == 0 and max(h) == 14 + 8 * index
            peak = max(v + 2 - (i & 1) for i, v in enumerate(h[:-1]))
            assert peak == 15 + 8 * index + (p == 0)
            rows.append([p, index + 1, peak, seq])
    return rows
