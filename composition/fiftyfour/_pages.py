"""Reverse tree probes on positive incoming histories. Charge a packed page per weight."""

from collections import Counter
from functools import cache

from ..fiftythree.streaming import layer, scan, step

ACTIVE = 512
CAPS = (512, 1024, 8192, 65536)


def children(n, s, r):
    if s:
        if n > s:
            yield n - 1, s, r
        a = r - (1 << (n - 1))
        if a % 3 == 0:
            yield n - 1, s - 1, (a // 3) % (3 ** (s - 1))


@cache
def page(n, s):
    w = layer(n)[0]
    h = {}
    updates = 0
    count = 0
    for z in scan(n, s):
        count += 1
        i = z % 3**s
        if z > h.get(i, -1):
            h[i] = z
            updates += 1
    return w, w * (3**s), count, updates, h


def workload():
    rows = Counter()
    for n in range(1, 15):
        ground = {}
        for start in range(1, 4097):
            x = start
            s = v = 0
            for i in range(n):
                b = x & 1
                if b:
                    v = 3 * v + (1 << i)
                    s += 1
                x = step(x)
            first = ground.setdefault((x, s), start)
            assert page(n, s)[4][v % 3**s] == v + (start - first) * 3**s
            rows[n, s, v % 3**s] += 1
    return rows


def priced(selected):
    width = bits = words = read = write = 0
    for n, s in sorted(selected):
        w, c, m, g, _ = page(n, s)
        bits += c
        words += m
        width += w * (m + 2 * g)
        read += m
        write += g
    addr = (bits - 1).bit_length() if bits else 0
    return ((bits + 7) // 8) * 8, words, addr, width + (read + 2 * write) * addr


def cover(W):
    touches = Counter()

    def rec(n, s, r, count, mask):
        touches[mask] += count
        if s:
            for a, b, c in children(n, s, r):
                rec(a, b, c, count, mask + ((n, s),))

    for (n, s, r), count in W.items():
        rec(n, s, r, count, ())
    return touches


def pages(cap):
    return [
        (n, s)
        for n in range(1, 15)
        for s in range(1, n + 1)
        if page(n, s)[1] <= cap - ACTIVE
    ]
