"""Matching responses on integer sites, with full frequency sweeps and aliases."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form


@cache
def diagrams(m):
    """Noncrossing perfect matchings. First position is paired to 2a+1."""
    if not m:
        return ((),)
    return tuple(
        ((0, 2 * a + 1),)
        + tuple((i + 1, j + 1) for i, j in left)
        + tuple((i + 2 * a + 2, j + 2 * a + 2) for i, j in right)
        for a in range(m)
        for left in diagrams(a)
        for right in diagrams(m - 1 - a)
    )


def polynomial(sites, M, period=None):
    """Coefficients of a product of differences, optionally on a cyclic grid."""
    d = {0: 1}
    for i, j in M:
        result = Counter()
        for a, n in d.items():
            result[a + sites[i]] += n
            result[a + sites[j]] -= n
        d = {k: v for k, v in result.items() if v}
    if not period:
        return d
    reduced = Counter()
    for a, n in d.items():
        reduced[a % period] += n
    return {k: v for k, v in reduced.items() if v}


def matrix(sites, period=None):
    columns = [polynomial(sites, m, period) for m in diagrams(len(sites) // 2)]
    keys = sorted(set().union(*columns))
    if not keys:
        return Matrix.zeros(0, len(columns))
    return Matrix([[d.get(i, 0) for d in columns] for i in keys])


def smith(A):
    if not min(A.shape):
        return []
    return [abs(int(x)) for x in smith_normal_form(A, domain=ZZ).diagonal() if x]


def prefix(L, q):
    """Lower marginals and equal-sum rows on q occupied slots out of L."""
    sets = list(combinations(range(L), q))
    rows = []
    if q:
        for s in combinations(range(L), q - 1):
            rows.append([int(set(s) <= set(t)) for t in sets])
    rows.extend([int(sum(t) == k) for t in sets] for k in sorted(set(map(sum, sets))))
    return Matrix(rows)


def shift_rank(m, a):
    N = m - 1
    if a < 2 * m - 2:
        raise ValueError(a)
    return min(N * N + 1, (N * (N - 1) + a + 1) // 2)


def tag_sites(m, moved):
    """Independent labels, with all original offsets retained at smaller scale."""
    stride = sum(range(2 * m)) + 1
    return [j + (stride << moved.index(j) if j in moved else 0) for j in range(2 * m)]


def sparse_search(m):
    """Search moved sets with exact integral elimination, up to reflection."""
    archive = []
    for cost in range(2 * m - 4):
        hist = Counter()
        first = None
        for js in combinations(range(2 * m), cost):
            rev = tuple(2 * m - 1 - j for j in reversed(js))
            if rev < js:
                continue
            A = matrix(tag_sites(m, js))
            factors = smith(A)
            unit = factors.count(1)
            hist[len(factors), unit] += int(js != rev) + 1
            if first is None and unit == A.cols:
                first = js
        assert sum(hist.values()) == comb(2 * m, cost)
        archive.append(
            {
                "moved": cost,
                "rank_unit_count": [[*k, v] for k, v in sorted(hist.items())],
                "first_integral": first,
            }
        )
        if first is not None:
            break
    return archive


def modular_loss(m, M, p):
    """Dimension lost in characteristic p, on a rationally sufficient period."""
    assert M >= m * (m - 1) + 2
    u = 1
    while M % (u * p) == 0:
        u *= p
    a = max(0, m - u)
    b = m * m - M - a
    if b < 0:
        return 0
    return (b + 1) // 2 + int(b % 2 == 0 and (p == 2 or (m + 1 + a) % 2 == 0))


def cert(m):
    R = comb(m, 2) + 1
    d = tuple(range(2 * m))
    starts = Counter(sum(i for i, j in M) for M in diagrams(m))
    assert sorted(starts) == list(range(R - 1, 2 * R - 1))
    assert smith(matrix(d)) == [1] * R
    assert smith(matrix(tag_sites(m, (2 * m - 1,)))) == [1] * ((m - 1) ** 2 + 1)
    last = []
    for a in range(2 * m - 1, max(2 * m, m * (m - 1) + 2), max(1, m - 3)):
        rank = shift_rank(m, a)
        assert smith(matrix((*d[:-1], a))) == [1] * rank
        last.append([a, rank])
    aliases = []
    for M in range(2 * R - 1, m * m + 2):
        diag = smith(matrix(d, M))
        assert len(diag) == min(M // 2, R)
        if M >= 2 * R:
            for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
                assert sum(n % p == 0 for n in diag) == modular_loss(m, M, p)
        aliases.append([M, len(diag), [n for n in diag if n > 1]])
    return {
        "pairs": m,
        "multiplicities": [v for _, v in sorted(starts.items())],
        "free_terminal": (m - 1) ** 2 + 1,
        "period_rank_nonunits": aliases,
        "terminal_rank": last,
    }


def run(times, inputs):
    stack = []
    for L in range(1, 7):
        for q in range(L + 1):
            factors = smith(prefix(L, q))
            if L <= 5:
                assert factors == [1] * comb(L, q)
            stack.append([L, q, comb(L, q), factors])
    examples = {}
    for m in range(3, 6):
        result = sparse_search(m)
        moved = result[-1]["first_integral"]
        # Realize the same independent classes in order by small shifts divisible by six.
        h = 4 * ((2048 + m - 1) // m)
        stride = 6 * (h // (2 ** (len(moved) + 4)))
        offsets = [
            h * i + (stride << moved.index(i) if i in moved else 0)
            for i in range(2 * m)
        ]
        A = matrix(offsets)
        assert smith(A) == [1] * A.cols and all(
            (v - i * h) % 6 == 0 for i, v in enumerate(offsets)
        )
        examples[m] = {"by_size": result, "step": h, "integral_offsets": offsets}
    return {
        "prefix_lower_sums": stack,
        "progressions": [cert(m) for m in range(2, 7)],
        "arbitrary": examples,
    }
