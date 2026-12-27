"""One negative branch and sorted truthful continuations for all noisy equality depths."""

from functools import cache
from random import Random

from ..fiftyfour.quotes4 import cells, direct, prices, truthful


def word(A, f, d):
    assert f >= 0 and d >= 0
    n = len(A)
    U = tuple(range(n))
    w = [min(x) for x in A]

    @cache
    def ordinary(X):
        return min(max(A[i][r] for i in X) for r in range(2))

    @cache
    def spent(X, h):
        # Each end action defines a descending prefix of expensive classes.
        best = None
        for a in range(3):
            order = sorted(X, key=lambda j: -A[j][a])
            for t in range(min(h + 1, len(X))):
                p = t * f + A[order[t]][a]
                for r, z in enumerate(
                    sorted((w[i] for i in order[:t]), reverse=True), 1
                ):
                    p = max(p, z + r * f)
                if best is None or p < best:
                    best = p
        return best

    @cache
    def visit(C, L, h):
        if not C:
            return spent(L, h), ()
        best = ordinary(C + L), ()
        if h:
            for i in C + L:
                if i in C:
                    y = ordinary(C)
                    if h >= 2 and len(C) > 1:
                        y = min(y, f + max(ordinary((i,)), spent(C, h - 2)))
                    b, path = visit(
                        tuple(t for t in C if t != i), tuple(sorted((*L, i))), h - 1
                    )
                else:
                    y = spent(tuple(sorted((*C, i))), h - 1)
                    b, path = visit(C, tuple(t for t in L if t != i), h - 1)
                best = min(best, ((f if h < d else 0) + max(y, b), (i,) + path))
        return best

    result = visit(U, (), d)
    visit.cache_clear()
    spent.cache_clear()
    ordinary.cache_clear()
    return result


def family(m):
    # Urgent first low, m-1 other lows and m high-y alternatives.
    x = [80 * m + i for i in range(m)] + [40 * m + i for i in range(m)]
    y = [20 * m - 1] + [5 * m] * (m - 1) + [80 * m] * m
    r = 30 * m
    return cells(x, y, r)


def run(times, inputs):
    out = []
    for x, y, r in [
        ([11, 13, 14, 15], [8, 10, 2, 1], 5),
        ([11, 13, 14, 15], [9, 10, 2, 1], 5),
        ([11, 12, 13, 14], [7, 8, 2, 1], 5),
        ([9, 11, 12, 13], [9, 6, 1, 1], 5),
        ([9, 10, 12, 13], [6, 6, 1, 1], 3),
    ]:
        A = cells(x, y, r)
        offers = [word(A, 1, h) for h in range(10)]
        assert offers[4][0] == prices(A, 1)[0]
        assert all(p == direct(A, 1, j)[0] for j, (p, _) in enumerate(offers))
        out.append([x, y, r, offers])
    for allow in (False, True):
        a, b = [cells(x, y, r) for x, y, r, _ in out[:2]]
        assert truthful(a, allow) == truthful(b, allow)
    rng = Random(55014)
    examples = []
    for n in range(1, 7):
        trials = 0
        for h in range(2 * n + 2):
            for f in [0, 1, 5]:
                A = [tuple(rng.randrange(32) for _ in range(3)) for _ in range(n)]
                p, _ = word(A, f, h)
                assert p == direct(A, f, h)[0]
                if h >= 2 * n - 1:
                    assert p == word(A, f, 2 * n - 1)[0]
                trials += 1
        examples.append(trials)
    records = []
    for m in range(2, 6):
        A = family(m)
        shallow = word(A, 1, 2 * m)
        tight = word(A, 1, 2 * m + 1)
        assert shallow[0] > 100 * m == tight[0]
        if m <= 3:
            assert all(
                direct(A, 1, h)[0] == u[0]
                for h, u in [(2 * m, shallow), (2 * m + 1, tight)]
            )
        records.append([m, A, shallow, tight])
    return {"controls": out, "direct": examples, "costs": records}
