"""An arbitrary second side with one spare span dimension over Q."""

from collections import Counter
from itertools import combinations, permutations, product

from ..eto_pilot import kernel, partitions, reduce_rows, walsh


def classes(r):
    # Cover all padding patterns, up to affine symmetries of the Walsh row words.
    autos = []
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        for d in range(8):
            autos.append(
                [
                    d ^ (a if j & 1 else 0) ^ (b if j & 2 else 0) ^ (c if j & 4 else 0)
                    for j in range(8)
                ]
            )
    seen = set()
    for part in partitions(8, r):
        block = tuple(sorted(part))
        if block in seen:
            continue
        cells = [[i for i in range(8) if z >> i & 1] for z in block]
        for perm in autos:
            seen.add(tuple(sorted(sum(1 << perm[j] for j in t) for t in cells)))
        yield cells
    assert len(seen) == sum(1 for _ in partitions(8, r))


def not_in(v, rows):
    return len(reduce_rows([*rows, v])) > len(reduce_rows(rows))


def classify(F):
    # B consists of the eight evaluations on the common nullspace. Its free
    # columns are coordinate axes, with arbitrary nonzero individual scales.
    W = list(kernel([[a - b for a, b in zip(row, F[0])] for row in F[1:]], 8))
    assert len(W) == 9 - len(F)
    H = [sum(a * b for a, b in zip(w, F[0])) for w in W]
    B = list(zip(*W))
    nontrivial = [v for v in B if sum(bool(x) for x in v) > 1]
    indices = range(len(H))
    for i, j in combinations(indices, 2):
        others = [k for k in indices if k not in (i, j)]
        if not all(H[k] for k in others):
            continue
        zeros = []
        for v in nontrivial:
            n = sum(bool(v[k]) for k in others)
            if n > 1:
                break
            if n:
                zeros.append((v[i], v[j]))
        else:
            if not_in([H[i], H[j]], zeros):
                return "group"
    # If the second span has full dimension, every basis evaluation
    # maps to a nonzero product. All nontrivial dependencies must lie
    # within a single triple. On that block det has only mixed terms.
    hot = {i for i in indices if not H[i] or any(v[i] for v in nontrivial)}
    if len(hot) > 3:
        return "support"
    for t in combinations(indices, 3):
        if not hot.issubset(t):
            continue

        def cross(v):
            return [v[i] * v[j] for i, j in combinations(t, 2)]

        if not_in(cross(H), [cross(v) for v in nontrivial]):
            return "conic"
    return "determinant"


def scan(r, limit=1):
    stats = Counter()
    examples = {}
    n = 0
    for blocks in classes(r):
        n += 1
        # The first nonzero coefficient may be positive after scaling.
        # Walsh translation of columns absorbs a character on row weights.
        masks = Counter()
        for cell in blocks:
            for i in cell:
                masks[i] = 1
        assert len(masks) == 8
        menu = []
        for cell in blocks:
            col = []
            for a in product(range(-limit, limit + 1), repeat=len(cell)):
                if not any(a):
                    continue
                V = [sum(x * walsh(i, j) for i, x in zip(cell, a)) for j in range(8)]
                col.append((a, V))
            menu.append(col)
        for choice in product(*menu):
            weights = [0] * 8
            for cell, (p, _) in zip(blocks, choice):
                for i, x in zip(cell, p):
                    weights[i] = x
            # Greedy signs on affinely independent nonzero positions.
            piv = {}
            for i, x in enumerate(weights):
                if not x:
                    continue
                u = 8 | i
                while u and u.bit_length() in piv:
                    u ^= piv[u.bit_length()]
                if u:
                    if x < 0:
                        break
                    piv[u.bit_length()] = u
            else:
                F = [v for a, v in choice]
                result = classify(F)
                stats[result] += 1
                examples.setdefault(result, [blocks, weights, F])
    return dict(limit=limit, blocks=n, counts=stats, examples=examples)
