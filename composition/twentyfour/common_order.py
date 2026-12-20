"""One fixed pair of histories, one insertion and two independent price laws."""

from collections import Counter

from ..twentythree.representations import batch, ch, j, price
from .representations import row

MIX = (1, 0, 0, 0, 25, 17, 0, 2, 0, 5, 0, 1, 1, 2, 0, 3, 9, 0, 0, 0, 1, 0, 0, 0, 3, 9)


def optimize(data, mode, weights):
    flags, work = data[:2]
    groups = j.grouped(work)
    failure = j.failures(flags, 257)
    charges = (
        (failure[k], u, r * sum(data[mode][k][i] for i in ids))
        for k, r in weights.items()
        for u, ids in groups.items()
    )
    a = ch.coefficients(14, charges)
    value, order, ties = j.exact(14, [j.e.zeta(r)[::-1] for r in a])
    assert price(data, mode, weights, order) == value
    return [value, list(order), ties]


def compact():
    """Move the last comparison to Q13. Check the compressed and literal inputs."""
    extra = (
        0,
        0,
        0,
        0,
        23,
        17,
        0,
        2,
        0,
        5,
        0,
        1,
        0,
        2,
        0,
        3,
        7,
        0,
        0,
        0,
        1,
        0,
        0,
        0,
        3,
        9,
    )
    letters = [row(i) for i in range(256)] + [extra]
    data = batch(letters)
    base = Counter({0: 3, 256: 4, 1: 160, 2: 119, 4: 10, 8: 23, 16: 71, 64: 13, 128: 1})
    pair = [
        Counter(i for i in range(256) if i.bit_count() % 2 == k) + base for k in (0, 1)
    ]
    profiles = []
    for w in [*pair, Counter({32: 1})]:
        bits = sum(
            n * sum(max(1, x.bit_length()) for x in letters[i]) for i, n in w.items()
        )
        profiles.append(
            [len(w), sum(w.values()), bits, sum(9 + v.bit_length() for v in w.values())]
        )
    results = {2: [], 3: []}
    for n in (0, 1):
        a, b = [h + Counter({32: n}) for h in pair]
        for m in results:
            u, v, h = [optimize(data, m, w) for w in (a, b, a + b)]
            gap = h[0] - u[0] - v[0]
            assert (u == v and gap == 0) if not n else gap > 0
            results[m].append([u, v, h, gap])
        for i, w in enumerate((a, b)):
            raw = batch([letters[k] for k in w.elements()])
            for m in results:
                bill, order, _ = results[m][n][i]
                assert price(raw, m, dict.fromkeys(range(w.total()), 1), order) == bill
    return dict(
        extra=extra,
        base=sorted(base.items()),
        insertion=32,
        profiles=profiles,
        results=results,
        solves=12,
    )


def run(times, inputs):
    letters = [row(i) for i in range(256)] + [MIX]
    info = batch(letters)
    prefix = [1, 2, 7, 9, 11, 12, 13]
    models = {}
    for m in (2, 3):

        def step(i):
            return price(info, m, {i: 1}, prefix + [0, 10]) - price(
                info, m, {i: 1}, prefix + [10, 0]
            )

        models[m] = dict(deltas=list(map(step, [0, 128, 256])), rows=[])
    panels = []
    for rate in [2, 4]:
        bias = Counter({0: 10234, 256: 3620})
        for i in range(7):
            bias[1 << i] = 13854 * rate ** (7 - i)
        pair = [
            Counter(i for i in range(256) if i.bit_count() % 2 == k) + bias
            for k in (0, 1)
        ]
        stats = []
        for w in [*pair, Counter({128: 1})]:
            bits = sum(
                n * sum(max(1, x.bit_length()) for x in letters[i])
                for i, n in w.items()
            )
            stats.append(
                [
                    len(w),
                    sum(w.values()),
                    bits,
                    sum(9 + n.bit_length() for n in w.values()),
                ]
            )
        panels.append(dict(rate=rate, base=sorted(bias.items()), profiles=stats))
        for mode, model in models.items():
            for n in (0, 1):
                a, b = [w + Counter({128: n}) for w in pair]
                u, v, h = [optimize(info, mode, w) for w in (a, b, a + b)]
                gap = h[0] - u[0] - v[0]
                if not n:
                    assert u == v
                assert (gap > 0) == (n == 1 and (rate == 4 or mode == 2))
                model["rows"].append([rate, n, u, v, h, gap])
    return dict(extra=MIX, panels=panels, models=models, solves=24, compact=compact())
