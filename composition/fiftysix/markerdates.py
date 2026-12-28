"""Public deadlines, one-marker sensitivity and noisy equality decisions."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyfive.inspectionword import family
from ..fiftyfour.quotes4 import cells


def deadlines(A, J, f, h):
    def last(c):
        return -1 if c > J else h if not f else min(h, 1 + (J - c) // f)

    return tuple(tuple(last(c) for c in row) for row in A)


def solve(D, h):
    # Current deadline profiles and their clean and spent multiplicities.
    def normalize(C, L, t):
        def move(rows):
            return tuple(sorted(tuple(v if v >= t else -1 for v in x) for x in rows))

        return check(move(C), move(L), t)

    def pay(T, t):
        return any(all(q[a] >= t for q in T) for a in [0, 1])

    @cache
    def exact(T, t):
        for end in range(t, min(h + 1, t + len(T))):
            for a in range(3):
                forced = sorted(max(q) for q in T if q[a] < end)
                if len(forced) <= end - t and all(
                    u >= t + j for j, u in enumerate(forced, 1)
                ):
                    return True
        return False

    @cache
    def check(C, L, t):
        if not C:
            return exact(L, t)
        if pay(C + L, t):
            return True
        if t >= h:
            return False
        for i, x in enumerate(C):
            if i and x == C[i - 1]:
                continue
            yes = pay(C, t + 1) or (t + 2 <= h and pay([x], t + 2) and exact(C, t + 2))
            if yes and normalize(C[:i] + C[i + 1 :], L + (x,), t + 1):
                return True
        for i, x in enumerate(L):
            if i and x == L[i - 1]:
                continue
            if exact(C + (x,), t + 1) and normalize(C, L[:i] + L[i + 1 :], t + 1):
                return True
        return False

    ok = normalize(D, (), 0)
    sizes = [len(set(D)), check.cache_info().currsize, exact.cache_info().currsize]
    check.cache_clear()
    exact.cache_clear()
    return ok, sizes


def exposure(other, h):
    # Replacement marker contributes an upward-closed constraint on
    # its three latest affordable dates. Sweep monotone rows.
    A = []
    dates = [-1, *range(1, h + 1)]
    queries = 0
    for i in dates:
        j2 = len(dates)
        for j in dates:
            while j2:
                p = dates[j2 - 1]
                queries += 1
                if not solve((*other, (i, j, p)), h)[0]:
                    break
                j2 -= 1
            if j2 < len(dates):
                A.append((i, j, dates[j2]))
    return [
        v
        for v in A
        if not any(w != v and all(a <= b for a, b in zip(w, v, strict=True)) for w in A)
    ], queries


def values(A, J, f, h):
    result = []
    D = deadlines(A, J, f, h)
    for i, x in enumerate(D):
        front, count = exposure(D[:i] + D[i + 1 :], h)
        hit = [v for v in front if all(a <= b for a, b in zip(v, x, strict=True))]
        assert bool(hit) == solve(D, h)[0]
        result.append([x, front, count])
    return result


def success(D, h):
    return solve(D, h)[0]


def run(times, inputs):
    z = []
    for y in (8, 9):
        A = cells([11, 13, 14, 15], [y, 10, 2, 1], 5)
        z.append([y, A, values(A, 19, 1, 4)])
    controls = []
    for m in [3, 4, 5, 8]:
        D = deadlines(family(m), 100 * m, 1, 2 * m + 1)
        low = solve(D, 2 * m)
        high = solve(D, 2 * m + 1)
        assert not low[0] and high[0] and len(set(D)) == 3
        controls.append([m, sorted(Counter(D).items()), low, high])
    q = deadlines(family(3), 300, 1, 7)
    a, N = exposure(q[:3] + q[4:], 7)
    for v in product([-1, *range(1, 8)], repeat=3):
        assert any(all(i <= j for i, j in zip(w, v, strict=True)) for w in a) == (
            max(v[:2]) >= 2 and max(v) >= 3
        )
    collisions = []
    for k in [1, 2, 3, 4]:
        P = [(4, -1, 4), (k, -1, 4), (-1, 4, -1), (-1, 4, 4)]
        R = [(4, -1, -1), (k, -1, 4), (-1, 4, 4), (-1, 4, 4)]
        assert all(
            sorted(a) == sorted(b)
            for a, b in zip(zip(*P, strict=True), zip(*R, strict=True), strict=True)
        )
        assert list(map(max, P)) == list(map(max, R))
        collisions.append([k, P, R, success(P, 4), success(R, 4)])
    return {"swaps": collisions, "historic": z, "growth": controls, "urgent": [a, N]}
