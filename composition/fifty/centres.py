"""Observed projective centres when six slots span dimension five."""

from collections import Counter
from itertools import combinations, product

import sympy as sp

from .wires import reduce_rows


def rank(*X):
    return len(reduce_rows(X))


def normalize(X):
    y = sp.Matrix(X)
    return tuple(int(q) for q in y * sp.ilcm(*(v.q for v in y)))


def check(w):
    B = [
        b
        for b in product((0, 1), repeat=5)
        if any(b)
        and (sum(b[:3]) % 2 == 0 if w != 6 else sum(b) % 2 == 0)
        and (w != 44 or sum(b[2:]) % 2 == 0)
    ]
    assert rank(*B) == 5
    lines = {reduce_rows([a, b]) for a, b in combinations(B, 2)}
    # Canonicalize by membership in the plane.
    lines = {tuple(i for i, t in enumerate(B) if rank(*l, t) == 2): l for l in lines}

    def generic(group):
        if w == 44:
            return len(group)
        return rank(*(b for i, b in enumerate(B) if i not in group))

    special = set()
    for L, R in combinations(lines.values(), 2):
        if rank(*L, *R) != 3:
            continue
        M = sp.Matrix([*L, *R])
        v = M.T.nullspace()[0]
        a = normalize(M[:2, :].T * v[:2, :])
        if next(t for t in a if t) < 0:
            a = tuple(-t for t in a)
        if tuple(int(x != 0) for x in a) in B and len(set(a) - {0}) == 1:
            continue
        special.add(a)

    def partition(a):
        remain = [v for v in B if rank(a, v) > 1]
        groups = []
        while remain:
            t = remain[0]
            block = [v for v in remain if rank(a, t, v) == 2]
            groups.append(block)
            remain = [v for v in remain if v not in block]
        return groups

    def odd(a):
        G = partition(a)
        return [v[0] for v in G if len(v) % 2]

    single = []
    for a in sorted(special):
        G = partition(a)
        if w == 44:
            single.append(sum(len(g) for g in G if len(g) >= 2))
        else:
            single.append(rank(a, *odd(a)) - 1)

    two = []
    for a in B:
        if sum(a) != 3:
            continue
        if w == 44:
            rest = [b for b in B if b != a]
            # All six projected columns occur in the two-dimensional relation space.
            r = [rank(a, *[x for x in rest if x != v]) for v in rest]
            two.append([a, r])
        else:
            L = odd(a)
            planes = {
                tuple(i for i, x in enumerate(L) if rank(a, b, c, x) <= 3)
                for b, c in combinations(L, 2)
            }
            two.append(
                [
                    a,
                    len(L),
                    rank(a, *L) - 1,
                    max(
                        (len(set(U) | set(V)) for U in planes for V in planes),
                        default=0,
                    ),
                ]
            )
    return {
        "weight": w,
        "planes": len(lines),
        "generic": sorted(Counter(map(generic, lines)).items()),
        "special": sorted(Counter(single).items()),
        "two": two,
    }


def run(times, inputs):
    return [check(w) for w in (4, 6, 44)]
