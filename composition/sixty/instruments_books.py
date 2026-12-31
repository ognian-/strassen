"""Persistent modes, early file information and paid page and polling decisions."""

import argparse
import json
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from pathlib import Path

import numpy as np

from ..fortyseven.common import past


def books(n):
    assert n % 2 == 1 and n >= 3
    f = (1 << n) - 1
    bank = {0}
    p = 0
    for i in range(0, n - 1, 2):
        a, b = f ^ (1 << i), f ^ (1 << (i + 1))
        bank.update((p ^ a, p ^ b, p ^ a ^ b))
        p ^= a ^ b
    assert p == f ^ (1 << (n - 1))
    bank.add(p ^ (f ^ 1))
    return sorted(bank)


def install():
    pairs = past(56, "turnbooks")["disjoint"]
    n = len(pairs)
    assert (
        n == 123
        and len({j for v in pairs for j in v}) == 2 * n
        and comb(8, 3) < n <= comb(9, 4)
    )
    masks = [1 + sum(1 << j for j in S) for S in combinations(range(1, 10), 4)][:n]
    for u, v in combinations(masks, 2):
        assert u & v and u & ~v and v & ~u and (u | v) != 1023
    B = books(n)
    assert len(B) == 185 and len(books(3)) == 4
    idx = {x: i for i, x in enumerate(B)}
    packets = []
    for i, pair in enumerate(pairs):
        for b in (0, 1):
            x = next(
                x for x in B if x >> i & 1 == b and x ^ ((1 << n) - 1) ^ (1 << i) in idx
            )
            y = x ^ ((1 << n) - 1) ^ (1 << i)
            assert all((x >> j & 1) != (y >> j & 1) for j in range(n) if i != j)
            packets.append([pair[b], idx[x], idx[y]])
    return {"columns": masks, "books": [hex(x) for x in B], "prefix": packets}


def grid():
    p = past(59, "sharedlengths")
    F = np.array(p["grid"], dtype=np.int64)
    F[F < 0] = 10**8
    whole = 4095
    lookup = []
    for j in range(whole + 1):
        a = F[:, [i for i in range(12) if j >> i & 1]].sum(axis=1)
        lookup.append((int(a.min()), int(a.argmin())))

    def halved(x):
        y = x
        v = []
        while True:
            v.append((lookup[y][0] + lookup[x ^ y][0], y))
            if y == 0:
                break
            y = (y - 1) & x
        return min(v)

    best = [halved(x) for x in range(whole + 1)]
    data = {}
    for name, q in (
        ("order", [i // 3 for i in range(12)]),
        ("mode", [i % 3 for i in range(12)]),
        ("free", list(range(12))),
    ):
        entries = []
        for z in range(1 << max(q)):
            x = sum((z >> k & 1) << i for i, k in enumerate(q))
            y = x ^ whole
            groups = [x, y, best[x][1], x ^ best[x][1], best[y][1], y ^ best[y][1]]
            entries.append(
                [
                    lookup[x][0] + lookup[y][0],
                    best[x][0] + best[y][0],
                    groups,
                    [lookup[w][1] for w in groups],
                ]
            )
        data[name] = {
            "first": min(entries),
            "late": min(entries, key=lambda r: (r[1], r[0])),
        }
    assert (
        data["free"]["first"][0] == p["menus"][1][0]
        and data["free"]["late"][1] == p["menus"][3][0]
    )
    return data


def polling():
    data = past(59, "coldpages")["readers"]
    result = []
    for i, j in combinations(range(3), 2):
        row = []
        for key in ("none", "hint"):
            P = data[key]["lines"]
            A, B = ([Q(z) for z in P[h]] for h in (i, j))
            a, x, y = (u + v for u, v in zip(A, B, strict=True))
            pts = set(product((Q(0), Q(1)), repeat=2))
            for w in (0, 1):
                pts.update([(Q(w), (a - x * w) / y), ((a - y * w) / x, Q(w))])

            def loss(t, u, A=A, B=B):
                v = [g - r * t - s * u for g, r, s in (A, B)]
                return sum(max(q, 0) for q in v) - max(sum(v), 0)

            row.append(
                max((loss(t, u), t, u) for t, u in pts if 0 <= t <= 1 and 0 <= u <= 1)
            )
        result.append([i, j, row])
    return result


def page(banks, early):
    # Reach from either end. Both stages are cuts of the fee interval.
    def span(r, depth, back):
        x = Q(0)
        S = []
        for _ in range(depth):
            moves = []
            for B in banks:
                lines = [(g + 9 * h, -h) if back else (g, h) for h, g, *_ in B]
                lo = min(g + h * x for g, h in lines)
                options = []
                for i, (g, h) in enumerate(lines):
                    if g + h * x <= lo + r:
                        y = min(
                            [Q(9), *((r + b - g) / (h - u) for b, u in lines if h > u)]
                        )
                        options.append((y, i))
                moves.append(max(options))
            x = min(v[0] for v in moves)
            S.append([x, [i for y, i in moves]])
        return (9 - x if back else x), S

    lo, plan1 = span(Q(early), 1, True)
    hi, plan2 = span(Q(early), 1, False)
    assert lo <= hi

    def feasible(r):
        first, A = span(r, 2, False)
        last, B = span(r, 2, True)
        x = max(lo, last)
        return x <= min(hi, first), [first, last, A, B]

    # Endpoints of the early interval are rational and can enter a later contact.
    mx = max(h for B in banks for h, *_ in B)
    D = max(2 * mx, lo.denominator * mx, hi.denominator * mx)
    unit = D * D + 1
    l, u = -1, 500 * unit
    while u - l > 1:
        m = (u + l) // 2
        if feasible(Q(m, unit))[0]:
            u = m
        else:
            l = m
    bound = Q(u + l, 2 * unit).limit_denominator(D)
    good, witness = feasible(bound)
    assert good and (bound == 0 or not feasible(bound - Q(1, unit))[0])
    return {"first": [lo, hi, plan1, plan2], "late": bound, "witness": witness}


def run():
    full = past(59, "coldpages")["pages"]
    banks = [p["offers"] for p in full]
    return {
        "books": install(),
        "pascal": grid(),
        "latch": polling(),
        "pages": {
            k: page(z, r)
            for k, z, r in (
                ("small", banks[:1], 12),
                ("large", banks[1:], Q(107, 3)),
                ("both", banks, 45),
            )
        },
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2, default=str) + "\n")
