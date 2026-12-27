"""Finite public geometric alphabets for the 32 fixed names."""

from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
from math import isqrt, prod

from ..liv_pilot.bytebook import P, records
from ..liv_pilot.shells import index, point

DIRECTIONS = ((-1, 1), (-1, 0), (0, -1), (1, -1), (1, 0), (0, 1))
STARTS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
BOARDS = ("square", "prime1", "prime2", "reverse", "mirror", "hex", "triangle")
ERRORS = ("any", "negative", "zero", "positive", -256, -1, 0, 1, 256)


def ring(kind, x, y):
    if kind == "triangle":
        return abs(x) + abs(y)
    if kind == "hex":
        return max(abs(x), abs(y), abs(x + y))
    return max(abs(x), abs(y))


def place(kind, n):
    if n < 1:
        raise ValueError(n)
    if kind == "triangle":
        s = (isqrt(8 * (n - 1) + 1) - 1) // 2
        u = n - 1 - s * (s + 1) // 2
        return u, s - u
    if kind == "hex":
        if n == 1:
            return 0, 0
        # The count strictly through r-1 is 1+3(r-1)r.
        r = (isqrt(1 + 4 * ((n - 2) // 3)) + 1) // 2
        k, t = divmod(n - 2 - 3 * r * (r - 1), r)
        u, v = STARTS[k]
        i, j = DIRECTIONS[k]
        return r * u + t * i, r * v + t * j
    return point(n)


def address(kind, x, y):
    if kind == "triangle":
        if min(x, y) < 0:
            raise ValueError((x, y))
        r = x + y
        return 1 + r * (r + 1) // 2 + x
    if kind == "hex":
        if (x, y) == (0, 0):
            return 1
        r = ring(kind, x, y)
        for k, ((u, v), (i, j)) in enumerate(zip(STARTS, DIRECTIONS)):
            a = x - r * u
            b = y - r * v
            t = a * i if i else b * j
            if (t * i, t * j) == (a, b) and 0 <= t < r:
                return 2 + 3 * r * (r - 1) + k * r + t
        raise AssertionError
    return index(x, y)


def heading(x, y, prev=0):
    if not (x or y):
        return prev
    if abs(x) >= abs(y):
        return 0 if x > 0 else 2
    return 1 if y > 0 else 3


def back(x, y, h):
    for _ in range(h % 4):
        x, y = y, -x
    return x, y


def order(kind, i):
    if kind == "prime1":
        return P[i - 1]
    if kind == "prime2":
        return P[i - 1] - 1
    if kind == "reverse":
        return 33 - i
    if kind == "mirror":
        return int(f"{i - 1:05b}"[::-1], 2) + 1
    return i


@dataclass(frozen=True)
class Board:
    name: str
    coords: tuple

    def move(self, i, j):
        a, b = self.coords[i - 1]
        x, y = self.coords[j - 1]
        return x - a, y - b

    def radius(self, i, j):
        return ring(self.name, *self.move(i, j))

    def observe(self, i, j, h=0):
        if j < i:
            raise ValueError("use a nondecreasing suffix")
        n = self.name
        a, b = self.coords[i - 1]
        x, y = self.coords[j - 1]
        u, v = x - a, y - b
        return (
            j - i,
            ring(n, x, y) - ring(n, a, b),
            ring(n, *place(n, j - i + 1)),
            ring(n, u, v),
            (u, v),
            back(u, v, h),
        )


@cache
def board(kind):
    if kind not in BOARDS:
        raise ValueError(kind)
    return Board(kind, tuple(place(kind, order(kind, i)) for i in range(1, 33)))


@cache
def moves(kind):
    b = board(kind)
    return {(i, j): b.observe(i, j) for i in range(1, 33) for j in range(i, 33)}


@cache
def book():
    return tuple(records())


def value(t):
    return prod(P[i - 1] for i in t)


def admitted(v, B, e):
    if e in ("any", "negative"):
        # Negative corrections can always reach zero. All book values are positive.
        return True
    if e == "positive":
        return v + 1 < 1 << B
    if e == "zero":
        e = 0
    return 0 <= v + e < 1 << B


@cache
def permitted(B, e):
    return tuple(t for x, t in book() if admitted(x, B, e))


def partition(items, key):
    d = defaultdict(list)
    for x in items:
        d[key(x)].append(x)
    return d


def packed(t):
    return sum((u - 1) << (5 * j) for j, u in enumerate(t))


def suffix_observe(kind, prefix, suffix, op):
    i = prefix[-1] if prefix else 1
    if op != 5:
        steps = moves(kind)
        return tuple(steps[a, b][op] for a, b in zip((i, *suffix), suffix))
    k = board(kind)
    h = 0
    for a, b in pairwise(prefix):
        h = heading(*k.move(a, b), h)
    obs = []
    for j in suffix:
        obs.append(k.observe(i, j, h)[5])
        h = heading(*k.move(i, j), h)
        i = j
    return tuple(obs)


def publics(kind, B, e, op):
    by = defaultdict(list)
    for t in permitted(B, e):
        for u in range(len(t)):
            p, x = t[:u], t[u:]
            z = suffix_observe(kind, p, x, op)
            by[len(t), p, z].append(x)
    return by
