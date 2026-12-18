"""Laderman under independent basis changes on the three contracted indices."""

from collections import Counter
from itertools import combinations, product

from ..geometry import basis
from ..lift import support
from .windows import originals


def dual(p):
    return tuple(
        next(
            a
            for a in range(1, 8)
            if all((a & b).bit_count() % 2 == (i == j) for j, b in enumerate(p))
        )
        for i in range(3)
    )


def transform(rows, p, q):
    cells = [
        sum(1 << (3 * i + j) for i in range(3) for j in range(3) if a >> i & 1 and b >> j & 1)
        for a in p
        for b in q
    ]
    return frozenset(sum(((r & m).bit_count() % 2) << j for j, m in enumerate(cells)) for r in rows)


def closure(required, available):
    while True:
        possible = {a ^ b for a, b in combinations(available, 2)}
        new = (possible & required) - available
        if not new:
            return possible - available
        available.update(new)


def lower(required):
    """For 23 distinct nonzero demands, at most one helper fits below 16."""
    if len(required) != 23 or not all(0 < x < 512 for x in required):
        raise ValueError("expected 23 distinct nonzero demands")
    inputs = {1 << i for i in range(9)}
    cost = len(required - inputs)
    if cost >= 16:
        return cost
    available = inputs.copy()
    extra = closure(required, available)
    if required <= available:
        return cost
    if cost == 15:
        return 16
    for v in extra:
        more = available | {v}
        closure(required, more)
        if required <= more:
            return 15
    return 16


def orbit():
    host = dict(originals())["laderman"]
    stages = list(zip(*map(support, host)))
    matrices = [x for x in combinations(range(1, 8), 3) if len(basis(x)) == 3]
    counts = [{}, {}, {}]
    for a, b in product(matrices, repeat=2):
        for i, (p, q) in enumerate(((a, b), (dual(a), b), (dual(a), dual(b)))):
            target = transform(stages[i], p, q)
            if len(target) != 23:
                raise ArithmeticError("colliding forms")
            counts[i][a, b] = lower(target)
    total = Counter()
    for x, y, z in product(matrices, repeat=3):
        total[14 + counts[0][x, y] + counts[1][y, z] + counts[2][x, z]] += 1
    return dict(stages=[Counter(c.values()) for c in counts], total=total)
