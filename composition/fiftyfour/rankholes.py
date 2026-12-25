"""Minimum named Hall lists when some ranks are hidden."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import comb, factorial, perm

from ..fiftythree.intervals import deficits, labels, witness
from .hallprice import width


def missing(n, L, R, loose):
    h = len(L)
    u = n - h
    out = set()
    for a, b in product(range(n), repeat=2):
        p = n - a - sum(i >= a for i in L)
        q = b + 1 - sum(j <= b for j in R)
        inner = sum(1 << l for l, (i, j) in enumerate(zip(L, R)) if i >= a and j <= b)
        fixed = any(i < a and j > b for i, j in zip(L, R))
        if (a in L and R[L.index(a)] > b) or (b in R and L[R.index(b)] < a):
            continue
        start = max(
            2 - inner.bit_count(),
            p + q - u,
            int(a not in L or b not in R),
            int(not (loose or not a or b == n - 1 or fixed)) + p + q - u,
        )
        for t in range(start, min(p, q) + 1):
            out.add((inner, t))
    return out


def relative(n, L, R, loose):
    h = len(L)
    u = n - h
    out = set()
    for a, b in product(range(h), repeat=2):
        if R[L.index(a)] > b or L[R.index(b)] < a:
            continue
        S = sum(1 << i for i in range(h) if L[i] >= a and R[i] <= b)
        ok = loose or not a or b == h - 1 or any(l < a and r > b for l, r in zip(L, R))
        for t in range(max(0, 2 - S.bit_count()), u + int(bool(ok))):
            out.add((S, t))
    return out | {(0, t) for t in range(2, u + 1)}


def volume(S, u):
    return sum(comb(u, t) for _, t in S)


def full(n, L, R, loose, verify):
    P = [R[L.index(i)] for i in range(n)]
    out = set()
    for i, j in labels(P, loose):
        mask = sum(1 << s for s in range(n) if L[s] >= i and R[s] <= P[j])
        if verify:
            assigned, k = witness(P, i, j, loose)
            assert deficits(assigned) == [k]
            assert k == sum(1 << L[h] for h in range(n) if mask >> h & 1)
        out.add(mask)
    return out


def audit(n, loose):
    A = defaultdict(set)
    T = defaultdict(set)

    def order(S):
        return tuple(sorted(S).index(i) for i in S)

    for L, R in product(permutations(range(n)), repeat=2):
        W = full(n, L, R, loose, tuple(range(n)) == L)
        for h in range(n + 1):
            # All completions of absolute and relative disclosures on the first h names.
            A[L[:h], R[:h]].update(W)
            T[order(L[:h]), order(R[:h])].update(W)
    result = []
    for D, fn in [(A, missing), (T, relative)]:
        cnt = defaultdict(Counter)
        for (x, y), Z in D.items():
            h = len(x)
            predicted = fn(n, x, y, loose)
            words = {
                s + sum(1 << j for j in U)
                for s, t in predicted
                for U in combinations(range(h, n), t)
            }
            assert words == Z
            cnt[h][len(Z)] += 1
        for h, c in cnt.items():
            assert sum(c.values()) == (perm(n, h) if D is A else factorial(h)) ** 2
            result.append([fn.__name__, h, sorted(c.items())])
    return [n, loose, result]


def charge(n, u):
    h = n - u
    L = list(range(h))
    R = list(reversed(range(h)))
    H = [i * n // h for i in range(h)]
    cases = []
    for X, Y in [(L, L), (L, R), (H, H), (H, H[::-1]), (R, H)]:
        cases.append([volume(missing(n, X, Y, z), u) for z in range(2)])
    rel = [[volume(relative(n, L, Q, z), u) for z in range(2)] for Q in (L, R)]
    return [
        n,
        u,
        width(perm(n, h) ** 2),
        width(factorial(h) ** 2),
        width(comb(n, h)),
        cases,
        rel,
    ]


def run(times, inputs):
    # Rebuild equal-length examples, with all possible positions of the majority.
    half = []
    for k in range(2, 8):
        for S in combinations(range(2 * k), k + 1):
            rows = [(0, k - 1) if i in S else (k, 2 * k - 1) for i in range(2 * k)]
            assert deficits(rows) == [sum(1 << i for i in S)]
        half.append([k, comb(2 * k, k + 1)])
    return {
        "ranks": [audit(n, d) for n in range(2, 6) for d in (0, 1)],
        "halves": half,
        "addresses": [
            charge(n, u)
            for n in (8, 16, 32, 64)
            for u in sorted({0, 1, 2, 4, width(n), n // 2, n})
        ],
        "geometric": [
            [
                m,
                n,
                (n - 1) * (2 * m + 2 - n) // 2,
                width((n - 1) * (2 * m + 2 - n) // 2),
            ]
            for n in (5, 8, 16, 32, 64)
            for m in (n, 2 * n)
        ],
    }
