"""One binary priority test on two reached clocks, and an actual outage."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

import numpy as np

from ..sixty import horizons_prime as lx
from .horizons import emit


@lru_cache(None)
def supports(g, h, early):
    """Two maximal allowed supports, retaining independent short arms."""
    n = len(g)
    allbits = (1 << n) - 1
    later = [x | (y << n) for x, y in zip(g, early, strict=True)] + [
        y | (x << n) for x, y in zip(g, early, strict=True)
    ]
    assert n < 14
    if lx.split(early, allbits) is None:
        return []
    choices = [x for x in range(1, allbits + 1) if lx.split(g, x)]
    rows = []
    for x, y in combinations(choices, 2):
        if x | y != allbits or lx.split(later, x | (y << n)) is None:
            continue
        sx, sy = lx.mono(h, x), lx.mono(h, y)
        rows.extend([(x, y, sx, sy), (y, x, sy, sx)])
    # Enlarging a side that stays independent cannot worsen the tariff.
    return sorted(
        [
            (x, y, sx, sy)
            for x, y, sx, sy in rows
            if not any(
                not (x & ~s or y & ~t) and (x, y) != (s, t) and u >= sx and v >= sy
                for s, t, u, v in rows
            )
        ]
    )


def dates(periods):
    g, h = [lx.adv.graph(lo, hi) for lo, hi in periods]
    joint = [x | y for x, y in zip(g, h, strict=True)]
    early = [0] * 128

    def reduce():
        if lx.split(early, (1 << 128) - 1) is None:
            return []
        rows = {}
        for i, k in enumerate(zip(joint, g, early, strict=True)):
            rows[k] = rows.get(k, 0) | (1 << i)
        chunks = list(rows.values())

        def thin(t):
            return tuple(
                sum(1 << j for j, z in enumerate(chunks) if z & e[t]) for e in rows
            )

        def spread(x):
            return sum(c for j, c in enumerate(chunks) if x >> j & 1)

        return [
            ((1 << 128) - 1 - spread(x), (1 << 128) - 1 - spread(y), int(sx), int(sy))
            for x, y, sx, sy in supports(*(thin(t) for t in range(3)))
        ]

    advance = reduce()
    reaches = []
    for j in range(128):
        for lo, hi in periods:
            if j < lo.shape[1]:
                a = lx.adv.graph(lo[:, j : j + 1], hi[:, j : j + 1])
                early = [x | y for x, y in zip(early, a, strict=True)]
        reaches.append(reduce())
    return advance, reaches


def assignments(offers, vals):
    # A value forced off side x must be on y and conversely.
    tags = [1 << x for x in vals]

    @lru_cache(None)
    def image(a):
        if not a:
            return 0
        b = a & -a
        return image(a ^ b) | tags[b.bit_length() - 1]

    result = set()
    for x, y, sx, sy in offers:
        u, v = image(x), image(y)
        if not u & v:
            result.add((u, v, sx, sy))
    return sorted(result)


def common(opts, values):
    if not all(opts):
        return None
    counts = [Counter(x) for x in values]
    best = None
    for (x, y, a, b), (u, v, c, d) in product(*opts):
        if x & v or y & u:
            continue
        # The bit is one on y-side (and hence on every value in x or u).
        one = x | u
        zero = y | v
        # x and y are masks forcing membership on the other side.
        if (b - a) * (d - c) < 0:
            one |= sum(
                1 << i
                for i in counts[0].keys() | counts[1].keys()
                if ((b - a) * counts[0][i] + (d - c) * counts[1][i]) > 0
                and not zero >> i & 1
            )
        elif b > a or d > c:
            one |= sum(
                1 << i for i in counts[0].keys() | counts[1].keys() if not zero >> i & 1
            )
        score = 512
        for j, (s, t) in enumerate(((a, b), (c, d))):
            if s == t:
                score -= 128 * s
            else:
                score -= sum(
                    num for val, num in counts[j].items() if ((one >> val) & 1) == t
                )
        if best is None or score < best[0]:
            best = (score, one)
        if score == 260:
            break
    return best


def check(periods, vals, chosen, j):
    short, long = [lx.adv.graph(*p) for p in periods]
    joint = [a | b for a, b in zip(short, long, strict=True)]
    early = [0] * 128
    for lo, hi in periods:
        if j:
            early = [
                a | b
                for a, b in zip(early, lx.adv.graph(lo[:, :j], hi[:, :j]), strict=True)
            ]
    bits = [(chosen >> x) & 1 for x in vals]
    parts = [sum(1 << i for i, t in enumerate(bits) if t == b) for b in (0, 1)]
    graph = [a | (b & parts[c]) for a, b, c in zip(early, joint, bits, strict=True)]
    code = lx.split(graph, (1 << 128) - 1)
    assert code is not None
    for n, (lo, hi) in enumerate(periods):
        for m in code:
            for side in parts:
                for k, s in enumerate((m, m & side)):
                    if s:
                        ids = list(lx.adv.vertices(s))
                        z = slice(j, None) if k else slice(j)
                        assert np.all(lo[ids, z].max(0) <= hi[ids, z].min(0))
    return {
        "code": list(lx.adv.vertices(code[1])),
        "advance": 256 - sum(t.bit_count() for t in parts if lx.mono(short, t)),
    }


def gap(periods, rows):
    joint = [a | b for a, b in zip(*(lx.adv.graph(*x) for x in periods), strict=True)]
    for h, (lo, hi) in zip((64, 128), periods, strict=True):
        for j in range(h - 1):
            for left in sorted(set(lo[:, j].tolist())):
                if left + 4 >= h:
                    continue
                ids = [
                    i for i in range(128) if lo[i, j] == left and hi[i, j] == left + 2
                ]
                for triple in combinations(ids, 3):
                    if any(joint[x] >> y & 1 for x, y in combinations(triple, 2)):
                        continue
                    v = next(
                        (
                            (a, b)
                            for b in range(1, j + 1)
                            for a in range(b)
                            if len({int(rows[i, b] - rows[i, a]) % 3 for i in triple})
                            == 3
                        ),
                        None,
                    )
                    if v is None:
                        continue
                    values = [int(rows[i, v[1]] - rows[i, v[0]]) for i in triple]
                    offered = [
                        set(range(left, left + 5)) - {left + 1 + x % 3} for x in values
                    ]
                    pairs = [sorted(a & b) for a, b in combinations(offered, 2)]
                    assert (
                        all(len(q) == 3 for q in pairs)
                        and len(set.intersection(*offered)) == 2
                    )
                    return {
                        "h": h,
                        "date": j,
                        "triple": triple,
                        "read": v,
                        "values": values,
                        "offers": [sorted(x) for x in offered],
                        "pairs": pairs,
                    }
    return None


def run():
    word = lx.register()
    rows = [lx.adv.windows(word, i) for i in (73728, 90112)]
    offers = [
        [lx.adv.boxes(v, h, k, 2) for h, k in ((64, 33), (128, 64))] for v in rows
    ]
    periods = [[(a, b) for cost, a, b in p] for p in offers]
    tables = [dates(p) for p in periods]
    found = [
        {
            "individual": [0, 0],
            "common": 0,
            "first": None,
            "best": None,
            "first_block": [] if j else None,
        }
        for j in range(2)
    ]
    for j in range(1, 129):
        for i in range(j):
            values = [(r[:, j] - r[:, i]).tolist() for r in rows]
            for reached, k in enumerate(found):
                choices = [
                    assignments(p[1][j - 1] if reached else p[0], x)
                    for x, p in zip(values, tables, strict=True)
                ]
                for b in range(2):
                    if choices[b]:
                        k["individual"][b] += 1
                if reached and choices[0]:
                    k["first_block"].append([i, j, bool(choices[1])])
                result = common(choices, values)
                if result is None:
                    continue
                cost, chosen = result
                k["common"] += 1
                if k["best"] is None or cost < k["best"]["cost"]:
                    receipts = [
                        check(p, x, chosen, j if reached else 0)
                        for p, x in zip(periods, values, strict=True)
                    ]
                    assert sum(m["advance"] for m in receipts) == cost
                    k["best"] = {
                        "cost": cost,
                        "i": i,
                        "j": j,
                        "ones": list(lx.adv.vertices(chosen)),
                        "witness": receipts,
                    }
                    if k["first"] is None:
                        k["first"] = k["best"]
    assert found[0]["individual"] == [3275, 7281] and found[1]["individual"] == [
        4,
        1746,
    ]
    return {
        "ceilings": [[c for c, a, b in f] for f in offers],
        "advance": found[0],
        "reached": found[1],
        "outages": [gap(p, v) for p, v in zip(periods, rows, strict=True)],
    }


if __name__ == "__main__":
    emit(run)
