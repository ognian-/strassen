"""Minimum support within degree three, using the quotient by quadratics."""

from .common import past
from itertools import combinations
from functools import reduce
from operator import or_, xor


def run(times, inputs):
    edges = past(34, "optics")["jets"]
    target = (1 << len(edges)) - 1
    V = {
        m: sum(((x & m == m) ^ (y & m == m)) << i for i, (x, y) in enumerate(edges))
        for m in range(1, 1024)
        if m.bit_count() <= 3
    }
    lower = [m for m in V if m.bit_count() < 3]
    pivots = {}

    def mod(v):
        for i, u in sorted(pivots.items(), reverse=True):
            if v >> i & 1:
                v ^= u
        return v

    for m in lower:
        u = mod(V[m])
        if u:
            pivots[u.bit_length() - 1] = u
    assert mod(target)
    possible = [m for m in V if mod(V[m]) == mod(target)]
    assert not possible
    possible = [
        (m, u)
        for m, u in combinations([m for m in V if m.bit_count() == 3], 2)
        if mod(V[m] ^ V[u]) == mod(target)
    ]
    assert possible

    def synd(t):
        return reduce(xor, (V[m] for m in t), 0)

    # Any minimum uses at most one representative of an equal column.
    classes = {
        v: [m for m in lower if V[m] == v] for v in set(V[m] for m in lower) if v
    }
    cols = sorted(classes)
    left = {}

    def subsets(g):
        for j in range(len(g) + 1):
            for t in combinations(g, j):
                yield reduce(xor, t, 0), t

    for v, t in subsets(cols[:13]):
        left.setdefault(v, []).append(t)
    answers = []
    for c in possible:
        for v, t in subsets(cols[13:]):
            for h in left.get(target ^ synd(c) ^ v, []):
                menus = [classes[u] for u in t + h]
                for mask in sorted(range(1024), key=int.bit_count):
                    if reduce(or_, c) & ~mask:
                        continue
                    if all(any(not m & ~mask for m in G) for G in menus):
                        sol = list(c) + [
                            next(m for m in G if not m & ~mask) for G in menus
                        ]
                        assert synd(sol) == target
                        answers.append([len(sol), mask.bit_count(), sol])
                        break
    return dict(
        cubics=possible, rank=len(pivots), columns=len(cols), choices=sorted(answers)
    )
