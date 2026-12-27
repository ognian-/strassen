"""LV assessment only. Compare the spatial and label restrictions on integer rays."""

from itertools import combinations, product
from math import comb, factorial, prod

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from ..campaign28 import render
from ..liv_pilot.branches import reduce_rows
from ..liv_pilot.shells import index, point


def chart(r, s, t):
    """Integer site on side s. t=0 is the extra left endpoint for seam tests."""
    x, y = r, t - r
    for _ in range(s):
        x, y = -y, x
    return (x, y), (2 * r - 1) ** 2 + 2 * s * r + t


def shear_boundary(r, sign=1):
    """Four directed edges with the counter unwrapped at the closing edge."""
    D = sp.zeros(8)
    for i in range(4):
        T = sp.eye(2)
        if i == 3:
            T[0, 1] = sign * 8 * r
        j = (i + 1) % 4
        D[2 * i : 2 * i + 2, 2 * i : 2 * i + 2] = -T
        D[2 * i : 2 * i + 2, 2 * j : 2 * j + 2] = sp.eye(2)
    return D


def smith(A):
    return [abs(int(x)) for x in smith_normal_form(A, domain=sp.ZZ).diagonal()]


def positions():
    sites = 0
    for r in range(1, 65):
        for s in range(4):
            for t in range(1, 2 * r + 1):
                p, n = chart(r, s, t)
                assert p == point(n) and index(*p) == n
                sites += 1
            q, m = chart(r, (s + 1) % 4, 0)
            assert p == q and n - m == (8 * r if s == 3 else 0)
    seam = {}
    for r in (1, 2, 3, 5, 16):
        D = shear_boundary(r)
        assert smith(D) == smith(shear_boundary(r, -1)) == [1] * 6 + [8 * r, 0]
        seam[str(r)] = smith(D)
    return {"radii": [1, 64], "sites": sites, "seam_smith": seam}


def newton(d, h):
    """Use physical dilation and independently check each product column."""
    length = 8 * d
    labels = []
    for j in range(1, length + 1):
        x, y = point((2 * d - 1) ** 2 + j)
        n = index(h * x, h * y)
        assert point(n) == (h * x, h * y)
        assert n == 1 + 4 * (d * h) ** 2 + (j - 4 * d) * h
        labels.append(n)
    diagonal = [factorial(k) * h**k for k in range(length)]
    for j, n in enumerate(labels):
        column = 1
        for k, m in enumerate(labels):
            assert column == comb(j, k) * diagonal[k]
            column *= n - m
    return labels, diagonal


def corner(d):
    """A piecewise polynomial passes every proper selection of positions."""
    m = 8 * d
    j = 2 * d - 1
    h = 1 << (m - 1)
    labels, diagonal = newton(d, h)
    F = factorial(m - 1)
    readings = [
        F * max(0, sum(point(n)) - (2 * d - 1) * h) * h ** (m - 3) for n in labels
    ]
    assert readings[j] == F * h ** (m - 2) and sum(readings) == readings[j]
    for omitted in range(m):
        if omitted == j:
            continue
        roots = [i for i in range(m) if i not in (omitted, j)]
        denominator = prod(j - i for i in roots)
        assert F % denominator == 0
        assert (
            F // denominator * prod(labels[j] - labels[i] for i in roots) == readings[j]
        )
    difference = sum(
        (-1) ** (m - 1 - i) * comb(m - 1, i) * u for i, u in enumerate(readings)
    )
    assert difference % diagonal[-1] != 0
    return [m, h, comb(m - 1, j)]


def dilations():
    count = 0
    for d, h in product(range(1, 9), (1, 2, 3, 7)):
        labels, _diag = newton(d, h)
        count += len(labels) ** 2
    # The six-address comparison changes the starting label but keeps spacing.
    panels = 0
    for k in range(1, 9):
        r = 3 * k
        for a in range(1, 4 * k + 1):
            labels = [(2 * r - 1) ** 2 + a + 4 * k * i for i in range(6)]
            assert all(max(map(abs, point(n))) == r for n in labels)
            V = sp.Matrix([[n**j for j in range(6)] for n in labels])
            assert smith(V) == [factorial(j) * (4 * k) ** j for j in range(6)]
            panels += 1
    return {
        "base_radii": [1, 8],
        "scales": [1, 2, 3, 7],
        "newton_entries": count,
        "six_address_k": [1, 8],
        "six_address_lists": panels,
        "corner_size_scale_obstruction": [corner(d) for d in range(1, 9)],
    }


def midpoints(r):
    return [chart(r, s, r) for s in range(4)]


def integer_readings():
    sites = midpoints(5)
    labels = [n for _, n in sites]
    spatial = tuple(x * x for (x, _), _ in sites)
    assert labels == [86, 96, 106, 116] and spatial == (25, 0, 25, 0)
    V = sp.Matrix([[n**j for j in range(4)] for n in labels])
    assert smith(V) == [1, 10, 200, 6000]
    # The first three Newton terms have coefficient periods 125,25,5.
    image = {
        tuple(
            (a + b * (n - labels[0]) + c * (n - labels[0]) * (n - labels[1])) % 125
            for n in labels
        )
        for a, b, c in product(range(125), range(25), range(5))
    }
    triples = [
        {tuple(row[i] for i in I) for row in image} for I in combinations(range(4), 3)
    ]
    A, B, C, D = triples
    # All four residues must coincide mod 5 even for pair agreement.
    passing = sum(
        (a, b, d) in B and (a, c, d) in C and (b, c, d) in D
        for a, b, c in A
        for d in range(a % 5, 125, 5)
    )
    assert (len(image), passing) == (5**6, 5**7)
    assert spatial not in image
    assert all(
        tuple(spatial[i] for i in I) in T
        for I, T in zip(combinations(range(4), 3), triples, strict=True)
    )
    return {
        "points": [list(p) for p, _ in sites],
        "labels": labels,
        "x_squared": list(spatial),
        "smith": smith(V),
        "modulus": 125,
        "joint": len(image),
        "all_triples": passing,
        "third_difference": spatial[3] - 3 * spatial[2] + 3 * spatial[1] - spatial[0],
    }


def bases(k):
    rays = midpoints(1)
    spatial = sp.Matrix(
        [
            [x**i * y**j for i in range(k + 1) for j in range(k + 1 - i)]
            for (x, y), _ in rays
        ]
    )
    label = sp.Matrix([[(n - 5) ** i for i in range(k + 1)] for _, n in rays])
    return spatial, label


def restrictions():
    dims = []
    for k in range(5):
        A, B = bases(k)
        a, b, c = (t.rank() for t in (A, B, A.row_join(B)))
        assert [a, b, c] == [
            len(
                reduce_rows(
                    [[int(v) % 5 for v in column] for column in t.T.tolist()], 5
                )
            )
            for t in (A, B, A.row_join(B))
        ]
        dims.append([a, b, c, a + b - c])
    defects = [sum(4 - d for d in col) for col in zip(*dims)]
    assert defects == [4, 6, 3, 7]

    # Degreewise independent coefficient channels for the first three orders.
    J = sp.Matrix([[-1, 1, -1], [-1, -3, 3], [2, 0, 0], [-1, 1, -1]])
    S = sp.Matrix([[-1, 0, 0, 1]])
    v = sp.Matrix([0, 1, 1])
    assert (S * J).is_zero_matrix and (J * v).is_zero_matrix
    measurements = []
    for which, k, y, w in (
        (1, 2, [1, 0, 1, 0], [-1, 3, -3, 1]),
        (0, 1, [-3, -1, 1, 3], [1, -1, 1, -1]),
    ):
        y, w = sp.Matrix(y), sp.Matrix(w)
        M = bases(k)[which]
        assert M.rank() == 3 and (w.T * M).is_zero_matrix
        assert bases(k)[1 - which].row_join(y).rank() == bases(k)[1 - which].rank()
        residual = w * (w.dot(y) / w.dot(w))
        assert M.row_join(y - residual).rank() == 3
        norm = residual.dot(residual)
        E = sp.diag(*(bases(j)[which] for j in range(3)))
        for d in (J, S):
            left = sp.kronecker_product(sp.eye(E.rows), d)
            right = sp.kronecker_product(sp.eye(E.cols), d)
            assert (
                left * sp.kronecker_product(E, sp.eye(d.cols))
                == sp.kronecker_product(E, sp.eye(d.rows)) * right
            )
        measurements.append(
            {
                "receiver": ["spatial", "label"][which],
                "degree": k,
                "functional": list(map(int, w)),
                "pairing": int(w.dot(y)),
                "squared": str(norm),
                "tensor_squared": str(norm * v.dot(v)),
                "trace_rank": E.rank(),
            }
        )
    return {
        "columns": ["spatial", "label", "sum", "intersection"],
        "dimensions": dims,
        "defects": defects,
        "trace": measurements,
    }


def run():
    return {
        "chart": positions(),
        "dilations": dilations(),
        "radius_five": integer_readings(),
        "rays": restrictions(),
    }


if __name__ == "__main__":
    print(render(run()))
