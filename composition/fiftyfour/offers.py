"""Rebuild target multiplicities and a public metric on omission names."""

from collections import Counter
from itertools import combinations

from ..fiftythree.deadlines import match, requirements
from .common import old


def weight(x):
    return min(x.bit_count(), (x ^ 11).bit_count())


def realizer(S, T, R):
    """Emit a literal matching and the two-kernel correction for every kept item."""
    remaining = set(range(len(S)))
    ans = []
    for j, y in enumerate(T):
        if j in R:
            continue
        i = next((k for k in sorted(remaining) if S[k] ^ y in (0, 11)), None)
        if i is None:
            return None
        remaining.remove(i)
        ans.append([j, i, S[i] ^ y])
    return ans


def run(times, inputs):
    result = match(times, inputs, True)
    H, K = result["bases"]
    rows = result["rows"]
    assert H == K == [11]
    D = requirements(rows)
    assert D == old("deadlines")["obligations"] == [[4], [5], [4], [2, 5]]
    T = [rows[i][-1] for i in [0, 1]]
    assert all(r[5] == T[i % 2] for i, r in enumerate(rows))
    cost = [[[weight(x ^ y) for y in Y] for x in Y] for Y in T]
    robust = [[max(d[i][j] for d in cost) for j in range(15)] for i in range(15)]
    weights = [max(weight(Y[i]) for Y in T) for i in range(15)]
    for d in [*cost, robust]:
        assert all((d[i][j] == 0) == (i == j) for i in range(15) for j in range(15))
        assert all(
            d[i][j] <= d[i][k] + d[k][j]
            for i in range(15)
            for j in range(15)
            for k in range(15)
        )
    served = []
    for i, (*_, S, Y) in enumerate(rows):

        def norm(x):
            return min(x, x ^ 11)

        assert len(set(map(norm, Y))) == 15
        diff = Counter(map(norm, Y)) - Counter(map(norm, S))
        assert sorted(diff.elements()) == sorted(norm(Y[j]) for j in D[i])
        curves = []
        for n in range(1, 4):
            R = []
            for omitted in combinations(range(15), n):
                M = realizer(S, Y, omitted)
                assert (M is not None) == (set(D[i]) <= set(omitted))
                if M is not None:
                    R.append([omitted, M if n == 2 else None])
            curves.append(R)
        served.append([S, curves])
    assert [len(row[1][1]) for row in served] == [14, 14, 14, 1]
    return {
        "requirements": D,
        "targets": T,
        "w": weights,
        "late": cost,
        "early": robust,
        "served": served,
        "groups": [[x, y] for x, y, _ in old("deadlines")["branches"]],
    }
