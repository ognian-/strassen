"""Run PYTHONPATH=. python -B /path/to/contractions.py from the strassen root."""

import json
from collections import Counter
from pathlib import Path

from composition.twentyeight.double import exchange

rows = json.loads(Path("artifacts/campaign44/lift.json").read_text())
old = json.loads(Path("artifacts/campaign43/eleventh.json").read_text())


def dot(x, y):
    return (x & y).bit_count() % 2


def contract(terms, a, x, y):
    v = 0
    for t in terms:
        if dot(t[(a + 1) % 3], x) and dot(t[(a + 2) % 3], y):
            v ^= t[a]
    return v


def barriers(terms, a, v):
    # A hit on the extra residual and no hits on any of the 14 other terms.
    assert len(terms) == 15 and terms[-1][a] == v

    def tests(axis):
        return {
            x: sum(1 << j for j, t in enumerate(terms[:-1]) if dot(t[axis], x))
            for x in range(1, 512)
            if dot(terms[-1][axis], x)
        }

    left, right = tests((a + 1) % 3), tests((a + 2) % 3)
    return {(x, y) for x, g in left.items() for y, h in right.items() if not g & h}


def cost(z):
    return sum(x.bit_count() for x in z), z


def minimum(B):
    return min(B, key=cost, default=None)


panels = []
groups = {}
details = []
for i, a, v, move, (hist, _, terms) in rows:
    R = barriers(terms, a, v)
    for x, y in R:
        assert contract(old["walks"][i][2], a, x, y) == v
        assert all(
            not (dot(t[(a + 1) % 3], x) and dot(t[(a + 2) % 3], y)) for t in terms[:-1]
        )

    def candidates(tests):
        return [u for u in range(1, 512) if all(dot(u, x) for x in tests)]

    L = candidates({x for x, y in R})
    H = candidates({y for x, y in R})
    assert terms[-1][(a + 1) % 3] in L and terms[-1][(a + 2) % 3] in H

    def basis(values):
        piv = {}

        def reduce(x):
            while x and x.bit_length() in piv:
                x ^= piv[x.bit_length()]
            return x

        for v0 in values:
            r = reduce(v0)
            if r:
                piv[r.bit_length()] = r
        return reduce, len(piv)

    def outer(u, w):
        return sum(w << (9 * j) for j in range(9) if u >> j & 1)

    def vec(t):
        return outer(t[(a + 1) % 3], t[(a + 2) % 3])

    reduce, rank = basis(map(vec, terms[:-1]))
    solutions = [
        (u, w) for u in L for w in H if not reduce(outer(u, w) ^ vec(terms[-1]))
    ]
    assert len(solutions) * 2 ** (14 - rank) == hist[1]
    block = [t[:] for t in terms[:-1]]
    for t in block:
        if t[a] & (v & -v):
            t[a] ^= v
    counts = Counter()
    for (j, k, leg), new in exchange(block):
        count = sum(
            not any(
                dot(t[(a + 1) % 3], x) and dot(t[(a + 2) % 3], y)
                for t in (new[j], new[k])
            )
            for x, y in R
        )
        assert count == len(R) or leg == a
        counts[leg == a, count] += 1
    details.append(
        dict(left=L, right=H, rank=rank, hits=solutions, first=sorted(counts.items()))
    )
    groups.setdefault((a, v), []).append((i, R))
    panels.append([i, a, v, len(R), minimum(R)])
common = []
for (a, v), sub in groups.items():
    J = set.intersection(*(R for i, R in sub))
    common.append([a, v, [i for i, R in sub], len(J), minimum(J)])
print(json.dumps(dict(panels=panels, common=common, details=details)))
