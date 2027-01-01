"""Contractions, legal signed programs and the anonymous prime-axis windows."""

from itertools import combinations, product
from math import isqrt

from .horizons import emit


def programs(b):
    def doubling(seq, k):
        return [*seq, *(seq[-1] * (1 << i) for i in range(1, k + 1))]

    unit = (-1, 1)
    for s in unit:
        seq = doubling([1], b - 1)
        yield "shared", seq + [seq[-1] + s]
        seq = doubling([1, 2, 3, 6], b - 4)
        yield "six", seq + [seq[-1] + s]
        for j in (1, 3):
            seq = doubling([1, 2, 3, 5], b - 4)
            yield "five", seq + [seq[-1] + s * j]
        for j in (1, 5):
            seq = doubling([1, 2, 4, 5, 9], b - 5)
            yield "grid", seq + [seq[-1] + s * j]
        for j in range(1, b - 1):
            seq = doubling([1], b - 2)
            v = seq[-1] + (1 << j)
            yield "two", seq + [v, v + s]
    for x in range(1, b - 3):
        y = b - 3 - x
        for a, beta in product(unit, repeat=2):
            z = 1 << x
            seq = doubling([1], x) + [z + beta, 2 * z + beta]
            seq = doubling(seq, y)
            p = seq[-1] + a * (z + beta)
            assert p == (1 << (b - 2)) + a * (1 << x) + beta * (1 << y) + a * beta
            yield "joint", seq + [p]


def check(b):
    Q = 1 << (b - 4)
    examples = {}
    for tag, seq in programs(b):
        p = seq[-1]
        if p <= 4 * Q or any(p % i == 0 for i in range(2, isqrt(p) + 1)):
            continue
        assert seq[0] == 1 and len(seq) == b + 1 and all(x % p for x in seq[:-1])
        edges = [
            next(
                (j, k, c)
                for j, k, c in product(range(i), range(i), (-1, 1))
                if seq[j] + c * seq[k] == v
            )
            for i, v in enumerate(seq[1:], 1)
        ]
        examples.setdefault(p, [tag, seq, edges])
    return [[p, *examples[p]] for p in sorted(examples)]


def seeds(t):
    Z = [
        sum(x << (2 * i) for i, x in enumerate(a)) for a in product(range(3), repeat=t)
    ]
    H = [
        sum(1 << i for i, z in enumerate(Z) if (z & q).bit_count() % 2 == k)
        for q in range(1, 1 << (2 * t))
        for k in range(2)
    ]
    a = max(x.bit_count() for x in H)
    b = max((x & y).bit_count() for x, y in combinations(H, 2))
    if t == 2:
        P = []
        for i, j, k in combinations(Z, 3):
            v = {0, i ^ j, i ^ k, j ^ k}
            P.append(max(sum((x ^ l) in v for x in Z) for l in Z if (l ^ i) not in v))
        return [a, b, max(P)]
    core = next(x for x in H if x.bit_count() == a)
    sizes = {(x & y & core).bit_count() for x, y in combinations(H, 2)}
    full = {(x & y).bit_count() for x, y in combinations(H, 2)}
    return [a, b, min(sizes - {0}), min(full - {0})]


def run():
    data = [check(b) for b in (10, 11)]
    assert [[v[0] for v in group] for group in data] == [
        [257, 263, 271, 281, 283, 293, 317, 383],
        [521, 571, 577, 641, 643, 769],
    ]
    return {"seedchecks": [seeds(2), seeds(3)], "paths": data}


if __name__ == "__main__":
    emit(run)
