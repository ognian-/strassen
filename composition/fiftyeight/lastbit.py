"""Earliest optimal purchases at every whole-record deadline on the knot clock."""

from .weightname import U, base, mirror


def named(n):
    return [
        tuple(tuple(base()[n][mirror(30, s + j * a)] for a in U) for j in range(1, 31))
        for s in range(30)
    ]


def run(times, inputs):
    # Independent labelled observations, no product arithmetic.
    left, right = map(named, (21, 22))
    masks = set()
    for g in U:
        for v in right:
            w = [v[(j * g - 1) % 30] for j in range(1, 31)]
            for u in left:
                masks.add(sum(1 << j for j in range(30) if u[j] != w[j]))
    keys = []
    for x in sorted(masks, key=lambda x: (x.bit_count(), x)):
        if not any(x & m == m for m in keys):
            keys.append(x)
    a, b, *extra = keys
    assert a.bit_count() == b.bit_count() == 19
    assert min(x.bit_count() for x in extra) == 25 and a | b == 2**30 - 1
    table = []
    for h in range(1, 20):

        def counts(t, h=h):
            return [(m % (1 << t)).bit_count() - h for m in keys]

        t = next(j for j in range(1, 31) if min(counts(j)) >= 0)
        slack = counts(t)
        assert min(counts(t - 1)[:2]) < 0
        assert slack[1] == 0 and 0 <= slack[0] <= 1
        skip = [
            i + 1
            for i in range(t)
            if all(x > 0 or not (m >> i & 1) for x, m in zip(slack, keys, strict=True))
        ]
        assert (16 in skip) == bool(slack[0])
        assert all(
            m >> 15 & 1 == 0 or s >= slack[0] for m, s in zip(keys, slack, strict=True)
        )
        table.append([h, t, t - slack[0], slack, skip])
    return {"masks": keys, "deadlines": table}
