"""One fixed additive reading across omission stars and reserved four-letter starts."""

import argparse
import json
from collections import Counter
from functools import reduce
from itertools import pairwise, product
from operator import xor
from pathlib import Path

from ..sixty.movement_bids import mask, palettes, read, unpack
from .movement_moments import paircounts, sums

# Small certificates. The fixed entry for a zero count can always be subtracted.
FIVE = [
    0,
    3,
    3,
    4,
    2,
    4,
    3,
    3,
    2,
    4,
    1,
    4,
    1,
    4,
    1,
    2,
    1,
    4,
    2,
    2,
    4,
    4,
    1,
    2,
    0,
    0,
    2,
    3,
    4,
    0,
    2,
    0,
    3,
    4,
    3,
    3,
    3,
    3,
    4,
    2,
    0,
    4,
    0,
    0,
    3,
    1,
    4,
    1,
    2,
    3,
    1,
    0,
    0,
    1,
    1,
    1,
    1,
    4,
    3,
    0,
    0,
    2,
    4,
    3,
    1,
]
SIX = [
    0,
    2,
    0,
    4,
    1,
    1,
    2,
    4,
    5,
    4,
    3,
    5,
    0,
    2,
    3,
    3,
    3,
    0,
    4,
    2,
    4,
    0,
    4,
    1,
    5,
    1,
    0,
    1,
    3,
    4,
    5,
    4,
    1,
    4,
    0,
    2,
    0,
    3,
    0,
    3,
    4,
    5,
    3,
    3,
    3,
    4,
    5,
    4,
    1,
    3,
    3,
    0,
    5,
    0,
    0,
    0,
    0,
    0,
    3,
    1,
    5,
    5,
    0,
    4,
    3,
]


def residuals(sites, sums, row):
    a, b, w = row
    take = mask(a + b)
    left = mask(sums) ^ mask(x + y for word in (a, b) for x, y in pairwise(word))
    reserved = mask(sums) | mask(w)
    inner = mask(i for i, t in enumerate(sites, 1) if t == 2) & ~take
    starts = {}
    for e in unpack(mask(i for i, t in enumerate(sites, 1) if t == 1) & ~take):
        for x in unpack(inner & (left >> e)):
            for y in unpack(inner & (left >> x) & ~(1 << x)):
                total = e + x + y
                if reserved >> total & 1:
                    continue
                rem = left & ~((1 << (e + x)) | (1 << (x + y)))
                starts[e, x, y] = (
                    inner
                    & (rem >> y)
                    & ~(
                        (1 << x)
                        | (1 << y)
                        | (reserved >> (x + y))
                        | (reserved >> total)
                    )
                )
    return starts


def starts():
    pal = list(palettes(3))
    for k in range(3):
        for i, m, n, *_, rows in read(f"movement_bids{k}", 60):
            for q, (pairs, word, _) in enumerate(rows):
                assert m == n == 4
                a, b = [residuals(*pal[i], p) for p in pairs]
                assert a.keys() == b.keys()
                z, t = word
                assert len(z) == 4
                for d, active in [(a, t), (b, not t)]:
                    assert bool(d[tuple(z[:3])] >> z[-1] & 1) == active
                yield [i, q], a, b


def collisions():
    prior = {}
    for n in range(2, 66):
        for a in range(1, n):
            for b in range(1, min(n - a, a) + 1):
                key = n, a, b
                group = prior.setdefault(sums(*key)[:2], [])
                for other in group:
                    yield key, other
                group.append(key)


def difference(a, b):
    h = Counter(a)
    h.subtract(b)
    # Pad the shorter list with zeros.
    h[0] -= sum(h.values())
    return {i: x for i, x in h.items() if x}


def equal(h, r, m):
    return sum(r[i] * x for i, x in h.items()) % m == 0


def cubic(rows):
    assert all(x % 2 == 0 for x in rows[4].values())
    # The odd pair at 21 has all relevant multiplicities divisible by three.
    small = next(i for i, r in enumerate(rows) if all(x % 3 == 0 for x in r.values()))
    core = [4, 46, 60, 65, 70, 71, 90, 98]
    cols = [8, 20, 24, 28, 40]
    eqs = [[rows[i].get(v, 0) % 4 for v in cols] for i in core]
    assert all(
        not v or v in cols or not x % 4 for i in core for v, x in rows[i].items()
    )
    assert not any(
        all(sum(x * t for x, t in zip(row, w, strict=True)) % 4 for row in eqs)
        for w in product(range(4), repeat=len(cols))
    )
    assert not any(equal(h, FIVE, 5) or equal(h, SIX, 6) for h in rows)
    d = [sum(v**3 * x for v, x in r.items()) for r in rows]
    assert all(t and t % 6 == 0 for t in d)
    least = [
        next(m for m in range(2, 100) if all((t // k) % m for t in d)) for k in (1, 6)
    ]
    return {"obstructions": [4, small, core], "mod4": eqs, "cubic": least}


def additive(rows, m):
    """Count all cyclic weights including zero at count zero. Split 4+5."""
    assert all(max(h) <= 9 for h in rows)
    data = [tuple(h.get(i, 0) % m for i in range(1, 10)) for h in rows]
    right = list(product(range(m), repeat=5))
    full = (1 << len(right)) - 1
    bad = [[0] * m for row in data]
    for row, t in zip(data, bad, strict=True):
        x, y, z, p, q = row[4:]
        for i, (l, r, s, h, w) in enumerate(right):
            t[(-x * l - y * r - z * s - p * h - q * w) % m] |= 1 << i
    count = 0
    for u, v, w, b in product(range(m), repeat=4):
        live = full
        for row, masks in zip(data, bad, strict=True):
            x, y, z, p = row[:4]
            live &= ~masks[(x * u + y * v + z * w + p * b) % m]
            if not live:
                break
        count += live.bit_count()
    return count


def parity(rows):
    """Solve odd-dot-product constraints or exhibit an odd row dependence."""
    pivots = {}
    for i, t in enumerate(rows):
        history = 1 << i
        while t:
            leading = t.bit_length() - 1
            if leading not in pivots:
                pivots[leading] = (t, history)
                break
            a, b = pivots[leading]
            t ^= a
            history ^= b
        else:
            if history.bit_count() % 2:
                return False, unpack(history)
    rule = 0
    for k in sorted(pivots):
        a, b = pivots[k]
        if ((a & rule).bit_count() ^ b.bit_count()) % 2:
            rule ^= 1 << k
    assert all((u & rule).bit_count() % 2 for u in rows)
    return True, unpack(rule)


def fold(indices):
    return reduce(xor, (1 << i for i in indices), 0)


def projections(words):
    masks = {}
    for (a, _, _), z in words.items():
        masks[a] = masks.get(a, 0) ^ z
    start = min(masks)
    assert len(masks) == 2
    return [
        fold(z.bit_count() for z in words.values()),
        fold(a * 32 + z.bit_count() for (a, _, _), z in words.items()),
        reduce(xor, masks.values()),
        reduce(xor, (z << (64 * (a != start)) for a, z in masks.items())),
        reduce(xor, (z << (64 * a) for a, z in masks.items())),
        reduce(xor, (z << a for a, z in masks.items())),
        fold(abs(b - a) for a, z in masks.items() for b in unpack(z)),
        fold(b - a + 64 for a, z in masks.items() for b in unpack(z)),
    ]


def partitions(n, w=(0,)):
    if n == len(w):
        yield w
        return
    for i in range(max(w) + 2):
        yield from partitions(n, (*w, i))


def installation(diffs):
    tests = [parity(col) for col in zip(*diffs, strict=True)]
    assert [i for i, (ok, _) in enumerate(tests) if ok] == [4]
    labels = sorted({k // 64 for x in diffs for k in unpack(x[4])})
    assert labels == list(range(7, 14))

    def row(x):
        for i, v in enumerate(labels):
            a = x >> (64 * v) & ((1 << 64) - 1)
            if a:
                yield i, a

    sparse = [list(row(x[4])) for x in diffs]
    counts = [0] * 7
    winning = [0] * 7
    first = {}
    for w in partitions(len(labels)):
        rows = [reduce(xor, (v << (64 * w[i]) for i, v in r), 0) for r in sparse]
        ok, z = parity(rows)
        k = max(w)
        counts[k] += 1
        if ok:
            winning[k] += 1
            first.setdefault(k, (w, [divmod(j, 64) for j in z]))
    assert min(first) == 2
    return {
        "labels": labels,
        "total": counts,
        "good": winning,
        "first": first[2],
        "controls": tests,
    }


def colors(edges):
    """Minimum installed lookup after reading a selected scalar."""
    adj = {}
    for x, y in edges:
        assert x != y
        adj.setdefault(x, set()).add(y)
        adj.setdefault(y, set()).add(x)

    labels = {}

    def try_k(k, used):
        if len(labels) == len(adj):
            return True

        def banned(i):
            return {labels[j] for j in adj[i] if j in labels}

        v = max(
            adj.keys() - labels.keys(), key=lambda i: (len(banned(i)), len(adj[i]), -i)
        )
        bad = banned(v)
        for t in range(min(k, used + 1)):
            if t not in bad:
                labels[v] = t
                if try_k(k, max(t + 1, used)):
                    return True
                del labels[v]
        return False

    count = next(k for k in range(2, len(adj) + 1) if try_k(k, 0))
    return count, sorted(labels.items())


def run():
    pairs = list(collisions())
    rows = [difference(paircounts(*a), paircounts(*b)) for a, b in pairs]
    assert len(pairs) == 160
    assert [
        i
        for i, pair in enumerate(pairs)
        if any(b == 1 and n == a + b for n, a, b in pair)
    ] == [0]
    marks = cubic(rows)
    marks["pairs"] = pairs
    ids = []
    readings = []
    hists = []
    diffs = []
    ties = []
    for label, a, b in starts():
        r, s = ([z.bit_count() for z in x.values()] for x in (a, b))
        ids.append(label)
        readings.append([(sum(z), sum(x * x for x in z)) for z in (r, s)])
        hists.append(difference(r, s))
        diffs.append(
            [x ^ y for x, y in zip(projections(a), projections(b), strict=True)]
        )
        if sum(r) == sum(s):
            ties.append(
                [
                    label,
                    *[
                        [sum(z), min(v for v in z if v), max(z), sum(v * v for v in z)]
                        for z in (r, s)
                    ],
                ]
            )
    assert len(ids) == 61 and len(ties) == 2
    assert all(t[1][1:3] != t[2][1:3] for t in ties)
    d = [
        (sum(v * x for v, x in h.items()), sum(v * v * x for v, x in h.items()))
        for h in hists
    ]
    assert all(y for _, y in d)
    affine = next(
        [m, k]
        for m in range(2, 60)
        for k in range(m)
        if all((x + k * y) % m for x, y in d)
    )
    assert all(x % 2 == 0 for x in hists[41].values())
    n = [additive(hists, m) for m in range(3, 6)]
    assert n == [0, 0, 0]
    assert not any(equal(h, SIX, 6) for h in hists)
    direct = [i for i, h in enumerate(hists) if equal(h, FIVE, 5)]
    return {
        "omissions": marks,
        "starts": {
            "labels": ids,
            "ties": ties,
            "affine": affine,
            "cyclic345": n,
            "even": 41,
            "direct": direct,
            "square_colors": colors([(u[1], v[1]) for u, v in readings]),
            "affine_colors": colors(
                [tuple((x + affine[1] * y) % affine[0] for x, y in r) for r in readings]
            ),
            "deltas": [sorted(h.items()) for h in hists],
        },
        "installation": installation(diffs),
        "five": FIVE,
        "six": SIX,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
