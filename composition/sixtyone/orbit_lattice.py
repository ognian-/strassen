"""Marked periods, the intersection lattice and bounded norm-four census."""

from collections import Counter
from itertools import combinations
from math import isqrt, lcm

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from ..fiftynine.addressjets import old
from .horizons import emit
from .orbit import A


def index(r, c):
    return (22 * r + 12 * c) % 33


CORNERS = tuple(index(i, j) for i in range(2) for j in range(10))


def forms():
    E = np.zeros((33, 20), dtype=np.int64)
    for r in range(2):
        for c in range(10):
            for i, j, z in ((r, c, 1), (r, 10, -1), (2, c, -1), (2, 10, 1)):
                E[index(i, j), 10 * r + c] = z
    assert np.array_equal(E[list(CORNERS)], np.eye(20, dtype=np.int64))
    W = np.eye(33, dtype=np.int64)
    for a in A:
        W -= np.roll(W, 7 * a % 33, axis=0)
    assert np.array_equal(W.T, W)
    assert np.array_equal(W @ (12 * E - W @ E), 3 * E)
    H = E.T @ (12 * E - W @ E)
    assert not (H % 3).any()
    G = H // 3
    assert not (np.diag(G) % 2).any()
    return E, W, G


def smith(A):
    return list(
        map(abs, map(int, smith_normal_form(Matrix(A.tolist()), domain=ZZ).diagonal()))
    )


def ldl(G):
    """Integer pivots for the exact sum of squares."""
    n = len(G)
    H = G.tolist()
    old = 1
    triangle = []
    for i in range(n):
        d = H[i][i]
        assert d > 0
        triangle.append((d, d * old, H[i][i + 1 :]))
        for j in range(i + 1, n):
            for k in range(i + 1, n):
                num = H[j][k] * d - H[j][i] * H[i][k]
                assert num % old == 0
                H[j][k] = num // old
        old = d
    return triangle


def basis(E, W):
    # This integer presentation has Gram 36G. Reduction only changes basis.
    H = np.concatenate([12 * E - W @ E, E, E, E]).T
    _, U = Matrix(H.tolist()).lll_transform()
    assert abs(U.det()) == 1
    assert max(map(abs, U)) < 100
    return np.array(U.tolist(), dtype=np.int64).T


def ball(G, U):
    H = U.T @ G @ U
    n = len(H)
    triangle = ldl(H)
    scale = lcm(*(q for d, q, r in triangle))
    data = [(d, scale // q, r) for d, q, r in triangle]
    x = [0] * n
    words = []

    def visit(i, budget):
        d, rate, r = data[i]
        mid = sum(a * b for a, b in zip(r, x[i + 1 :]))
        rad = isqrt(budget // rate)
        for t in range(-((mid + rad) // d), (rad - mid) // d + 1):
            x[i] = t
            if i:
                visit(i - 1, budget - rate * (mid + d * t) ** 2)
            else:
                words.append(x[:])

    visit(n - 1, 4 * scale)
    assert max(max(map(abs, x)) for x in words) < 1000
    return np.array(words, dtype=np.int64) @ U.T


def orbit(e):
    return {
        tuple(sign * n for n in row)
        for step in (1, 16, 25, 4, 31)
        for base in [tuple(e[step * j % 33] for j in range(33))]
        for r in range(33)
        for row in [base[r:] + base[:r]]
        for sign in (-1, 1)
    }


def cyclic(e):
    return np.array(
        [[e[(j - i) % 33] for i in range(20)] for j in CORNERS], dtype=np.int64
    )


def census(E, W, G, stock):
    U = basis(E, W)
    points = ball(G, U)
    assert np.abs(points).max() < 100
    norms = (points * (points @ G)).sum(1)
    low = sorted(Counter(norms.tolist()).items())
    assert len(set(map(tuple, points))) == len(points)
    assert low == [(0, 1), (4, 12540)]
    words = {tuple(a) for a in (points[norms > 0] @ E.T).tolist()}
    groups = []
    by_type = Counter()
    same_index = set()
    while words:
        e = min(words)
        collection = orbit(e)
        assert collection <= words
        words -= collection
        diagonal = smith(cyclic(e))
        defect = tuple(x for x in diagonal if x != 1)
        groups.append([e, len(collection), defect])
        by_type[defect] += len(collection)
        if defect == (3,) * 5:
            same_index |= collection
    assert stock == same_index
    return {
        "norms": low,
        "orbit_representatives": groups,
        "nonunits_and_population": sorted(by_type.items()),
    }


def period(u):
    """Tr(Psi u zeta^(19j)) from a polynomial numerator and denominator."""
    f, d = u

    def trace(i):
        return (2 if not i % 3 else -1) * (10 if not i % 11 else -1)

    c = [sum(x * trace(i + j) for i, x in enumerate(f)) for j in range(33)]
    for x in A[:5]:
        c = [c[j] - c[(j - x) % 33] for j in range(33)]
    assert not any(t % d for t in c)
    return np.array([c[19 * j % 33] // d for j in range(33)], dtype=np.int64)


def scrolls(E, W):
    data = old(61, "scroll_normal")
    a, b = [period(record["u"]) for record in data["families"]]
    assert all(np.array_equal(E @ w[list(CORNERS)], w) for w in (a, b))

    def form(x, y):
        f = int(x @ (12 * y - W @ y))
        assert not f % 3
        return f // 3

    for v, item in zip((a, b), data["families"]):
        assert [form(v, np.roll(v, 7 * k)) for k in range(33)] == item["gram"]
        assert smith(cyclic(v)) == [1] * 15 + [3] * 5
    assert [form(a, np.roll(b, 7 * k)) for k in range(33)] == data["cross"]
    assert smith(np.column_stack([cyclic(a), cyclic(b)])) == [1] * 20
    signed = []
    for r in range(33):
        for s in (-1, 1):
            v = a + s * np.roll(b, r)
            h = form(v, v)
            d = smith(cyclic(v))
            if d == [1] * 20:
                signed.append([r, s, h])
    v = a - np.roll(b, 14)
    assert [14, -1, 4] in signed
    inverse = Matrix(cyclic(v).tolist()).inv()
    assert all(x.is_Integer for x in inverse)
    B = np.array(inverse.tolist(), dtype=np.int64)
    assert np.array_equal(np.column_stack([np.roll(v, i) for i in range(20)]) @ B, E)
    stock = orbit(a.tolist()) | orbit(b.tolist())
    return {
        "readings": [a.tolist(), b.tolist()],
        "by_sign_shift_and_rotation": len(stock),
        "working_shift_sign_norm": signed,
        "norm_four_generator": v.tolist(),
        "max_coefficient": int(abs(B).max()),
        "first_rectangle": B[:, 0].tolist(),
    }, stock


def forest(edges):
    labels = list(range(14))
    for j in edges:
        x, y = labels[j % 3], labels[3 + j % 11]
        if x == y:
            return False
        labels = [x if z == y else z for z in labels]
    return True


def erasures():
    missing = [
        tuple(range(20, 33)),
        tuple(
            sorted(
                index(i, j) for i in range(3) for j in range(11) if (i == 2) ^ (j == 10)
            )
        ),
        (0,),
        (),
    ]
    rows = []
    for d, base in enumerate(missing):
        count = 0
        for lost in combinations([i for i in range(33) if i not in base], d):
            assert forest(base + lost)
            count += 1
        rows.append([d, 33 - len(base), base, count])
    assert not forest((index(0, 0), index(0, 1), index(1, 0), index(1, 1)))
    return rows


def run():
    E, W, G = forms()
    V = E.T @ E
    assert smith(G) == [1] * 18 + [11] * 2
    assert smith(V) == [1] * 10 + [3] * 8 + [33] * 2
    d = int(Matrix(G.tolist()).det())
    assert d == 121
    # Compare pullback coordinates to the original character before quotienting.
    M = np.zeros((6, 6), dtype=np.int64)
    for i in range(5):
        M[i, i] = 2
        M[i, (i + 1) % 5] = 1
    M[5, 5] = 3
    chart = 33 * Matrix(M.tolist()).inv()
    assert all(x.is_Integer for x in chart)
    B = np.array(chart.tolist(), dtype=np.int64)
    assert int(Matrix(M.tolist()).det()) == 99
    assert np.array_equal(B @ M, np.eye(6, dtype=np.int64) * 33)
    assert np.array_equal(np.array([2, 1, 1, 1, 2, 2]) @ B, np.array(A))
    assert np.array_equal(B.sum(1), np.array([11] * 6))
    scroll, stock = scrolls(E, W)
    return {
        "corners": CORNERS,
        "intersection_first_column": W[:, 0].tolist(),
        "normalized_gram": G.tolist(),
        "measurement_smith": smith(V),
        "normalized_smith": smith(G),
        "normalized_det": d,
        "pullback_degree": 33**4,
        "actual_det": d * 33**80,
        "chart": B.tolist(),
        "erasures": erasures(),
        "two_families": scroll,
        "census": census(E, W, G, stock),
    }


if __name__ == "__main__":
    emit(run)
