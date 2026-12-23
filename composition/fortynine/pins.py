"""Triplet answer classes and two simultaneous first-encounter substitutions."""

from itertools import combinations

from ..fortyfive.pins import cover
from .common import past


def run(times, inputs):
    z = past(43, "pins")
    A = [[set(t[1]) for t in p["trees"]] for p in z.values()]
    B = [[set(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    groups = A + B

    X = [g for family in groups for g in family]
    # Enumerate (i,j|k) by the smallest clade containing i and j
    # per tree. A missing pair has no such clade.
    bits = [
        1 << j
        for j in range(max(max(x) for x in X).bit_length())
        if any(any(c >> j & 1 for c in x) for x in X)
    ]
    by = {}
    count = 0
    for i, j in combinations(bits, 2):
        roots = [
            min((c for c in x if i & c and j & c), key=int.bit_count, default=-1)
            for x in X
        ]
        for k in bits:
            if k in (i, j):
                continue
            key = tuple(not bool(c & k) for c in roots)
            count += 1
            by.setdefault(key, [])
            if len(by[key]) < 2:
                by[key].append((i, j, k))
    augmented = [[x.copy() for x in g] for g in groups]
    table = {}
    for key, labels in by.items():
        for label in labels:
            z = -1 - len(table)
            table[z] = label
            for x, b in zip((u for g in augmented for u in g), key, strict=True):
                if b:
                    x.add(z)
    results = []
    for bound in range(3):
        sol = cover(augmented, 3, bound)
        if sol is None:
            results.append([bound, None])
            continue
        vec = sol[2]
        results.append([bound, len(vec), [table[x] if x < 0 else x for x in vec]])
    return [len(bits), count, len(by), results]
