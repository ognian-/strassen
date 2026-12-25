"""Finite barrier for every prefix, with arbitrarily many adjacent zeros."""

from collections import Counter, deque
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise, product

from ..fiftythree import spaced

FACTOR = Q(31, 10)
REENTER = FACTOR * Q(38, 39) ** 6 * Q(18, 19) ** 6
SCALE = 20000
WITNESSES = [
    ("0", "1"),
    ("100", "001"),
    ("0100", "0001"),
    ("0100", "1111"),
    ("010100111111100", "000010111111101"),
    ("010100111111100", "111110111111101"),
    ("0011101001111111111111100", "0001010101111111111111101"),
]


def step(d, p, b, c):
    """Integer coordinate p=3^max(0,-d) D."""
    up = d + c - b
    x = 2 * p + c * 3 ** max(0, d) - b * 3 ** max(0, -d)
    den = 3 ** (b + max(0, -d))
    v, r = divmod(x * 3 ** max(0, -up), den)
    return None if r else (up, v)


def seed():
    yield (0, 0, 1, 0), SCALE - 1
    for j, g in product(range(4), range(2)):
        for p in range(-8, 0):
            yield (0, p, g, j), SCALE * (1 - p)
        if j >= 2:
            for p in range(1, 1 + int(REENTER * Q(19, 2))):
                yield (0, p, g, j), int(SCALE * (Q(1, 2) + p / REENTER))


def closure():
    z = {}
    todo = deque()

    def add(key, q):
        # q_actual > q/SCALE, strictly, including nonempty words at the boundary.
        q = max(q, SCALE * (2 - key[2]) - 1)
        if q < min(z.get(key, 10 * SCALE), 10 * SCALE):
            z[key] = q
            todo.append((key, q))

    for key, q in seed():
        add(key, q)
    while todo:
        key, q = todo.popleft()
        if z[key] != q:
            continue
        d, p, g, j = key
        for b, c in product(range(2), repeat=2):
            out = step(d, p, b, c)
            if out is None:
                continue
            e, v = out
            if e < -5 or (e < 0 and (v <= 0 or v % 3 == 0)):
                # Aborted negative excursions are priced at their next return.
                continue
            add((e, v, b, min(3, j + (b == g == 0))), (2 * q + b * SCALE) // (3**b))
    return z


def witness(w, c):
    m = len(w)
    assert m == len(c)
    x, y = map(spaced.from_bits, (w, c))
    a, b = w.count("1"), c.count("1")
    assert a <= b
    u = spaced.walk(x, m)[-1][0]
    v = spaced.walk(y, m)[-1][0]
    assert (v - u) % 3**a == 0
    shift = (v - u) // 3**a
    if shift < 0:
        t = (-shift + 3 ** (b - a) - 1) // 3 ** (b - a)
        y += t << m
        shift += t * 3 ** (b - a)
    x += shift << m
    X = spaced.walk(x, m)
    Y = spaced.walk(y, m)
    assert X[-1][0] == Y[-1][0] and x > y > 0
    assert spaced.word(X) == tuple(map(int, w)) and spaced.word(Y) == tuple(map(int, c))
    high = spaced.heights(w)[1]
    d = b - a
    gap = x - 3**d * y
    assert high <= 10 and gap > 0
    assert spaced.offset(map(int, c)) - spaced.offset(map(int, w)) == 3**a * gap
    return {
        "words": [w, c],
        "starts": [x, y],
        "endpoint": X[-1][0],
        "height": str(high),
        "pairs": sum(z == t == "0" for z, t in pairwise(w)),
        "extra": d,
        "offset": gap,
    }


def run(times, inputs):
    z = closure()
    summaries = []
    for j in range(4):
        items = sorted([d, p, g, q] for (d, p, g, h), q in z.items() if h == j)
        m = max(t[0] for t in items)
        by = [max(p for d, p, g, q in items if d == k) for k in range(m + 1)]
        peak = max(Q(2 * p * SCALE, 2 * q - SCALE) for d, p, g, q in items if d == 0)
        assert peak < FACTOR and (j > 1 or peak <= 2)
        assert by[0] == [0, 2, 18, 20][j]
        assert m <= [2, 3, 4, 4][j]
        summaries.append(
            {
                "pairs": j,
                "size": len(items),
                "by_extra": by,
                "max_ratio": str(peak),
                "levels": sorted(Counter(t[0] for t in items).items()),
                "digest": sha256(repr(items).encode()).hexdigest(),
                "equal": [[p, g, q] for d, p, g, q in items if d == 0],
            }
        )
    ex = [witness(w, c) for w, c in WITNESSES]
    assert [v["offset"] for v in ex] == [1, 1, 2, 21, 18, 83, 20]
    return {
        "scale": SCALE,
        "factor": str(FACTOR),
        "reentry": str(REENTER),
        "sectors": summaries,
        "witnesses": ex,
    }
