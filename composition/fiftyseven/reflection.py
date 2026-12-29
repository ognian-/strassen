"""Consecutive changes of sign in four arms and the last matched clock count."""

from collections import Counter

from ..fiftysix import compasspairs as c
from .doublepower import rot


def arms(b, tail):
    assert b > 0 and b % 2 == 0 and tail in (0, 2)
    h = 4 * b + tail
    x = tuple(
        (-1) ** ((r & ((i + 2) % 4)).bit_count() + (i >= h // 2))
        for r in range(4)
        for i in range(h)
    )
    return x, tuple(-v if i % h % 4 == 2 else v for i, v in enumerate(x))


def stretch(x, m, d=0):
    y = (v for i, v in enumerate(x) for _ in range(m + d * (i % 2)))
    return tuple((-1 if j % 2 else 1) * a for j, a in enumerate(y))


def deck(x, k):
    cycle = x + x
    return Counter(cycle[i : i + k] for i in range(len(x)))


def obs(x):
    I = tuple(int(v != x[j - 1]) for j, v in enumerate(x))
    F, G = deck(I, 2), deck(I, 3)
    return [sum(I), F[1, 1], F[1, 0], F[0, 0], G[1, 1, 1], G[1, 0, 1]]


def power(x):
    n = len(x)
    w = int("".join(str(int(v == 1)) for v in x), 2)
    return [n - 2 * (w ^ rot(w, n, j)).bit_count() for j in range(1, n // 2 + 1)]


def rings(x):
    return tuple(s for v in x for s in (3 + v, 3))


def match(u, v, k):
    assert sum(u) == sum(v) and power(u) == power(v)
    X, Y = rings(u), rings(v)
    assert deck(X, 2 * k) == deck(Y, 2 * k)
    assert deck(X, 2 * k + 1) != deck(Y, 2 * k + 1)


def check(b, tail):
    x, y = arms(b, tail)
    assert sum(x) == sum(y) == 0
    assert power(x) == power(y) and deck(x, 3) == deck(y, 3)
    A, B = obs(x), obs(y)
    if tail:
        assert A == [8 * b + 6, 4 * b + 4, 4 * b + 2, 4 * b, 4 * b - 1, 4 * b - 1]
        assert B == A[:4] + [4, 4]
    else:
        assert A == [8 * b, 4 * b, 4 * b, 4 * b, 4 * b - 3, 4 * b - 4]
        assert B == A[:4] + [4, 3]
    rows = []
    for m in (1, 2, 3, 4, 7):
        for d in [0] if tail else [0, 1]:
            u, v = stretch(x, m, d), stretch(y, m, d)
            assert sum(u) == sum(v) == 0
            match(u, v, 2 * m + d + 1)
            rows.append([m, d, 2 * len(u), 4 * m + 2 * d + 2])
    return {"b": b, "tail": tail, "moments": [A, B], "checks": rows}


def run(times, inputs):
    old = [stretch(tuple(int(j) - 3 for j in w), 1) for w in (c.LOW, c.HIGH)]
    assert obs(old[0]) == [6, 3, 3, 3, 2, 2]
    assert obs(old[1]) == [6, 3, 3, 3, 1, 1]
    return [check(b, t) for t in (2, 0) for b in (2, 4, 6, 8, 24)]
