"""Use actual receiver intersections to disprove an extension at nine writes."""

from collections import Counter
from itertools import combinations

from .addressjets import old


def rank(rows):
    P = {}
    for v in rows:
        a = list(v)
        while any(a):
            k = next(i for i, z in enumerate(a) if z)
            if k not in P:
                P[k] = [(z * a[k]) % 3 for z in a]
                break
            a = [(z - a[k] * y) % 3 for z, y in zip(a, P[k])]
    return len(P)


def panel():
    C = old(58, "calibrations_decoder")["overlap"]["columns"]
    H = [set(range(5)), {0, 5, 6, 7, 8, 9}]
    pairs = [{i, i + 1} for i in range(4)]
    long = [{0, 5, 6}, {0, 5, 7}, {0, 5, 8}, {0, 6, 9}]

    def indicator(A):
        return [int(i in A) for i in range(10)]

    for j, S in enumerate(pairs + long):
        for A, sign in ((S, 1), (H[j // 4] - S, -1)):
            assert all(
                sign * sum(v[i] for i in A) == int(j == k) for k, v in enumerate(C)
            )
    targets = [H[0] - p for p in pairs] + long + [H[1] - p for p in long]
    R = list(map(indicator, targets))
    assert rank(C) == 8 and rank(R) == 9 and all(sum(v) == 3 for v in R)
    return R


def mask(t):
    return sum(1 << j for j in t)


def control(L):
    edges = old(57, "bankfour")["checks"]["edges"]
    K = [
        {i: edges["options"][int(t)] for i, t in zip(u, w)} for u, w in edges["sample"]
    ]
    result = Counter()
    for t in L:
        for B in K:
            P = list(range(5))
            for j in t:
                if j in B:
                    u, v = B[j]
                    x, y = P[u], P[v]
                    assert x != y
                    P = [x if z == y else z for z in P]
            result[5 - len(set(P))] += 1
    return sorted(result.items())


def runs(L):
    demands = [mask(t) for t in L if len(t) >= 9]
    I = mask(range(9, 25))
    L0 = mask(range(9, 17))
    assert I in demands and all(I << (j - 9) in demands for j in range(10, 17))
    test = mask([12, 13, 14, 15, 16, 25, 26, 27, 28, 29])
    assert test in demands

    def trap(b):
        Z = I
        for t in demands:
            if t & b == b:
                Z |= t
        free = Z ^ b
        return free, max((free & t).bit_count() for t in demands)

    census = Counter()
    for q in combinations(range(10, 25), 7):
        a = mask((9, *q))
        u, n = trap(a)
        v, m = trap(I ^ a)
        census[max(n, m), bool(u & v)] += 1
    slots, size = trap(I ^ L0)
    assert slots & test == test
    return {
        "cases": sorted([*k, z] for k, z in census.items()),
        "ordered": [slots, size, test],
    }


def run(times=None, inputs=None):
    from ..fiftysix.threebanks import worlds

    L = set(worlds()[1])
    assert len(L) == 703
    return {"lists": runs(L), "rows": panel(), "control": control(L)}
