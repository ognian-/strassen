"""Four-gap rulers and the endpoint loss on a family of paths."""

from collections import defaultdict
from itertools import chain
from time import perf_counter

from ..fiftyfive.halfprice import placements, tri, validate


def split(r):
    assert r >= 8000
    q = (r + 4) // 5
    q += (5 - q) % 6
    m = q // 2
    assert q == 2 * m + 1 and m % 3 == 2 and 0 <= 5 * q - r < 30
    groups = defaultdict(list)
    extra = []
    cuts = 0
    for i in range(1, q + 1):
        wrap = i + m > q
        j = i + m - int(wrap) * q
        a, b, c, d = q + i, 4 * q + i, 3 * q + j, 2 * q + (j - 2) % q + 1
        if b > r or i == 1 or j == 1:
            extra.extend(t for t in (a, b, c, d) if t <= r)
            continue
        assert d == 2 * q + j - 1
        cut = b + c + d >= 11 * q + 2 and (b + c + d) % 2 == 1
        if cut:
            cuts += 1
        groups[wrap, i % 2, cut].append([[a, b, c], [d]] if cut else [[a, b, c, d]])
    assert cuts <= (m + 5) // 6
    pairs = []
    for group in groups.values():
        if len(group) % 2:
            extra.extend(chain.from_iterable(group.pop()))
        for s in range(0, len(group), 2):
            for v, w in zip(group[s], group[s + 1], strict=True):
                assert w == [x + 2 for x in v]
                pairs.append((v, w))
    assert 0 < len(extra) <= 156
    return q, pairs, extra, cuts


def packing(r):
    q, pairs, extra, cuts = split(r)
    H = sum(x + 1 for x in extra)
    k = 41
    while tri(k) + k < H:
        k += 2
    assert 41 < k <= q
    tiny = list(range(1, k + 1))
    excess = tri(k) + k - H
    if excess > 2:
        t = max(1, excess // 2 - 1)
        tiny.remove(t)
        extra.append(t)
    assert abs(sum(j + 1 for j in extra) - sum(j + 1 for j in tiny)) <= 2
    pairs.extend(([i], [i + 1]) for i in range(k + 1, q, 2))
    A = []
    B = []
    bal = 0
    for a, b in pairs:
        if bal < 0:
            a, b = b, a
        A.append(a)
        B.append(b)
        bal += sum(a) - sum(b)
        assert abs(bal) <= 8
    X, t = placements(A)
    Y, u = placements(B, 12)
    assert t + 4 <= u <= t + 20
    tail, end = placements([[v] for v in extra], t + 24)
    blocked = set(chain.from_iterable(tail))
    skipped = 0
    while len(tiny) > 6:
        assert u not in blocked
        j = next(
            j
            for j in reversed(tiny)
            if u + j not in blocked and u + j + 1 not in blocked
        )
        tiny.remove(j)
        Y.append((u, u + j))
        u += j + 1
    for j in tiny:
        while u in blocked or u + j in blocked:
            u += 1
            skipped += 1
        Y.append((u, u + j))
        u += j + 1
    assert skipped <= 36
    return X + tail, Y, max(end, u), [q, k, cuts, len(extra), skipped]


def audit(r):
    X, Y, w, stats = packing(r)
    assert max(a[-1] for a in X + Y) < w
    unique = validate(r, X, Y)
    overhead = 2 * w - tri(r)
    assert 12 * overhead <= 5 * r + 12 * 260
    return [r, overhead, unique, len(X) + len(Y), *stats]


def errors():
    # Bound D/h^2 by 10^-7 and b/h by 1/3000.
    A = 14
    B = C = 0
    for j in range(1, 7):
        weight = 2 * (7 - j) + 2 * (6 - j)
        A += weight * (1 if j == 1 else (10 * j + 6) * tri(j - 2))
        B += weight * 10 * tri(j - 1)
        if j == 1:
            C += weight * 10
    assert 182 * 10**7 * 3 > 100 * (A * 10000 + (B + 220) * 3 + C * 3000)
    return A, B, C


def run(times, inputs):
    started = perf_counter()
    rows = [audit(r) for r in [*range(8000, 8031), 10000, 20000, 50000, 100000]]
    times["packing"] = perf_counter() - started
    return {"boards": rows, "error": errors()}
