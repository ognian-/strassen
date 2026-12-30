"""Integral incidence checks at the first two projective thresholds."""

from collections import Counter
from itertools import product

from .norms import colors


def plane(p):
    points = [(1, i, j) for i, j in product(range(p), repeat=2)]
    points += [(0, 1, j) for j in range(p)] + [(0, 0, 1)]
    lines = [
        [k for k, x in enumerate(points) if sum(a * b for a, b in zip(x, y)) % p == 0]
        for y in points
    ]
    assert all(len(line) == p + 1 for line in lines)
    counts = Counter(pair for c in lines for pair in product(c, repeat=2))
    assert all(
        counts[i, j] == (p + 1 if i == j else 1)
        for i, j in product(range(len(points)), repeat=2)
    )
    return points, lines


def det(x):
    """Integer determinant with fraction-free forward elimination."""
    n = len(x)
    assert all(len(r) == n for r in x) and n > 0
    a = [list(r) for r in x]
    sign = last = 1
    for j in range(n - 1):
        if not a[j][j]:
            k = next((k for k in range(j + 1, n) if a[k][j]), None)
            if k is None:
                return 0
            a[k], a[j] = a[j], a[k]
            sign = -sign
        pivot = a[j][j]
        for k in range(j + 1, n):
            for i in range(j + 1, n):
                z, rem = divmod(a[k][i] * pivot - a[k][j] * a[j][i], last)
                assert rem == 0
                a[k][i] = z
        last = pivot
    return sign * a[-1][-1]


def verify(p, q, rows):
    """Delete actual rows. Test a square minor for every projective line."""
    variables = list(dict.fromkeys(x for _, _, d in rows for x in d))
    assert len(rows) == len(variables) + p + 1
    points, lines = plane(p)
    counts = Counter((k, l) for k, l, _ in rows)
    assert counts == Counter(
        {
            **{(p, i): 1 for i in range(len(points))},
            **{(q, i): p + 1 for i in range(q + 1)},
        }
    )
    assert all(abs(n) == 1 for _, _, d in rows for n in d.values())

    def remove(prime, labels):
        a = [
            [d.get(v, 0) for v in variables]
            for k, l, d in rows
            if k != prime or l not in labels
        ]
        return abs(det(a))

    prime = [remove(p, c) for c in lines]
    other = [remove(q, [l]) for l in range(q + 1)]
    assert all(x % q for x in prime) and other == [1] * (q + 1)
    return {
        "p": p,
        "q": q,
        "variables": len(variables),
        "forced": len(rows),
        "plane_minors": prime,
        "other_minors": other,
    }


def binary(q, balanced):
    letters = "UVXYWZHR"
    ends = ["AC", "AD", "BC", "BD", "AE", "BE", "CD", "EO"]
    # U,V,Y,Z,X,W,R correspond to 100,101,010,011,110,111,001.
    points, _ = plane(2)
    point = dict(zip("UVYZXWR", [4, 5, 2, 3, 6, 7, 1]))
    assignment = {i: [] for i in letters}
    for path, bits in point.items():
        v = tuple((bits >> j) & 1 for j in (2, 1, 0))
        assignment[path].append((2, points.index(v)))
    initial = ["UVH"] * 4 if balanced else ["VXH", "UVH", "UXY", "UVX"]
    for l, triple in enumerate(initial + ["UVH"] * (q - 3)):
        for path in triple:
            assignment[path].append((q, l))
    rows = []
    for path, (a, b) in zip(letters, ends):
        last = len(assignment[path]) - 1
        for i, (p, l) in enumerate(assignment[path]):
            # Opposite signs at internal vertices, + at all endpoints except Z at E.
            row = {a: 1} if i == 0 else {(path, i): -1}
            if i < last:
                row[path, i + 1] = 1
            elif b != "O":
                row[b] = -1 if path == "Z" else 1
            rows.append((p, l, row))
    slots = colors(rows)
    assert slots[1] - slots[0] == (0 if balanced else 2)
    return {
        **verify(2, q, rows),
        "ranks": slots,
        "lengths": [len(assignment[i]) for i in letters],
    }


TERNARY = [
    (1, 1, 0, 0),
    (0, 0, 1, 0),
    (0, 1, 0, 0),
    (0, 1, -1, 0),
    (0, 1, 1, 0),
    (1, 0, 0, 1),
    (0, 0, 0, 1),
    (1, 0, 0, -1),
    (0, 0, 1, 1),
    (1, 0, 0, 0),
    (1, -1, 0, 0),
    (1, 0, -1, 0),
    (0, 1, 0, -1),
]


def ternary(q):
    _, lines = plane(3)
    d = [det([TERNARY[i] for i in l]) for l in lines]
    assert set(map(abs, d)) == {1, 2}
    rows = [(3, i, {(0, i): 1}) for i in range(13)]
    sizes = []
    for axis in range(4):
        private = [(i, -x[axis]) for i, x in enumerate(TERNARY) if x[axis]]
        sizes.append(len(private))
        assert len(private) <= q + 1

        def slot(j, axis=axis):
            return 1 + (j + axis) % 2, axis, j

        for j in range(q + 1):
            row = {}
            if j:
                row[slot(j - 1)] = -1
            if j < q:
                row[slot(j)] = 1
            if j < len(private):
                i, n = private[j]
                row[0, i] = n
            assert len({v[0] for v in row}) == len(row)
            rows.append((q, j, row))
    ranks = [len({v for _, _, row in rows for v in row if v[0] == i}) for i in range(3)]
    assert ranks == [13, 2 * q, 2 * q]
    check = verify(3, q, rows)
    assert check["plane_minors"] == list(map(abs, d))
    return {**check, "ranks": ranks, "support": sizes, "signed_line_determinants": d}


def run():
    return {
        "binary": [binary(q, c) for q in (3, 5, 7) for c in (True, False)],
        "ternary": [ternary(q) for q in (5, 7, 11)],
        "two_slot_obstruction": [
            {"p": p, "tree_demand": 3 * p * p, "available": 2 * (p * p + p + 1)}
            for p in (2, 3, 5, 7)
        ],
    }
