"""Finite configurations in the Gaussian three-reading proof.

Coordinates are independent exponents (X,Y,Z,W). We keep the signed
cofactor polynomial distinct from the projection of its vertex set.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from .chambers import det
from .thin import ZERO, cofactors

X, Y, Z, W = [tuple(int(i == j) for j in range(4)) for i in range(4)]
S, T = (ZERO, X, Z), (ZERO, Y, W)
V = cofactors()


def add(a, b):
    return tuple(i + j for i, j in zip(a, b, strict=True))


def sub(a, b):
    return tuple(i - j for i, j in zip(a, b, strict=True))


def basis(rows):
    a = [list(map(Fraction, x)) for x in rows]
    at = 0
    for j in range(4):
        k = next((k for k in range(at, len(a)) if a[k][j]), None)
        if k is None:
            continue
        a[k], a[at] = a[at], a[k]
        v = a[at] = [y / a[at][j] for y in a[at]]
        for k, r in enumerate(a):
            if k != at:
                a[k] = [y - r[j] * z for y, z in zip(r, v, strict=True)]
        at += 1
    assert all(not any(r) for r in a[at:])
    return tuple(tuple(r) for r in a[:at])


def quotient(a, x):
    for v in a:
        j = next(i for i, t in enumerate(v) if t)
        x = tuple(y - x[j] * z for y, z in zip(x, v, strict=True))
    assert all(i == int(i) for i in x)
    return tuple(map(int, x))


def displacements(a, b):
    return Counter(sub(x, y) for x, y in product(a, b))


def signed(p, k):
    q = Counter()
    for x, n in p.items():
        q[quotient(k, x)] += n
    return {x: n for x, n in q.items() if n}


def identifications():
    out = []
    for axis, triangle in enumerate((S, T)):
        for i, j in combinations(range(3), 2):
            k = 3 - i - j
            plane = basis([sub(triangle[i], triangle[j])])
            u, v = (S[i], T[k]) if axis == 0 else (S[k], T[i])
            p = [signed(q, plane) for q in V]
            assert len(p[3]) == 4
            # Cofactor after identifying two test coordinates.
            for r, t, c in zip(p, [add(u, v), v, u, ZERO], [1, -1, -1, 1], strict=True):
                assert r == {quotient(plane, add(x, t)): c * n for x, n in p[3].items()}
            out.append((axis, i, j, u, v))
    return out


def matching_kernels(p):
    pos = sorted(x for x, n in p.items() if n == 1)
    neg = sorted(x for x, n in p.items() if n == -1)
    assert len(pos) == len(neg) == 3
    return [
        basis([sub(x, y) for x, y in zip(pos, perm, strict=True)])
        for perm in permutations(neg)
    ]


def triangles():
    k, l = map(matching_kernels, V[:2])
    assert len(set(k)) == len(set(l)) == 6
    shared = {basis([X, Z]), basis([Y, W])}
    shared.update(
        basis([sub(S[i], S[j]), sub(T[i], T[j])]) for i, j in combinations(range(3), 2)
    )
    assert set(k) & set(l) == shared
    matches = []
    for b in k:
        assert len(b) == 2
        a, c = [{quotient(b, x) for x in p} for p in V[:2]]
        assert len(a) == 3
        align = sorted(
            x for x, n in displacements(a, c).items() if n == 3 and len(c) == 3
        )
        assert bool(align) == (b == basis([X, Z]))
        matches.append(
            {
                "kernel": [[int(i) for i in r] for r in b],
                "sizes": [len(a), len(c)],
                "equal_by_translation": align,
            }
        )
    # Coefficients in the three actual columns, not only the pairing.
    for i, t in enumerate([add(Y, W), W, Y]):
        u, v = [(X, Z), (Z, ZERO), (ZERO, X)][i]
        p = {add(t, u): 1, add(t, v): -1}
        for e, w in p.items():
            assert V[1][e] == w and V[0][add(e, S[i])] == -w
    return matches


def lines():
    # Directions having a collision in each of the two six-cell sets.
    a, b = [{basis([sub(x, y)]) for x, y in combinations(p, 2)} for p in V[:2]]
    assert len(a) == len(b) == 15
    assert a & b == {
        basis([sub(x, y)]) for triangle in [S, T] for x, y in combinations(triangle, 2)
    }
    out = []
    for j in (0, 1):
        p, q = [{t[:j] + t[j + 1 :] for t in w} for w in V[:2]]
        assert len(p) == len(q) == 5
        shifts = [t for t, n in displacements(p, q).items() if n >= 4]
        assert shifts == [(0, j, 0)]
        q = {add(y, shifts[0]) for y in q}
        r = p | q
        strong = sorted(t for t, n in displacements(r, r).items() if any(t) and n >= 3)
        assert strong == ([(0, -1, 0), (0, 1, 0)] if j == 0 else [])
        assert p - q == [{(1, 1, 0)}, {(1, 0, 1)}][j]
        assert q - p == [{(1, 0, 0)}, {(0, 2, 1)}][j]
        out.append(
            {
                "deleted": "XY"[j],
                "translate": shifts[0],
                "rectangle": sorted(p & q),
                "extra": [sorted(p - q), sorted(q - p)],
                "triple_differences": strong,
            }
        )
    return out


def grids():
    rows = []
    for y, w in [(1, 1), (0, 1), (1, 0)]:
        holes = [
            sorted(
                (x, z) for x, z in product(range(2), repeat=2) if (x, y, z, w) not in p
            )
            for p in V[:2]
        ]
        rows.append({"yw": [y, w], "missing_xz": holes})
    assert rows[0]["missing_xz"] == [[(0, 0), (1, 1)]] * 2
    assert rows[1]["missing_xz"] == [[(0, 0), (0, 1)], [(1, 0), (1, 1)]]
    return rows


def boxes():
    pairs = [((0, x, y), (1, 1 - x, 1 - y)) for x, y in product(range(2), repeat=2)]
    volumes = Counter()
    for a in product(*pairs):
        n = abs(det([[*r, 1] for r in a]))
        faces = [i for i in range(3) if len({r[i] for r in a}) == 1]
        assert (n == 0) == bool(faces)
        volumes[n] += 1
    # In the 3-cube solve the vanishing projections by extending the origin.
    vertices = list(product([0, 1], repeat=3))
    solutions = []
    for tail in product((-1, 1), repeat=7):
        a = dict(zip(vertices, (1, *tail), strict=True))
        if all(
            a[x] == -a[x[:i] + (1,) + x[i + 1 :]]
            for x in vertices
            for i in range(3)
            if x[i] == 0
        ):
            solutions.append(a)
    assert solutions == [{x: (-1) ** sum(x) for x in vertices}]
    return {
        "tetrahedron_normalized_volumes": dict(sorted(volumes.items())),
        "normalized_patterns": len(solutions),
    }


def marginals():
    # A primary observer cannot in general recover joint tags.
    left, right = (0, 1), (3, 4)
    for n in (2, 3):
        assert Counter(x % n for x in left) == Counter(x % n for x in right)
    assert Counter(left) != Counter(right)

    # A rectangular interchange preserves the two marginals. A first
    # moment sees it after moving one cell off the affine rectangle.
    def moment(p):
        return sub(add(p[0], p[3]), add(p[1], p[2]))

    a = moment([ZERO, X, Y, add(X, Y)])
    b = moment([ZERO, X, Y, add(add(X, Y), Z)])
    assert a == ZERO and b == Z
    return {"tags": [left, right], "affine_moment": a, "perturbed_moment": b}


def run():
    return {
        "projections": identifications(),
        "opposite_sign_matchings": triangles(),
        "rank_2_6": lines(),
        "grids": grids(),
        "box": boxes(),
        "marginals": marginals(),
    }
