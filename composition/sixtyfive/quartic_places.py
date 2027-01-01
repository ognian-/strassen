"""LXV. Testing the two possible extra primes in the real triple stock."""

from itertools import permutations

from ..sixtyfour.quartic import REAL, sector
from ._write import emit

WIDTH = 5
TOP = 16
UNIT = ((1 << (WIDTH * 560)) - 1) // 31


def generators(menu, p):
    words = sector(3)
    for code in menu:
        i, j, k, m, n = map(int, code)
        for w in words:
            if (w[i], w[j], w[k]) != (-1, 0, 1):
                continue
            row = 0
            for a, b, c in permutations([-1, 0, 1]):
                v = list(w)
                v[i], v[j], v[k] = a, b, c
                val = (
                    (a - b)
                    * (b - c)
                    * (c - a)
                    // 2
                    * (-1) ** (((m * b + n * c) % 4) // 2)
                )
                row |= (val % p) << (WIDTH * words[tuple(v)])
            yield row


def comparisons(p):
    keys = {}
    for w, j in sector(3).items():
        if w[0] * w[1] != -1:
            continue
        t = w[0], tuple(i for i, v in enumerate(w) if not v)
        if t not in keys:
            keys[t] = j
        else:
            yield (1 << (WIDTH * j)) | ((p - 1) << (WIDTH * keys[t]))


def insert(rows, p, pivots):
    a = (TOP - p) * UNIT
    b = TOP * UNIT

    def add(x, y):
        z = x + y
        return z - (((z + a) & b) >> (WIDTH - 1)) * p

    for x in rows:
        while x:
            k = (x.bit_length() - 1) // WIDTH * WIDTH
            if k not in pivots:
                inv = pow(x >> k, -1, p)
                mult = [0]
                for _ in range(1, p):
                    mult.append(add(mult[-1], x))
                pivots[k] = [mult[-j * inv % p] for j in range(p)]
                break
            x = add(x, pivots[k][x >> k])


def places(p):
    B = {}
    insert(generators(REAL, p), p, B)
    base = len(B)
    C = B.copy()
    insert(generators(["01220"], p), p, C)
    D = B.copy()
    insert(comparisons(p), p, D)
    return base, len(C), len(D)


def ninth():
    A = {}
    M = {}
    insert(generators(REAL, 3), 3, A)
    bound = (TOP - 9) * UNIT

    def add(x, y):
        z = x + y
        return z - (((z + bound) & (TOP * UNIT)) >> (WIDTH - 1)) * 9

    for x in generators(REAL, 9):
        while x:
            a, b, c, d = x & UNIT, (x >> 1) & UNIT, (x >> 2) & UNIT, (x >> 3) & UNIT
            units = (a | b | c | d) & ~(b & (a ^ c))
            if not units:
                divided = a | (c << 1)
                insert([divided], 3, A)
                break
            j = units.bit_length() - 1
            q = (x >> j) & 31
            if j not in M:
                inv = pow(q, -1, 9)
                v = [0]
                for _ in range(8):
                    v.append(add(v[-1], x))
                M[j] = [v[(-inv * r) % 9] for r in range(9)]
                break
            x = add(x, M[j][q])
    return len(M), len(A)


def run():
    return {"three": places(3), "seven": places(7), "nine": ninth()}


if __name__ == "__main__":
    emit(run)
