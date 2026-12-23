"""Refine the two tied clock cuts at the actual entry thresholds."""

from collections import Counter

from ..fortythree.rival import lift, word


def panel(bound, s, stop):
    P = []
    for x in range(3, bound, 6):
        h = word(x, s, 2)[1]
        y = lift(h, s)
        if y >= bound:
            continue
        L, R = word(x, s, 11), word(y, s, 10)
        assert L[1] == R[1]
        if stop == "truncate" and L[1] == 1:

            def first(z, n):
                return next(u for k in range(1, n + 1) if (u := word(z, s, k))[1] == 1)

            L, R = first(x, 11), first(y, 10)
        elif (
            stop is True
            and L[1] == 1
            and (word(x, s, 10)[1] == 1 or word(y, s, 9)[1] == 1)
        ):
            continue
        if L[-1] <= 25 and R[-1] <= 23:
            P.append([x, y, L[-1], R[-1]])
    return P


def parts(P, k):
    C = {}

    def root(x):
        while C.setdefault(x, x) != x:
            x = C[x]
        return x

    E = set()
    for x, y, a, b in P:
        i = 2 * (x // 6 % 3) + (a > k)
        j = 6 + y // 6 % 9
        C[root(i)] = root(j)
        E.add((i, j))
    return E, {i: root(i) for i in C}


def run(times, inputs):
    result = []
    for stop in (False, True, "truncate"):
        big = [panel(6 * 3**10, s, stop) for s in (-1, 1)]
        for bound in (6 * 3**9, 147453, 147454, 147460, 6 * 3**10):
            data = [[r for r in P if max(r[:2]) < bound] for P in big]
            summary = []
            for k in (23, 24):
                tests = []
                A, B = [parts(p, k) for p in data]
                for (E, X), (F, Y) in [(A, B), (B, A)]:
                    size = Counter(X.values())
                    shared = sorted(
                        [size[X[i]], i, j]
                        for i, j in E
                        if i in Y and j in Y and Y[i] != Y[j]
                    )
                    tests.append([len(E), len(size), shared])
                summary.append([k, tests, all(r[2] and r[2][0][0] == 2 for r in tests)])
            changes = [[r for r in P if r[2] == 24] for P in data]
            result.append([stop, bound, list(map(len, data)), changes, summary])
    return result
