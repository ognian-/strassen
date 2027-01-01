"""Asymmetric disjoint rational purchases on both mixed golden rectangles."""

from itertools import combinations, product
from math import gcd

import numpy as np

from ..sixty.choicesbase import emit
from .pivotorbits import rank7, vectors

I = np.eye(5, dtype=int)
A = np.roll(I, 1, axis=0) + np.roll(I, -1, axis=0)


def assemble(w, D):
    assert np.array_equal(sum(D), (3 * I + A) @ w)
    assert all(v.sum() == w.sum() for v in D)
    E = [w + A @ (w - d) for d in D]
    return np.array([w, *D, *E]).T


def laws(k):
    V, E, D, L, target = vectors(k)
    W = [V[(i * (1 + k)) % 5] for i in range(5)]
    G = [0, *D, *E]
    formal = L[np.ix_(W, G)].reshape(55, -1)
    reverse = L[np.ix_(G, W)].reshape(55, -1)
    r = rank7(formal)
    assert r == 35
    for j in range(5):
        for v in I:
            if j == 0:
                w = v
                U = [v, v, v, v @ np.roll(I, 1, axis=0), v @ np.roll(I, -1, axis=0)]
            else:
                w = I[0]
                U = [w, w, w, I[1], I[4]]
                U[j - 1] = U[j - 1] + v - w
                U[-1] = U[-1] - v + w
            h = assemble(w, U)
            assert np.array_equal(h.ravel() @ formal, 5 * target)
            assert np.array_equal(h.T.ravel() @ reverse, 5 * target)
    p = I[0] + I[1] - I[3]
    q = I[2] + I[1] - I[4]
    orders = [
        assemble(I[0], [p, p, I[0], I[3], I[3] + I[4] - I[1]]),
        assemble(I[2], [I[2], I[4], I[3], q, I[2]]),
    ]
    assert not (orders[0] * orders[1]).any()
    for P in orders:
        assert np.array_equal(P.ravel() @ formal, 5 * target)
        assert np.array_equal(P.T.ravel() @ reverse, 5 * target)
    wrong = [V[(i * (2 - k)) % 5] for i in range(5)]
    negative = L[np.ix_(wrong, G)].reshape(55, -1)
    errors = [
        int(
            np.count_nonzero(
                ((P.ravel() @ negative - 5 * target).reshape(-1, 2) != 0).any(axis=1)
            )
        )
        for P in orders
    ]
    assert all(errors)
    return {
        "vertices": W,
        "outside": G,
        "rank7": r,
        "wrong_order": errors,
        "orders": [h.T.tolist() for h in orders],
    }


def bits(m):
    return [i for i in range(5) if m >> i & 1]


def resolve(triple):
    """Integer row reduction. Retain every possible exact support."""
    columns = []
    for group, mask in enumerate(triple):
        for i in bits(mask):
            v = [(I + A), -A, -I][group][:, i]
            columns.append([*map(int, v), int(group == 0), int(group == 1)])
    n = len(columns)
    pivots = {}
    for lhs, rhs in zip(zip(*columns, strict=True), [0] * 5 + [1, 1], strict=True):
        row = [*lhs, rhs]
        for j in range(n):
            if row[j] == 0:
                continue
            if j not in pivots:
                h = gcd(*row)
                pivots[j] = [q // h for q in row]
                break
            p = pivots[j]
            row = [p[j] * r - row[j] * x for r, x in zip(row, p, strict=True)]
        else:
            if row[-1]:
                return None
    # In a free family, do not assume any signs. Retain the support unless
    # one of the coordinates is already forced to zero.
    fixed = {}
    unknown = set(range(n)) - pivots.keys()
    for i in reversed(range(n)):
        if i in unknown:
            continue
        row = pivots[i]
        if any(row[j] for j in unknown):
            unknown.add(i)
            continue
        num = row[-1] - sum(row[j] * x for j, x in fixed.items())
        if not num:
            return None
        if num % row[i]:
            from fractions import Fraction

            fixed[i] = Fraction(num, row[i])
        else:
            fixed[i] = num // row[i]
    if unknown:
        return []
    return [fixed[i] for i in range(n)]


def local():
    masks = [i for i in range(1, 32) if i.bit_count() <= 3]
    # Mark the first singleton at the origin. If another singleton occurs,
    # reflect to put it at one or two.
    seeds = [(1, b, m) for b in [2, 4] for m in masks if not (1 | b) & m]
    seeds.extend([(1, 6, 24), (1, 10, 20), (1, 12, 18)])
    atlas = {}
    for w in {q for s in seeds for q in s}:
        entries = []
        for d, e in product(masks, repeat=2):
            v = resolve([w, d, e])
            if v is not None:
                entries.append((d, e, v))
        atlas[w] = entries
    samples = []
    for w, v, u in seeds:
        survivors = []
        addresses = {}
        for d, e, z in atlas[w]:
            for f, g, _ in atlas[v]:
                if d & f or e & g:
                    continue
                for m, n, _ in atlas[u]:
                    if (d | f) & m or (e | g) & n:
                        continue
                    assert z
                    first = [0] * 5
                    for i, x in zip(bits(d), z[1 : 1 + d.bit_count()], strict=True):
                        first[i] = int(x)
                        assert first[i] == x
                    assert first[1] + first[3] <= 0
                    survivors.append([d, e, f, g, m, n])
                    addresses[tuple(first)] = 1
        samples.append([[w, v, u], survivors, sorted(addresses)])
    return samples


def volumes():
    pairs = list(combinations(range(5), 2))
    edges = [p for p in pairs if (p[1] - p[0]) in {1, 4}]
    chords = [p for p in pairs if p not in edges]
    equations = []
    for i, j in edges:
        for b in (i, j):
            equations.append(
                [int(b in pair) - 2 * int((i, j) == pair) for pair in pairs]
            )
    assert rank7(np.asarray(equations)) == 9
    expected = np.array([int(p in edges) for p in pairs])
    assert not (equations @ expected).any() and sum(expected) == 5
    classes = []
    for s in range(3):
        for matching in combinations(chords, s):
            if len(set(sum(matching, ()))) == 2 * s:
                classes.append(matching)
    hist = [0] * 6
    for u, v in product(classes, repeat=2):
        hist[len(set(u + v))] += 1
    assert not hist[5]
    return {
        "pairs": pairs,
        "adjugate": equations,
        "matchings": classes,
        "covered": hist,
    }


def run():
    return {
        "placements": [laws(k) for k in range(2)],
        "local": local(),
        "volumes": volumes(),
    }


if __name__ == "__main__":
    emit(run)
