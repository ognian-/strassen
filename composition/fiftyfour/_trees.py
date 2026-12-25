"""Independent directed charts and reversible names for the tree controls."""

from collections import Counter
from hashlib import sha256
from math import prod
from random import Random


def volume(n):
    return prod(range(1, 2 * n - 2, 2))


def pair(a, b):
    assert a[0] & b[0] == 0
    return (a[0] + b[0], *sorted((a, b)))


def nodes(t):
    yield t
    for v in t[1:]:
        yield from nodes(v)


def insert(t, k, bit):
    if t[0] == k:
        return pair(t, (bit,))
    if t[0] & k:
        return pair(*(insert(u, k, bit) for u in t[1:]))
    return t


def draw(n, seed):
    rng = Random(f"LIV/{seed}")
    t = (1,)
    for i in range(1, n):
        t = insert(t, rng.choice(list(nodes(t)))[0], 1 << i)
    return t


def name(t):
    return ",".join(str(u[0]) for u in nodes(t) if len(u) > 1)


def decode(n, masks):
    parts = {1 << i: (1 << i,) for i in range(n)}
    for m in sorted(masks):
        a, b = [k for k in parts if k & m == k]
        assert a + b == m
        parts[m] = pair(parts.pop(a), parts.pop(b))
    (t,) = parts.values()
    assert t[0] == (1 << n) - 1
    return t


def rank(t):
    """Peel the newest leaf. Mark the node exposed by suppressing its parent."""
    if len(t) == 1:
        assert t == (1,)
        return 0
    bit = 1 << (t[0].bit_length() - 1)

    def cut(u):
        a, b = u[1:]
        if b[0] == bit:
            return a, a[0]
        v, m = cut(b)
        return pair(a, v), m

    y, m = cut(t)
    return (2 * bit.bit_length() - 3) * rank(y) + next(
        i for i, v in enumerate(nodes(y)) if v[0] == m
    )


def unrank(n, r):
    assert 0 <= r < volume(n)
    if n == 1:
        return (1,)
    q, k = divmod(r, 2 * n - 3)
    t = unrank(n - 1, q)
    return insert(t, list(nodes(t))[k][0], 1 << (n - 1))


def score(t, words):
    """Direct child-state minimization per site including the charged ancestor."""

    def costs(v):
        if len(v) == 1:
            return [int(col[v[0].bit_length() - 1] != a) * 100 for a in "12"]
        x, y = map(costs, v[1:])
        return [min(x[i], x[1 - i] + 1) + min(y[i], y[1 - i] + 1) for i in (0, 1)]

    prices = []
    for col in zip(*words, strict=True):
        u = costs(t)
        prices.append(min(u[i] + (a != col[-1]) for i, a in enumerate("12")))
    return prices


def census(words, winners, fee):
    n = len(words) - 1
    rule = Counter()
    clade = Counter()
    hist = Counter()
    ids = []
    for masks in winners:
        t = decode(n, [*masks, (1 << n) - 1])
        x = rank(t)
        assert unrank(n, x) == t
        ids.append(x)
        v = score(t, words)
        assert sum(v) == fee
        hist[tuple(v)] += 1
        for u in nodes(t):
            clade[u[0]] += 1
            if len(u) > 1:
                rule[u[1][0], u[2][0]] += 1
    assert len(set(ids)) == len(ids)
    s = repr((sorted(clade.items()), sorted(rule.items())))
    return {
        "ranks": sorted(ids),
        "clades": len(clade),
        "rules": len(rule),
        "signature": sha256(s.encode()).hexdigest(),
        "prices": [[list(k), v] for k, v in sorted(hist.items())],
    }


def fixtures():
    yield [
        "barrier",
        ["21111", "12211", "12212", "22122", "21222", "12222", "11111"],
        "63,62,54,38,6",
    ]
    yield [
        "U35",
        [
            "12221112",
            "12212212",
            "11211211",
            "11112221",
            "21121212",
            "12221212",
            "12122112",
            "22121121",
            "22211111",
            "22112112",
            "22221121",
        ],
        "1023,511,92,88,24,419,417,161,129",
    ]
    for width in (6, 8, 10):
        for j in range(4):
            seed = 5400000 + 100 * width + j
            rng = Random(seed)
            words = [
                "".join("12"[rng.randrange(2)] for _ in range(width)) for _ in range(11)
            ]
            yield [f"{width}-{j}", words, name(draw(10, seed))]
