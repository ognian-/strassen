"""Minimum phase measurements at clean, erasure and substitution distances."""

import json
from functools import cache
from itertools import combinations
from math import gcd

REQUIRES = ("flush",)


def solve(types, w):
    rows = sorted(
        {
            sum(1 << j for j, (b, d) in enumerate(types) if (r + b) % w < d)
            for r in range(w)
        }
    )
    pairs = sorted(
        {x ^ y for x, y in combinations(rows, 2)}, key=lambda m: (m.bit_count(), m)
    )
    keep = [x for x in pairs if not any(x != y and x & y == y for y in pairs)]

    @cache
    def best(required):
        if not any(required):
            return ()
        mask = next(x for x, q in zip(keep, required, strict=True) if q)
        options = []
        for i in range(len(types)):
            if mask >> i & 1:
                child = tuple(
                    v - int(v > 0 and (m >> i) & 1)
                    for m, v in zip(keep, required, strict=True)
                )
                options.append((i, *best(child)))
        return min(options, key=lambda z: (len(z), z))

    prices = [best((k,) * len(keep)) for k in (1, 2, 3)]
    weak = min((m.bit_count() for m in keep), default=None)
    return [w, len(rows), weak, keep, prices]


def full(w, d, k):
    d = min(d, w - d)
    if d == 1:
        return (k // 2) * w + (k % 2) * (w - 1)
    g = gcd(w, d)
    return (k // 2) * w + (k % 2) * g * ((w // g + 1) // 2)


def run(times, inputs):
    log = json.loads((inputs / "flush.json").read_text())
    types = sorted({(b, b - c) for _, _, _, b, c, *_ in log["visits"]})
    data = [solve(types, w) for w in range(1, 17)]
    assert [v[0:2] for v in log["widths"][:16]] == [
        [q, len(h)] for _, q, _, _, (h, *_) in data
    ]
    translated = []
    for w in range(2, 12):
        for d in range(1, w // 2 + 1):
            t = solve([(b, d) for b in range(w)], w)
            assert [len(x) for x in t[-1][1:]] == [full(w, d, k) for k in (2, 3)]
            translated.append([w, d, t[-1]])
    return {"types": types, "fixed": data, "translated": translated}
