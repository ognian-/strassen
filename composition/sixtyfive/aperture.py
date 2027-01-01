"""One step repeated, a false date, and one corrupted vector coefficient."""

from fractions import Fraction as Q
from itertools import combinations as choose
from math import ceil

from ..sixtyfour.aperture import matrices
from ._write import emit


def frame(n):
    def atan(k):
        return sum((-1) ** i * Q(1, (2 * i + 1) * k ** (2 * i + 1)) for i in range(13))

    lo = 16 * atan(5) - 4 * atan(239) - Q(1, 10**18)
    hi = lo + Q(2, 10**18)
    N = 32 * n * n
    a = round(N * (lo + hi) / (4 * n))
    r = Q(a, N)
    err = max(hi / n - 2 * (r - r**3 / 3), 2 * r - lo / n)
    assert err * n * n < Q(1, 8)
    # All marks use the very same rational rotation, mod one half-turn.
    x, y = N * N - a * a, 2 * N * a
    d = N * N + a * a
    u, v, z = 1, 0, 1
    for _ in range(n - 1):
        u, v = u * x - v * y, v * x + u * y
        z *= d
        assert v > 0
    assert u * u + v * v == z * z
    return [n, a, N, x, y, d, str(err), z.bit_length()]


def price(n, m, r):
    if n <= m * r:
        return 0
    return r * ceil(Q(m, n - m * r)) + 1


def wheel(n, m, r):
    val = price(n, m, r)
    A = [i * n // val for i in range(val)]
    worst = max(sum((j - i) % n < m for j in A) for i in range(n))
    if val:
        assert r * worst < val and len(set(A)) == val
    return [n, m, r, val, worst]


def small(n, m, r):
    covers = {0}
    blocks = [sum(1 << ((i + j) % n) for j in range(m)) for i in range(n)]
    for _ in range(r):
        covers = {x | y for x in covers for y in blocks}
    survivors = (
        (h.bit_count(), h) for h in range(1, 1 << n) if all(h & ~x for x in covers)
    )
    v = min(survivors, default=(0, 0))[0]
    assert v == price(n, m, r)
    return [n, m, r, v]


def jet():
    a = [(0, 0, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1), (0, 2, 0)]

    def mix(row):
        return [
            tuple(
                sum(row[h] * x[i] for h, x in enumerate(reversed(a[: j + 1])))
                for i in range(3)
            )
            for j in range(len(row))
        ]

    def parallel(v, w):
        return all(v[i] * w[j] == v[j] * w[i] for i, j in choose(range(3), 2))

    # Degree four is too short for this same installed operand.
    b = mix([1, 0, -1, -1, -1, 0])
    assert all(parallel(v, b[1]) for v in b[3:5]) and not parallel(b[5], b[1])
    # Put the disagreement axis of the last rotation on this line.
    error = [[h for h, v in enumerate(b[:k]) if not parallel(v, b[1])] for k in (5, 6)]
    assert error == [[0, 2], [0, 2, 5]]
    return [a, b, error]


def run():
    return {
        "frames": [frame(n) for n in (200, 300, 301, 302)],
        "wheels": [
            wheel(n, m, r)
            for n in (300, 301, 302)
            for m in (1, 3, 5)
            for r in (1, 2, 99, 100, 101)
        ],
        "small": [
            small(n, m, r)
            for n in range(3, 10)
            for m in range(1, min(n, 5))
            for r in range(1, 4)
        ],
        "jet": jet(),
        "marked": matrices(),
    }


if __name__ == "__main__":
    emit(run)
