"""Twelve-slot rank tests, diagonal components and a punctured envelope."""

from itertools import combinations, combinations_with_replacement, product

from ..thirty.ranks import close
from ..twentyeight.common import get


def hole():
    types = get("wires")["mixed"]["types"]
    bank = [types[0]] * 8 + [types[-1]]

    def sign(i, m, P):
        q = [1, -bank[i][0]]
        for j, (d, u, k) in enumerate(bank[:i] + bank[i + 1 :]):
            if m >> j & 1:
                q = [0, *q]
            else:
                r = [0] * (len(q) + 2)
                for z, t in enumerate(q):
                    for a, b in enumerate((1, u, d)):
                        r[a + z] += t * b
                q = r
        return sum(a * P[-1 - j] for j, a in enumerate(q))

    for k in range(1, 10001):
        P = [1] * 18
        P[9] = 0
        P[10:] = [k**t for t in range(1, 9)]
        low = sign(0, 255, P)
        high = sign(8, 0, P)
        if low < 0 < high:
            return [bank, P, low, high]
    raise ValueError()


def run(times, inputs):
    # All patterns with deficit two from the full double cube.
    trials = [close(v) for v in product(range(3), repeat=7) if sum(v) == 12]
    assert len(trials) == 28
    triples = [(a, b, a | b) for a, b in combinations(range(1, 8), 2) if not a & b]
    diagonal = []
    for group in combinations_with_replacement(triples, 4):
        counts = [sum(j in z for z in group) for j in range(1, 8)]
        if max(counts) > 2:
            continue
        for a, b, c in group:
            assert all((a >> j & 1) + (b >> j & 1) == (c >> j & 1) for j in range(3))
        diagonal.append([counts, group])
    assert all(
        next(q for q in trials if list(q[0]) == v)[2] is None for v, g in diagonal
    )
    # A three-dimensional projected complement using four addresses
    # either has independent summands or groups on three diagonal axes.
    return dict(patterns=trials, diagonal=diagonal, hole=hole())
