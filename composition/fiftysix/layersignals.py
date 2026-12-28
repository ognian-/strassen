"""Prescribed two-prime return layers. Compare offsets, projections and joint spectra."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import prod

LABELS = (2, 3, 5, 7, 11)
EDGE = {p * q: (p, q) for p, q in combinations(LABELS, 2)}
WIDTH = prod(LABELS)
DEGREE = 60


@cache
def points(m):
    p, q = EDGE[m]
    return tuple(i for i in range(1, m) if i % p and i % q)


def profile(m, n):
    return tuple(
        sorted(
            Counter(
                (a * (WIDTH // m) - b * (WIDTH // n)) % WIDTH
                for a in points(m)
                for b in points(n)
            ).items()
        )
    )


def tone(m, k):
    return prod(p - 1 if k % p == 0 else -1 for p in EDGE[m])


def representatives():
    classes = defaultdict(list)
    for m, n in combinations(EDGE, 2):
        sig = profile(m, n)
        assert all(t > 0 for t, c in sig)
        assert sig == tuple(sorted((WIDTH - t, c) for t, c in sig))
        classes[sig].append([m, n])
    # degree signature gives the same partition
    seen = set()
    for block in classes.values():
        d = {tuple((p in EDGE[m]) + (p in EDGE[n]) for p in LABELS) for m, n in block}
        assert len(d) == 1 and seen.isdisjoint(d)
        seen.update(d)
    return list(classes.values())


def front(classes, power):
    freq = sorted(prod(s) for j in range(6) for s in combinations(LABELS, j))
    bank = {}
    for k in freq:
        z = [tone(m, k) * tone(n, k) for [(m, n), *_] in classes]
        if power:
            z = list(map(abs, z))
        bank[k] = z
    maximum = len(set(zip(*bank.values(), strict=True)))
    out = []
    # Only strictly improving maximum-frequency records.
    for cost in range(1, len(LABELS) + 1):
        for h in freq:
            if out and h >= out[-1][-1]:
                break
            ans = next(
                (
                    (*r, h)
                    for r in combinations([u for u in freq if u < h], cost - 1)
                    if len(set(zip(*(bank[k] for k in (*r, h)), strict=True)))
                    == maximum
                ),
                None,
            )
            if ans:
                out.append(ans)
                break
    groups = defaultdict(list)
    for c, values in enumerate(zip(*bank.values(), strict=True)):
        groups[values].append(c)
    return [maximum, out, [v for v in groups.values() if len(v) > 1]]


@cache
def phi(n):
    p, q = EDGE[n]
    # (1-t^p)(1-t^q) Phi_{pq}=(1-t)(1-t^{pq}).
    out = []
    for i in range((p - 1) * (q - 1) + 1):
        a = (i == 0) - (i == 1)
        if i >= p:
            a += out[i - p]
        if i >= q:
            a += out[i - q]
        if i >= p + q:
            a -= out[i - p - q]
        out.append(a)
    assert out[-1] == 1 and out[::-1] == out
    return tuple(out)


def rem(a, m):
    z = list(a)
    f = phi(m)
    while len(z) >= len(f):
        i = len(z) - len(f)
        t = z.pop()
        if t:
            for j, b in enumerate(f[:-1]):
                z[i + j] -= t * b
    return tuple(z)


@cache
def scaled(n, D):
    # D^120 |Phi_n(t/D)|^2 at |t|=1.
    z = Counter()
    for i, x in enumerate(phi(n)):
        if x:
            for j, y in enumerate(phi(n)):
                if y:
                    z[i - j] += x * y * D ** (2 * DEGREE - i - j)
    return z


def read(m, n, a, D=1):
    z = [0] * m
    for j, w in scaled(n, D).items():
        z[(a * j) % m] += w
    return rem(z, m)


def mulmod(u, v, m):
    z = [0] * (len(u) + len(v) - 1)
    for i, x in enumerate(u):
        if x:
            for j, y in enumerate(v):
                if y:
                    z[i + j] += x * y
    return rem(z, m)


def observer(m, D):
    groups = defaultdict(list)
    columns = []
    one = (1,) + (0,) * (len(points(m)) - 1)
    for n in EDGE:
        if n == m:
            continue
        x = read(m, n, 1, D)
        groups[x].append(n)
        aliases = defaultdict(list)
        aggregate = one
        for a in points(m):
            if 2 * a >= m:
                continue
            y = read(m, n, a, D)
            assert y == read(m, n, m - a, D)
            aliases[y].append(a)
            if D == 1:
                aggregate = mulmod(aggregate, y, m)
        if D == 1:
            assert aggregate == one
        columns.append(
            [
                n,
                len(aliases),
                x == (D ** (2 * DEGREE), *one[1:]),
                list(aliases.values()),
            ]
        )
    return [m, len(groups), list(groups.values()), columns]


def margin(blocks):
    # Positive-radius unrotated sums. Include all comparisons of distinct classes.
    vectors = [
        [tone(m, k) * tone(n, k) for k in range(1, 17)] for [(m, n), *_] in blocks
    ]
    scale = 16**11
    r = Q(1, 16)
    assert (1 + 4 * r + r * r) / (1 - r) ** 4 < 2
    tail = 2 * r**17 * (17 / (1 - r) + r / (1 - r) ** 2)
    order = Counter()
    close = []
    for i, j in combinations(range(len(blocks)), 2):
        terms = [a - b for a, b in zip(vectors[i], vectors[j], strict=True)]
        first = next(k for k, u in enumerate(terms, 1) if u)
        order[first] += 1
        z = abs(sum(d * r**t / t for t, d in enumerate(terms, 1)))
        assert (z - tail) * scale > 8
        if first == 11:
            assert (z + tail) * scale < 10
            close.append([blocks[i][0], blocks[j][0]])
    assert close and max(order) == 11
    return [sorted(order.items()), close]


def run(times, inputs):
    z = representatives()
    assert len(z) == 35 and sum(map(len, z)) == 45
    assert all(tone(m, 1) == 1 for m in EDGE)
    rows = [[observer(m, D) for m in EDGE] for D in (1, 16)]
    return {
        "classes": z,
        "margin": margin(z),
        "signed": front(z, False),
        "absolute": front(z, True),
        "unit": rows[0],
        "damped": rows[1],
    }
