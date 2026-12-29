"""Which installed relations have simultaneous private suppliers?"""

from collections import Counter
from functools import reduce
from itertools import combinations, permutations, product
from operator import or_

import numpy as np

from .nestedwire import groups
from .wirebills import determinants
from .wirecycle import reduced, rows

REQUIRES = ("wirecycle", "wirebills")


def unit_support(G):
    s = len(G)
    H = np.array(list(product(range(-1, 2), repeat=s)), int)[: (3**s - 1) // 2] @ G
    H = H[(abs(H) <= 1).all(1)]
    R = H.astype(bool) @ (1 << np.arange(H.shape[1]))
    return H, R.tolist()


def bound(K, s):
    maxima = [0] * s
    proof = [None] * s
    for r in range(1, s + 1):
        for X in combinations(range(len(K)), r):
            masks = [K[i] for i in X]
            union = 0
            shared = 0
            for v in masks:
                shared |= union & v
                union |= v
            by = union.bit_count() - r
            if by <= maxima[r - 1]:
                continue
            if not all(v & ~shared for v in masks):
                continue
            maxima[r - 1] = by
            proof[r - 1] = X
    return maxima, proof


def reassign(G, K, P):
    s, n = G.shape
    active = reduce(or_, K, 0)
    full = (1 << n) - 1
    count = 0
    best = None
    for keep in combinations(rows(active), 14):
        T = sum(1 << j for j in keep)
        unused = T ^ full
        suppliers = [h for h in K if (h & unused).bit_count() == 1]
        if reduce(or_, suppliers, 0) & T != T:
            continue
        X = G[:, rows(unused)].tolist()
        d = 0
        for perm in permutations(range(s)):
            z = (-1) ** sum(a > b for a, b in combinations(perm, 2))
            for i, j in enumerate(perm):
                z *= X[i][j]
            d += z
        if abs(d) != 1:
            continue
        count += 1
        trial = (sum(P[k] >= 14 for k in keep), T)
        if best is None or trial < best:
            best = trial
    return count, best


def run(times, inputs):
    U, V = groups(inputs)
    _W, T, M = reduced()
    assert U == T
    _, basis = determinants(M)
    blocks = []
    for s, group in enumerate(V[1:], 2):
        picked = {}
        for mask, p, *_ in group:
            picked.setdefault(mask, p)
        table = Counter()
        examples = {}
        lifted = Counter()
        survivors = []
        for mask, p in sorted(picked.items()):
            A = tuple(k for k in rows(p) if k >= 14)
            B = tuple(k for k in range(14) if not p >> k & 1)
            P, I = basis(A, B)
            S = rows(mask ^ p)
            G = np.hstack([M[S] @ I, -np.eye(s, dtype=int)])
            H, K = unit_support(G)
            assert not (H @ M[P + S]).any()
            u = reduce(or_, K, 0).bit_count()
            maxima, w = bound(K, s)
            t = (u, max(maxima))
            table[t] += 1
            total, winner = reassign(G, K, P + S) if max(maxima) >= 14 else (0, None)
            lifted[(u, None if winner is None else winner[0])] += 1
            if winner:
                survivors.append([mask, sum(1 << i for i in P), total, list(winner)])
            if t not in examples:
                examples[t] = {
                    "labels": [U[i] for i in P + S],
                    "relations": H.tolist(),
                    "maxima": maxima,
                    "choices": w,
                }
        blocks.append(
            {
                "cost": s + 2,
                "coverage": [[i, j, h] for (i, j), h in sorted(table.items())],
                "examples": [[i, j, x] for (i, j), x in sorted(examples.items())],
                "min_moves": [
                    [i, j, k] for (i, j), k in sorted(lifted.items(), key=str)
                ],
                "promoted": survivors,
            }
        )
    return blocks
