"""Conditional rotations, split reachability and a fresh charged replay."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import accumulate, pairwise

from ..fiftyseven.calibrations_packets import alphabetic, membership
from ..fiftyseven.calibrations_pascal import address, kernel, look, sample
from ..fortyseven.common import past


def decode(s):
    v = iter(s)

    def node(a):
        if next(v) == "0":
            return [a], a + 1
        L, b = node(a)
        R, c = node(b)
        return [b, L, R], c

    A, k = node(0)
    assert k * 2 - 1 == len(s)
    return A


def weights(Z):
    K = len(Z)
    L = [[0] * (K + 1) for i in Z]
    R = [[0] * (K + 1) for i in Z]
    for j in range(K):
        a = b = 0
        for p in range(K - 1, 0, -1):
            if p + 1 < K and j < p + 1:
                a += Z[p + 1][j]
            L[p][j + 1] = L[p][j] + a
        for p in range(1, K):
            if p >= 2 and j > p - 2:
                b += Z[p - 2][j]
            R[p][j + 1] = R[p][j] + b
    return L, R


def roots(W):
    n = len(W)
    cost = [[0] * (n + 1) for _ in W]
    mask = {}
    for l in range(n - 2, -1, -1):
        for r in range(l + 2, n + 1):
            best = -1
            opts = []
            for p in range(l + 1, r):
                z = cost[l][p] + cost[p][r] + W[p][r] - W[p][l]
                if z == best:
                    opts.append(p)
                elif z < best or best < 0:
                    opts = [p]
                    best = z
            cost[l][r] = best
            mask[l, r] = opts
    return cost[0][n], mask


def obstruction(A, B, n):
    # All intervals possible in one optimum for B. Every missing interval
    # of an A optimum costs at least one rotation.
    seen = set()

    def visit(l, r):
        if (l, r) in seen or r == l + 1:
            return
        seen.add((l, r))
        for p in B[l, r]:
            visit(l, p)
            visit(p, r)

    visit(0, n)

    @cache
    def missing(l, r):
        if l + 1 == r:
            return 0
        return int((l, r) not in seen) + min(
            missing(l, p) + missing(p, r) for p in A[l, r]
        )

    return missing(0, n)


def distance(A, B, n):
    @cache
    def count(l, r):
        if l + 1 == r:
            return 0
        best = n
        for p in A[l, r]:
            for q in B[l, r]:
                if p == q:
                    best = min(best, count(l, p) + count(p, r))
                else:
                    x, y = sorted((p, q))
                    U, V = (A, B) if p < q else (B, A)
                    if y in U[x, r] and x in V[l, y]:
                        best = min(best, 1 + count(l, x) + count(x, y) + count(y, r))
        return best

    v = count(0, n)
    return v if v < n else None


def charge(W, T, l, r):
    if r == l + 1:
        return 0
    p, X, Y = T
    return W[p][r] - W[p][l] + charge(W, X, l, p) + charge(W, Y, p, r)


def patch(T, L, R):
    # Optimum matching on internal edges of this particular physical
    # installation, with each selected edge labelled by the benefiting side.
    @cache
    def go(l, r, top, locked):
        if l + 1 == r:
            return 0, ()
        p = top[0]
        a, x = go(l, p, top[1], False)
        b, y = go(p, r, top[2], False)
        cand = [(a + b, x + y)]
        if not locked:
            for j in (1, 2):
                k = top[j][0]
                if len(top[j]) == 1:
                    continue
                x1, x2 = sorted((p, k))
                for i, W in enumerate([L, R]):
                    gain = W[x2][x1] - W[x2][l] - W[x1][r] + W[x1][x2]
                    if p == x1:
                        gain = -gain
                    if gain > 0:
                        v, u = go(l, p, top[1], j == 1)
                        w, h = go(p, r, top[2], j == 2)
                        cand.append((gain + v + w, ((p, j, i),) + u + h))
        return max(cand, key=lambda t: (t[0], -len(t[1])))

    def freeze(t):
        return tuple(t) if len(t) == 1 else (t[0], freeze(t[1]), freeze(t[2]))

    total, ops = go(0, len(L), freeze(T), False)

    def build(t, side):
        if len(t) == 1:
            return t
        p, x, y = t
        X, Y = build(x, side), build(y, side)
        if (p, 1, side) in ops:
            q, A, B = X
            return [q, A, [p, B, Y]]
        if (p, 2, side) in ops:
            q, A, B = Y
            return [q, [p, X, A], B]
        return [p, X, Y]

    go.cache_clear()
    return total, ops, (build(T, 0), build(T, 1))


def replay(H, j, q, trees, storage, premium):
    x, X = sample(58311, j, sum(H), q)
    Z = list(accumulate(H))
    ix = [bisect_right(Z, v) for v in [x] + X]
    tally = Counter(pairwise(ix))
    loads = [
        sum(n * ((i > 0) + (r >= i and i + 1 < len(H))) for (i, r), n in tally.items())
    ]
    _, raw, words, s, *_ = premium
    misses = sum(n for (i, r), n in tally.items() if i != r)
    descriptors = min(misses * raw, 8 * s + misses * words)
    d = (len(H) - 1).bit_length()
    core = (
        32 * (descriptors + loads[0] + 1 + d + 2 * len(H) - 1)
        + d
        + sum(n * (i ^ r).bit_count() for (i, r), n in tally.items())
    )
    bills = []
    for s, (L, R) in zip(storage, trees, strict=True):
        exposed = walked = 0
        for (i, r), n in tally.items():
            if i == r:
                continue
            t = L if r < i else R
            exposed += n * look(i, r, t)
            walked += n * look(i, r, t, True)
        bills.append([exposed, walked, core + 32 * (s + exposed) + walked])
    return [descriptors, *bills]


def schedules(H, j, q, control):
    n = len(H)
    K = kernel(H, q)
    L, R = weights(K)
    C, A, B = map(decode, control["codes"])
    v, U = roots(L)
    w, V = roots(R)
    common = charge(L, C, 0, n) + charge(R, C, 0, n)
    assert v == charge(L, A, 0, n) and w == charge(R, B, 0, n)
    assert Fraction(common - v - w, 32 * sum(H) ** 2) == Fraction(
        control["cost"][0]
    ) - Fraction(control["cost"][1])
    bound = max(obstruction(U, V, n), obstruction(V, U, n))
    dist = distance(U, V, n)
    if dist is not None:
        assert dist >= bound
    gain, ops, (X, Y) = patch(C, L, R)
    assert charge(L, X, 0, n) + charge(R, Y, 0, n) == common - gain >= v + w
    # Count field and index among nonroot internal nodes plus side bit.
    price = (n - 2).bit_length() + len(ops) * (1 + (n - 3).bit_length())
    trace = replay(
        H, j, q, [(C, C), (X, Y), (A, B)], [0, price, 2 * n - 1], control["descriptor"]
    )
    return [n, bound, dist, common - v - w, gain, ops, price, trace]


def run(times, inputs):
    hist = past(57, "calibrations_pascal")
    setups = [(j, H) for j in range(len(past(56, "missbranch"))) for H in address(j)]
    assert len(setups) == len(hist)
    results = [
        [schedules(H, j, q, row) for q, row in enumerate(old)]
        for (j, H), old in zip(setups, hist, strict=True)
    ]
    sample.cache_clear()
    pack = past(57, "calibrations_packets")
    tests = []
    for name, bits, scans in pack["scans"]:
        prices = []
        for p in pack["panels"]:
            W = [v * 33 for v in p["prior"][: len(bits)]]
            prices.append([membership(W, bits, 128)[0], alphabetic(W, bits, 128)[0]])
        tests.append([name, prices])
    return {"runs": results, "comparison": tests}
