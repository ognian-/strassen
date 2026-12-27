"""Classify the smallest carry-sensitive restrictions at allowance two."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb

import numpy as np


def rank(M, p=7):
    A = M.copy() % p
    if len(A) > A.shape[1]:
        A = A.T.copy()
    r = 0
    for j in range(A.shape[1]):
        ix = np.flatnonzero(A[r:, j])
        if len(ix):
            k = r + ix[0]
            A[[r, k]] = A[[k, r]]
            A[r, j:] = A[r, j:] * pow(int(A[r, j]), -1, p) % p
            A[r + 1 :, j:] = (A[r + 1 :, j:] - A[r + 1 :, j, None] * A[r, j:]) % p
            r += 1
            if r == len(A):
                break
    return r


def quadratic(pts):
    return np.vstack(
        [
            np.ones(len(pts), dtype=int),
            pts.T,
            *[x * y for x, y in combinations(pts.T, 2)],
        ]
    )


def orientation(a, b):
    # Up to unit multiple, bit complement and column permutation.
    images = []
    for i in (1, 2, 3, 4, 5, 6):
        w = [x * i % 7 for x in a]
        u = tuple(sorted(min(x, 7 - x) for x in w))
        v = (b * i - sum(x for x in w if x > 3)) % 7
        images.append((u, v))
    return min(images)


def classify(a, b):
    pts = np.array(list(product(range(2), repeat=7)))
    h = pts @ a - b
    keep = h % 7 == 0
    x = pts[keep]
    f = h[keep] // 7
    n = len(x) // 2
    assert (x + x[::-1] == 1).all()
    w = x[:n] * 2 - 1
    even = np.vstack([np.ones(n, dtype=int), *[u * v for u, v in combinations(w.T, 2)]])
    # The even part isolates every antipodal pair.
    assert rank(even) == n and rank(w) == 6
    witnesses = set()
    f = f[:n] - f[::-1][:n]
    for g in combinations(range(n), 7):
        A = w[list(g)]
        if rank(np.column_stack([A, f[list(g)]])) == 7:
            assert rank(A) == 6
            witnesses.add(g)
    # Stabilizer orbits on antipodal pair selections.
    index = {tuple(v): i for i, row in enumerate(w) for v in (row, -row)}
    perms = list(
        product(
            *(
                list(permutations(k for k, t in enumerate(a) if t == j))
                for j in (1, 2, 3)
            )
        )
    )
    orbits = []
    pending = witnesses.copy()
    while pending:
        g = min(pending)
        images = set()
        for parts in perms:
            c = sum(parts, ())
            images.add(tuple(sorted(index[tuple(w[j, list(c)])] for j in g)))
        assert images <= pending
        pending -= images
        orbits.append({"sets": sorted(images), "extensions": extension(w, g)})
    return {
        "a": a,
        "b": b,
        "pairs": w.tolist(),
        "orbits": orbits,
        "permutations": len(perms),
    }


def extension(w, g):
    A = w[list(g)]
    possible = []
    for signs in product([-1, 1], repeat=6):
        v = np.array((1, *signs))
        if rank(np.column_stack([A, v])) == 6:
            possible.append(v)
    # Also allow new redundant columns up to permutation and complement.
    present = {tuple(u * u[0]) for u in A.T}
    extra = [tuple(u) for u in possible if tuple(u) not in present]
    assert len(present) == 7 and len(possible) == 7 + len(extra)
    V = np.column_stack([A, *extra])
    assert rank(V) == 6
    for C in [V[:, :i] for i in range(7, V.shape[1] + 1)]:
        assert rank(quadratic((np.vstack([C, -C]) + 1) // 2)) == 13
    return [list(map(int, u)) for u in extra]


def scan(n):
    pts = np.array(list(product(range(2), repeat=n)))
    rows = quadratic(pts)
    stats = Counter()
    reps = Counter()
    checked = 0
    for a in combinations_with_replacement((1, 2, 3), n):
        u = pts @ a
        for b in range(7):
            checked += 1
            I = (u - b) % 7 == 0
            A = rows[:, I]
            r = rank(A)
            if r == A.shape[1]:
                continue
            if rank(np.vstack([A, (u[I] - b) // 7])) > r:
                stats[(A.shape[1], r, rank(A[: n + 1]))] += 1
                reps[orientation(a, b)] += 1
    assert checked == 7 * comb(n + 2, 2)
    return {
        "variables": n,
        "examined": checked,
        "increased": sum(stats.values()),
        "patterns": sorted(stats.items()),
        "types": [[k, v] for k, v in sorted(reps.items())],
    }


def run(times, inputs):
    result = [scan(n) for n in range(1, 10)]
    assert sum(x["increased"] for x in result[:6]) == 0
    assert result[6]["increased"] == 6
    types = [classify(*k) for k, v in result[6]["types"]]
    return {"scans": result, "seven": types}
