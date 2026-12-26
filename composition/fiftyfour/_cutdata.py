"""Positive incoming words, circular profiles and a paid occupancy observation."""

from itertools import product
from typing import NamedTuple

from ..fiftythree.rootmarks import frame
from ..fiftytwo.histories import offset


class Row(NamedTuple):
    w: tuple
    s: int
    z: int
    g: tuple
    R: tuple
    G: tuple


def row(w):
    n = len(w)
    ones = [i for i, b in enumerate(w) if b]
    s = len(ones)
    g = [0] * n
    for i, j in zip(ones, ones[1:] + ones[:1], strict=True):
        d = (j - i) % n or n
        for y in range(j - d + 1, j + 1):
            g[y] = d
    q = sum(g)
    R = tuple(q + n * n - 2 * n * d if d else 0 for d in g)
    G = tuple(
        (2 * n if s == 1 else n - g[i] + g[(i + 1) % n]) if b else 0
        for i, b in enumerate(w)
    )
    return Row(w, s, offset(w) % 3**s, tuple(g), R, G)


def rows(n):
    return [row(w) for w in product((0, 1), repeat=n)]


def incoming(w, y):
    x = y
    for b in reversed(w):
        x, r = divmod(2 * x - b, 1 + 2 * b)
        if r:
            return False
    for b in w:
        assert x > 0 and x % 2 == b
        x = ((1 + 2 * b) * x + b) // 2
    assert x == y
    return True


def audit(x):
    w, s, z, _g, R, G = x
    n = len(w)
    d, t = frame(w)
    if s == 1:
        t = frame(w + (1,))[1]
    assert (d, t) == (R[0], G[0])
    assert bool(t) == bool(w[0])
    p = 3**s
    y = (pow(2, -n, p) * z) % p or p
    assert incoming(w, y) and incoming(w, y + p)
    assert incoming(w, y + 1) == (s == 0)
    return y
