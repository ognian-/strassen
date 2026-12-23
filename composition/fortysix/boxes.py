"""Enumerate every minimum parity defect and its five-product bases."""

from collections import Counter, defaultdict
from itertools import combinations, product

from .common import get


def basis(L):
    d = {0: 0}
    for i, x in enumerate(L):
        if x not in d:
            d.update({k ^ x: v | (1 << i) for k, v in d.items()})
    return d


def run(times, inputs):
    w = get("boxes4")
    target = set(w["singletons"] + w["corrections"])
    P = {
        sum(b << (4 * j) for j in range(4) if a >> j & 1): (a, b)
        for a, b in product(range(1, 16), repeat=2)
    }
    diff = defaultdict(list)
    for x, y in combinations(P, 2):
        diff[x ^ y].append((x, y))
    counts = Counter()
    solutions = []
    for d in range(4):
        for errors in combinations(range(64), d):
            for k in range(3):
                r = [0] * 4
                for z in target.symmetric_difference(errors):
                    a = ((z >> 2 * k) | (z << (6 - 2 * k))) & 63
                    r[a & 3] ^= 1 << (a >> 2)
                S = basis(r)
                if len(S) == 16:
                    break
            assert len(S) == 16
            counts[d] += 1
            base = set(S) & P.keys()
            # A coset with t products adds at most t dimensions.
            hits = Counter(x for v in S for pair in diff[v] for x in pair)
            seen = set()
            for x, h in hits.items():
                if x in S or x in seen or h + 1 + len(base) < 5:
                    continue
                more = {x ^ v for v in S} & P.keys()
                seen.update(more)
                for B in combinations(sorted(base | more), 5):
                    M = basis(B)
                    if len(M) != 32:
                        continue
                    boxes = []
                    for i, p in enumerate(B):
                        u = sum(1 << j for j, v in enumerate(r) if M[v] >> i & 1)
                        assert u
                        b, a = P[p]
                        legs = (u, a, b)
                        legs = legs[-k:] + legs[:-k]
                        boxes.append(legs[::-1])
                    q = Counter(
                        16 * i + 4 * j + l
                        for box in boxes
                        for i, j, l in product(
                            *[[t for t in range(4) if m >> t & 1] for m in box]
                        )
                    )
                    assert {
                        v for v, z in q.items() if z % 2
                    } == target.symmetric_difference(errors)
                    solutions.append([errors, boxes, max(q.values())])
        if solutions:
            break
    return dict(counts=sorted(counts.items()), solutions=solutions)
