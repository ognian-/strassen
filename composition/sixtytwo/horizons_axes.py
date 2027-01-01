"""Programs implied by a codimension-two switch subfamily with either sign."""

from itertools import product
from math import isqrt

from ._write import emit


def powers(m):
    return [1 << i for i in range(m + 1)]


def lists(m):
    for x, y, a, b in product(range(m + 1), range(m + 1), (-1, 1), (-1, 1)):
        z = powers(m)
        w = z[-1] + (a << x)
        yield z
        yield [*z, w]
        yield [*z, w, w + (b << y)]
        short = powers(max(x, y))
        yield [*short, (1 << x) + (a << y)]
        if x + y == m - 1:
            z = powers(max(x, y))
            w = (1 << x) + (a << y)
            yield [*z, w, w + b]
            z = powers(x)
            u = z[-1] + b
            v = z[-1] + u
            z.extend([u, v])
            z.extend(v << i for i in range(1, y + 1))
            yield [*z, z[-1] + a * u]


def census(b):
    m = b - 2
    P = [
        p
        for p in range((1 << (m - 1)) + 1, 1 << m, 2)
        if all(p % d for d in range(2, isqrt(p) + 1))
    ]
    hit = {}
    for seq in lists(m):
        assert len(seq) <= b + 1
        if not seq[-1]:
            continue
        for p in P:
            if seq[-1] % p:
                continue
            u = next(i for i, v in enumerate(seq) if v and not v % p)
            row = seq[: u + 1]
            if 0 in row:
                continue
            if len(row) < len(hit.get(p, [0] * (b + 2))):
                hit[p] = row
    for p, r in hit.items():
        assert r[-1] % p == 0 and all(x % p for x in r[:-1])
        for h, x in enumerate(r[1:], 1):
            assert any(a + c * y == x for a, y, c in product(r[:h], r[:h], (-1, 1)))
    return {
        "b": b,
        "programs": sorted(hit.items()),
        "outside": sorted(set(P) - set(hit)),
    }


def run():
    return [census(i) for i in (10, 11)]


if __name__ == "__main__":
    emit(run)
