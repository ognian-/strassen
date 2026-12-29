"""Bounds for rotated real readings of local Euler coefficients.

Search over the continuum using strict difference constraints between pairs.
All distances are in units of 1/(K*lcm(1,...,D)) in a test of spacing > 1/K.
"""

from bisect import bisect_right
from fractions import Fraction
from itertools import combinations, pairwise
from math import gcd, lcm

from sympy import Matrix, cancel, expand, prod, symbols

LIMIT = 64


def threshold(s, d):
    """First regular polygon with nonzero separation at every required power."""
    for k in range(max(s, d + 1), (s - 1) * d + 2):
        if all(k // gcd(k, a) >= s for a in range(1, d + 1)):
            return k
    raise AssertionError


def windows(d, k):
    """Admissible differences by Farey neighbours."""
    m = lcm(*range(1, d + 1))
    u = sorted({Fraction(i, a) for a in range(1, d + 1) for i in range(a + 1)})
    segments = []
    for f, g in pairwise(u):
        x, p = f.numerator, f.denominator
        y, q = g.numerator, g.denominator
        assert p * y - q * x == 1 and p + q > d
        if p + q < k:
            segments.append(((x * k + 1) * (m // p), (y * k - 1) * (m // q)))
    return m, segments


def frames(s, m, w):
    """After translating one shift to 0, assign all other shifts to narrow windows."""
    assert all(0 < b - a <= m for a, b in w)
    ends = [b for a, b in w]

    def meets(lo, hi):
        i = bisect_right(ends, lo)
        return i < len(w) and w[i][0] < hi

    graph = [
        sum(1 << j for j, (a, b) in enumerate(w) if i < j and meets(a - r, b - l))
        for i, (l, r) in enumerate(w)
    ]

    def extend(candidates, chosen):
        if len(chosen) == s - 1:
            yield chosen
            return
        while candidates.bit_count() + len(chosen) >= s - 1:
            i = (candidates & -candidates).bit_length() - 1
            yield from extend(candidates & graph[i], chosen + [w[i]])
            candidates ^= 1 << i

    yield from extend((1 << len(w)) - 1, [])


def add_interval(bounds, i, j, lo, hi):
    """Add lo < x[j] - x[i] < hi to a closed matrix of strict upper bounds.

    Each new shortest path uses the added edge at most once. A repeated
    vertex could be dropped since every cycle has strictly positive cost.
    """
    if lo >= bounds[i][j] or hi <= -bounds[j][i] or not lo < hi:
        return None
    if hi >= bounds[i][j] and -lo >= bounds[j][i]:
        return bounds
    B = [a.copy() for a in bounds]
    n = len(B)
    for a, b, w in ((i, j, hi), (j, i, -lo)):
        if w >= B[a][b]:
            continue
        assert w + B[b][a] > 0
        for p in range(n):
            dist = B[p][a] + w
            if dist >= B[p][b]:
                continue
            for q in range(n):
                if p != q:
                    B[p][q] = min(B[p][q], dist + B[b][q])
    return B


def exclusion(s, d, k):
    """Rule out any real angles beating the regular k-gon at this pair of sizes."""
    assert k > max(s, d + 1)
    m, w = windows(d, k)
    root = [
        [m * ((k if i < j else 0) - (i - j) % s) for j in range(s)] for i in range(s)
    ]
    edges = list(combinations(range(s), 2))
    stats = {
        "s": s,
        "D": d,
        "k": k,
        "intervals": len(w),
        "frames": 0,
        "nodes": 0,
        "closed": 0,
    }

    def reject(B, remaining):
        stats["nodes"] += 1
        while remaining:
            smallest = len(w) + 1
            for z, (i, j) in enumerate(remaining):
                cand = [(x, y) for x, y in w if x < B[i][j] and y > -B[j][i]]
                if not cand:
                    stats["closed"] += 1
                    return
                if len(cand) < smallest:
                    smallest = len(cand)
                    choice = i, j, z, cand
                    if smallest == 1:
                        break
            i, j, z, cand = choice
            remaining = remaining[:z] + remaining[z + 1 :]
            if len(cand) > 1:
                for lo, hi in cand:
                    child = add_interval(B, i, j, lo, hi)
                    if child is not None:
                        reject(child, remaining)
                return
            B = add_interval(B, i, j, *cand[0])
            assert B is not None
        raise AssertionError(("strictly feasible", s, d, k, B))

    if d >= s and all(b - a <= m for a, b in w):
        for frame in frames(s, m, w):
            stats["frames"] += 1
            B = root
            for j, (lo, hi) in enumerate(frame, 1):
                B = add_interval(B, 0, j, lo, hi)
                if B is None:
                    break
            if B is not None:
                reject(B, edges)
    else:
        reject(root, edges)
    return stats


def frontier(limit):
    """Upper and lower bounds are monotone in both arguments."""
    T = {(s, d): threshold(s, d) for s in range(2, limit + 1) for d in range(1, limit)}
    corners = []
    counts = {"spacing": 0, "next": 0, "inherited": 0, "interval": 0}
    for (s, d), k in sorted(T.items()):
        n = max(s, d + 1)
        assert k >= n
        assert min((i * j) % k for i in range(1, s) for j in range(1, d + 1)) > 0
        assert max(T.get((s - 1, d), 0), T.get((s, d - 1), 0)) <= k
        if k == n:
            counts["spacing"] += 1
        elif k == n + 1:
            counts["next"] += 1
        elif k in (T.get((s - 1, d)), T.get((s, d - 1))):
            counts["inherited"] += 1
        else:
            corners.append(exclusion(s, d, k))
            counts["interval"] += 1
    assert sum(counts.values()) == (limit - 1) ** 2
    return {"limit": limit, "counts": counts, "corners": corners}


def newton(values):
    coeff = [1]
    for j in range(1, len(values) + 1):
        a = -sum(coeff[j - i] * values[i - 1] for i in range(1, j + 1))
        assert a % j == 0
        coeff.append(a // j)
    return coeff


def arithmetic():
    # Test the resolvent identity for a formal zero and the local norm sum
    # independently of the continuous packing computation.
    x, z, r = symbols("x z r")
    g = 1 / (x - z)
    interp = ((x + r) * g.subs(x, r) + (r - x) * g.subs(x, -r)) / (2 * r)
    assert cancel((g - interp) / (r**2 - x**2) - g / (r**2 - z**2)) == 0
    places = [
        (1, Matrix([[2, 1], [0, 2]])),
        (2, Matrix([[1, 2], [-1, 0]])),
        (3, Matrix([[-2]])),
    ]
    degree = sum(f * M.rows for f, M in places)
    values = [
        sum(f * (M ** (a // f)).trace() for f, M in places if a % f == 0)
        for a in range(1, degree + 1)
    ]
    direct = expand(prod((Matrix.eye(M.rows) - x**f * M).det() for f, M in places))
    assert newton(values) == [direct.coeff(x, j) for j in range(degree + 1)]
    assert expand((1 - x * z) * (1 + x * z)) == 1 - x**2 * z**2
    return {
        "degree": degree,
        "moments": list(map(int, values)),
        "inverse": list(map(int, newton(values))),
    }


def run():
    return {"symbolic": arithmetic(), "bounds": frontier(LIMIT)}
