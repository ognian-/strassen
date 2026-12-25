"""Four equality probes with a single lie and a newly available action."""

from functools import cache
from itertools import permutations

from ..fiftythree.inspection import price, terms


def cells(X, Y, r, rent=3):
    K = sorted(set(X))
    y = [max(b for a, b in zip(X, Y, strict=True) if a == x) for x in K]
    return tuple((a + b, a + r, b + r + rent) for a, b in zip(K, y))


def prices(A, f):
    U = tuple(range(len(A)))

    @cache
    def cost(S, spent=False, d=0):
        v = min(max(A[i][a] for i in S) for a in range(2 + spent))
        if d and len(S) > 1:
            v = min(
                v,
                f
                + min(
                    max(
                        cost((i,), spent),
                        cost(tuple(j for j in S if i != j), spent, d - 1),
                    )
                    for i in S
                ),
            )
        return v

    T = cost(U)
    groups = [[T], [], [], [], [], []]
    B = cost(U, True, 2) + f
    for i, j in permutations(U, 2):
        X = tuple(z for z in U if z != i)
        Y = tuple(z for z in U if z != j)
        Z = tuple(z for z in X if z != j)
        base = max(B, cost((i,)) + f)
        groups[1].append(max(base, cost(X) + f))
        if Z:
            late = max(base, cost(Z) + 3 * f)
            groups[2].append(max(late, cost((j,)) + 3 * f, cost(X, True) + 3 * f))
            late = max(late, cost((j,)) + 2 * f)
            groups[3].append(max(late, cost(Y, True, 1) + 2 * f, cost(X, True) + 3 * f))
            groups[4].append(max(late, cost(X, True, 1) + 2 * f, cost(Y, True) + 3 * f))
        if len(Z) == 2:
            for k, l in permutations(Z):
                groups[5].append(
                    max(
                        cost(U, True) + 3 * f,
                        cost((i,)) + f,
                        cost((j,)) + 2 * f,
                        cost((l,)) + 3 * f,
                        min(cost((k,)) + 3 * f, cost(Z) + 2 * f),
                    )
                )
    Z = [min(q) if q else None for q in groups]
    return min(t for t in Z if t is not None), Z


def direct(A, f, d=4, mode=None):
    U = (1 << len(A)) - 1

    @cache
    def recur(C, L, n, prev=-1, reply=-1):
        v = (
            min(
                max(A[i][a] for i in range(len(A)) if (C | L) >> i & 1)
                for a in range(3 if not C else 2)
            ),
            -1,
            (),
        )
        if n == d:
            return v
        for i in range(len(A)):
            if (mode == "double" and n == 1 or mode == "fixed" and n) and i != prev:
                continue
            R = [(C & m, L & m | C & ~m) for m in (1 << i, U ^ (1 << i))]
            if not all(x | y for x, y in R):
                continue
            K = []
            for j, (x, y) in enumerate(R):
                repeat = mode == "nochange" and n == 1 and i == prev and j == reply
                if repeat:
                    q = min(
                        max(A[w][z] for w in range(len(A)) if (x | y) >> w & 1)
                        for z in range(2)
                    )
                    K.append((q, -1, ()))
                else:
                    K.append(recur(x, y, n + 1, i if mode else -1, j if mode else -1))
            v = min(v, ((f if n else 0) + max(q[0] for q in K), i, tuple(K)))
        return v

    return recur(U, 0, 0)


def summary(X, Y, r, f, rent=3):
    A = cells(X, Y, r, rent)
    t = terms(X, Y, r, rent)
    four, opts = prices(A, f)
    full = direct(A, f)
    assert four == full[0]
    controls = [direct(A, f, mode=m)[0] for m in ("double", "fixed", "nochange")]
    assert direct(A, f, 3)[0] == price(t, f)
    assert controls[0] == min(q for q in opts[:3] if q is not None)
    return [X, Y, r, f, rent, A, t, price(t, f), opts, controls, full]


def truthful(A, spent):
    from fractions import Fraction as Q
    from itertools import combinations, pairwise

    def stop(S):
        return min(max(A[i][a] for i in S) for a in range(2 + spent))

    out = []
    U = tuple(range(len(A)))
    policies = [((0, stop(U)),)]
    for d in range(1, len(U)):
        for path in permutations(U, d):
            rows = [(i + 1, stop([x])) for i, x in enumerate(path)]
            rows[-1] = (d, max(rows[-1][1], stop(set(U) - set(path))))
            policies.append(tuple(rows))
        lines = set().union(*policies)
        starts = sorted(
            {Q(0)}
            | {
                Q(b - a, i - j)
                for (i, a), (j, b) in combinations(lines, 2)
                if i != j and (b - a) * (i - j) > 0
            }
        )
        pieces = []
        for l, h in pairwise([*starts, starts[-1] + 1]):
            x = (l + h) / 2
            key = lambda row, x=x: x * row[0] + row[1]
            win = min((max(P, key=key) for P in policies), key=key)
            if not pieces or pieces[-1][1:] != list(win):
                pieces.append([str(l), *win])
        out.append(pieces)
    return out


def run(times, inputs):
    pilots = [
        ([3, 8, 10], [10, 4, 1], 3),
        ([11, 13, 14, 15], [8, 10, 2, 1], 5),
        ([11, 12, 13, 14], [7, 8, 2, 1], 5),
        ([9, 11, 12, 13], [9, 6, 1, 1], 5),
        ([9, 10, 12, 13], [6, 6, 1, 1], 3),
    ]
    result = [summary(X, Y, r, 1) for X, Y, r in pilots]
    pairs = []
    for j, Y in ((1, [9, 10, 2, 1]), (2, [7, 8, 2, 2])):
        X, _, r = pilots[j]
        variant = summary(X, Y, r, 1)
        assert result[j][6:8] == variant[6:8]
        curves = [truthful(result[j][5], v) for v in (False, True)]
        assert curves == [truthful(variant[5], v) for v in (False, True)]
        assert result[j][-1][0] + 1 == variant[-1][0]
        pairs.append([j, variant, curves])
    return {"pilots": result, "pairs": pairs}
