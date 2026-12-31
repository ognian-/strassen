"""LX. Public finite height, hidden mirror, all origins and just one cubic."""

from itertools import combinations, pairwise

from ..fiftynine.detune import (
    FAST,
    ORD,
    B,
    S,
    bounds,
    delta,
    enc,
    histories,
    jets,
    magnitude,
    power,
)
from ..fiftysix.sixthjet import profile
from .walkcells import save


def finite(d, keys):
    # A one-letter cubic is C*2^-p-K. Its log multiplier gives p.
    evaluate = jets(d)
    f = {}
    for key in keys:
        p, a, _, _ = evaluate((key,))
        f[key] = power(2 * p), a
    return f


def cubic(w, f):
    answer = B(0)
    for k in reversed(w):
        a, b = f[k]
        answer = a * answer + b
    return answer


def verify(q):
    words = [
        (tag, j, w)
        for tag, c in zip("WV", histories(q), strict=True)
        for j, w in enumerate(c)
    ]
    return [
        (tag, j, s, profile([x * (-1) ** m for x, _, m in w])[1:3], w)
        for tag, j, w in words
        for s in (-1, 1)
    ]


def tail(rows):
    radius = bounds(B(-1, 10000), B(1, 10000))
    f = jets(radius)
    values = [f(w) for *_, w in rows]
    groups = [[], []]
    for i, j in combinations(range(len(rows)), 2):
        u, v = rows[i], rows[j]
        a, b = values[i], values[j]
        tied = u[3] == v[3]
        gap = magnitude(a[3] * u[2] - b[3] * v[2] if tied else a[1] - b[1])
        assert gap.lo > 0
        groups[tied].append((int(gap.lo), u[:3], v[:3]))
    return [[len(g), *min(g)] for g in groups]


def compare(rows, tables):
    order = sorted(
        ((cubic(w, tables[s]), (tag, j, s)) for tag, j, s, _, w in rows),
        key=lambda z: z[0].lo,
    )
    results = []
    for (x, a), (y, b) in pairwise(order):
        gap = y - x
        assert gap.lo > 0, (a, b, enc(gap))
        results.append((int(gap.lo), int(gap.hi), a, b))
    results.sort()
    assert results[0][1] < results[1][0]
    return results[0]


def run():
    groups = [verify(ORD), verify(FAST)]
    assert not {r[3] for r in groups[0]} & {r[3] for r in groups[1]}
    joint = [
        (prefix + tag, *r)
        for prefix, rows in zip("OS", groups, strict=True)
        for tag, *r in rows
    ]
    groups.append(joint)
    keys = sorted({k for rows in groups for *_, w in rows for k in w})
    record = []
    for i in range(42):
        d = delta(i)
        tables = {s: finite(d * s, keys) for s in (-1, 1)}
        record.append([compare(rows, tables) for rows in groups])
    return {"denominator": S, "tails": [tail(rows) for rows in groups], "early": record}


if __name__ == "__main__":
    save(run())
