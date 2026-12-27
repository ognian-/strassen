"""Exact assessment controls on six addresses, a side change and common centres."""

from collections import Counter
from itertools import combinations, product
from math import prod

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.matrices.normalforms import smith_normal_decomp

from ..campaign28 import render
from ..liv_pilot.shells import index, point

TRIPLES = tuple(combinations(range(6), 3))
PAIRS = tuple(combinations(range(6), 2))


def adjacent(t):
    if len({i // 2 for i in t}) != 3:
        return 0
    return (-1) ** sum(i % 2 for i in t)


def diameter(t):
    sizes = Counter(i % 3 for i in t)
    if 2 not in sizes.values():
        return 0
    i, j = sorted(sizes, key=sizes.get, reverse=True)
    return 1 if (i - j) % 3 == 1 else -1


A = tuple(map(adjacent, TRIPLES))
Z = tuple(map(diameter, TRIPLES))
SHORT = tuple(i for i, v in enumerate(Z) if v)
UNIONS = ("024", "013")
FIVE = ("024", "023", "014", "013", "012")


def dot(f, v):
    return sum(x * y for x, y in zip(f, v, strict=True))


def address_row(values):
    return [prod(values[k] for k in t) for t in TRIPLES]


def offset(t, start):
    positions = sorted((i - start) % 6 for i in t)
    return sum(2**j * 3 ** (2 - k) for k, j in enumerate(positions))


def union_row(label):
    q = set(map(int, label))
    return [int(not q.isdisjoint(t)) for t in TRIPLES]


def fibre(counts):
    """Integer hexagon of perturbations preserving pair counts and all offsets."""
    if len(counts) != 20 or min(counts) < 0:
        raise ValueError("need twenty counts")
    floors = {}
    for n, a, z in zip(counts, A, Z, strict=True):
        floors[a, z] = min(floors.get((a, z), n), n)
    (x, X), (y, Y), (s, S) = bounds = [
        [-floors[i, j], floors[-i, -j]] for i, j in [(1, 0), (0, 1), (1, 1)]
    ]

    def through(t):
        # Inclusion-exclusion for 0 <= i < w, 0 <= j < h, i+j <= t-x-y.
        def triangle(k):
            return (k + 2) * (k + 1) // 2 if k >= 0 else 0

        q = t - x - y
        w, h = X - x + 1, Y - y + 1
        return triangle(q) - triangle(q - w) - triangle(q - h) + triangle(q - w - h)

    return bounds, through(S) - through(s - 1)


def smith(m):
    return [abs(int(x)) for x in smith_normal_form(m, domain=sp.ZZ).diagonal()]


def integer_decoders(rows, U, menus, tests):
    """Compare uniqueness on a valid input with integer linear recovery."""
    diag = smith(rows)
    assert diag == [1] * 15 + [32, 32, 96, 0, 0]
    tails = Counter(tuple(smith(rows.col_join(U[[i, j], :]))[15:]) for i, j in menus)
    assert tails == {(1, 1, 32, 32, 96): 60}
    order = ("024", "013", "012", "023", "014")
    costs = []
    for k in range(2, 6):
        M = rows.col_join(tests(order[:k]))
        d, p, q = (
            x.to_Matrix() for x in smith_normal_decomp(M.to_DM().convert_to(sp.ZZ))
        )
        # Verify the constructed integer matrix directly. Its entry sizes
        # depend on how the decomposition was found and are not optimized.
        fee = abs(d[19, 19])
        left = q * sp.diag(*(fee / b for b in d.diagonal())) * p[:20, :]
        assert all(x.is_Integer for x in left)
        assert left * M == fee * sp.eye(20)
        costs.append(int(fee))
    assert costs == [96, 32, 32, 1]
    return {"base_smith": diag, "installed": list(order), "multipliers_from_two": costs}


def six():
    D = sp.Matrix([[int(set(p) <= set(t)) for t in TRIPLES] for p in PAIRS])
    B = sp.Matrix([[offset(t, i) for t in TRIPLES] for i in range(6)])
    rows = D.col_join(B)
    K = sp.Matrix([A, Z]).T
    assert (rows * K).is_zero_matrix
    assert sorted(Counter(zip(A, Z)).values()) == [1, 1, 3, 3, 3, 3, 6]
    labels = ["".join(map(str, t)) for t in TRIPLES]
    U = sp.Matrix([union_row(s) for s in labels])
    assert U * K == K

    def tests(choices):
        return U[[labels.index(s) for s in choices], :]

    assert tests(UNIONS) * K == sp.diag(1, -1)
    pairs = D.col_join(tests(FIVE))
    square = D.col_join(B[:3, :]).col_join(tests(UNIONS))
    full = rows.col_join(tests(UNIONS))
    # Three cyclic observations on a pair-invisible difference read the
    # complementary consecutive triples with coefficient 16.
    for i, b in enumerate(B.tolist()):
        end = tuple(sorted((i + j) % 6 for j in (3, 4, 5)))
        residual = sp.Matrix([b]) - 16 * sp.eye(20)[TRIPLES.index(end), :]
        assert D.col_join(residual).rank() == 15
    a, h = sp.symbols("a h")
    costs = []
    for shift in range(6):
        w = address_row([a + ((j + shift) % 6) * h for j in range(6)])
        coeff = [sp.expand(dot(w, v)) for v in (A, Z)]
        assert coeff == [(-1 if shift % 2 == 0 else 5) * h**3, 4 * h**3]
        costs.append([int(x / h**3) for x in coeff])
    menus = [
        (i, j) for i, j in combinations(range(20), 2) if A[i] * Z[j] != Z[i] * A[j]
    ]
    robust = [
        (i, j, k)
        for i, j, k in combinations(range(20), 3)
        if (i, j) in menus and (j, k) in menus and (i, k) in menus
    ]
    assert len(menus) == 60 and len(robust) == 72
    witnesses = {}
    for key, u, v in [("full", 1, 0), ("restricted", 0, 1), ("with_cubic", 4, 1)]:
        diff = [u * i + v * j for i, j in zip(A, Z, strict=True)]
        left = [max(w, 0) for w in diff]
        right = [max(-w, 0) for w in diff]
        assert rows * sp.Matrix(left) == rows * sp.Matrix(right)
        assert sum(left) == sum(right) == abs(u) + 3 * abs(v) + 3 * abs(u + v)
        assert [dot(union_row(s), diff) for s in UNIONS] == [u, -v]
        witnesses[key] = {
            "mass": sum(left),
            "positive": left,
            "negative": right,
            "positive_fibre": list(fibre(left)),
            "cubic_coefficient": -u + 4 * v,
        }
    return {
        "triple_order": labels,
        "kernel": [list(A), list(Z)],
        "rank_pair_then_with_offsets": [D.rank(), rows.rank()],
        "restricted": [labels[i] for i in SHORT],
        "restricted_rank_pair_then_with_offsets": [
            D[:, SHORT].rank(),
            rows[:, SHORT].rank(),
        ],
        "union_rows_pair_only": list(FIVE),
        "union_rows_after_offsets": list(UNIONS),
        "minimum_menus_intact_one_erasure": [len(menus), len(robust)],
        "rotated_cubic_coefficients": costs,
        "pair_plus_five_det": int(pairs.det()),
        "pair_three_offsets_two_unions_det": int(square.det()),
        "pair_six_offsets_two_unions_smith": smith(full),
        "integer_decoder": integer_decoders(rows, U, menus, tests),
        "witnesses": witnesses,
    }


def cube(d, injective=False):
    """Compare the physical one-based label with continuation of its east formula."""
    if d < 3:
        raise ValueError(d)
    top = (1 << d) - 1
    points = []
    prices = []
    for mask in range(top + 1):
        x = d - 1 + (mask if injective else sum(i for i in range(d) if mask >> i & 1))
        y = x - d + 1 + mask.bit_count()
        n = index(x, y)
        assert n == 4 * x * x - 3 * x + 1 + y + (8 * x + 2) * (mask == top)
        points.append([x, y])
        prices.append(n)
    coeff = prices.copy()
    for i in range(d):
        for m in range(1 << d):
            if m >> i & 1:
                coeff[m] -= coeff[m ^ (1 << i)]
    assert all(v == 0 for m, v in enumerate(coeff) if 2 < m.bit_count() < d)
    assert coeff[top] == 8 * (d - 1 + (top if injective else d * (d - 1) // 2)) + 2
    return points, prices, coeff


def seams():
    examples = []
    for d in range(3, 13):
        points, labels, coeff = cube(d)
        distinct, _, second = cube(d, True)
        assert len(set(map(tuple, distinct))) == 1 << d
        examples.append(
            [d, len(set(map(tuple, points))), labels[-1], coeff[-1], second[-1]]
        )
        if d == 3:
            small = {"points": points, "labels": labels, "coefficients": coeff}
    # First moments agree, but a second difference survives.
    line = [index(x, 0) for x in range(1, 4)]
    assert line[0] + line[2] - 2 * line[1] == 8
    return {
        "east_1_2_3": line,
        "three_axes": small,
        "columns": "edit count, distinct locations, final label, full mixed difference, difference with injective steps",
        "cases": examples,
    }


def shell(p, r):
    x, y = p
    return {
        (x + i, y + j)
        for i in range(-r, r + 1)
        for j in range(-r, r + 1)
        if max(abs(i), abs(j)) == r
    }


def hull_ok(points, r):
    """Either an axis span fixes the centre, or two adjacent sides suffice."""
    if not points:
        return True
    xs, ys = zip(*points)
    lx, hx = min(xs), max(xs)
    ly, hy = min(ys), max(ys)
    w, h = hx - lx, hy - ly
    if max(w, h) > 2 * r:
        return False
    if w == 2 * r:
        return any(
            all(x in (lx, hx) or abs(y - c) == r for x, y in points)
            for c in (hy - r, ly + r)
        )
    if h == 2 * r:
        return any(
            all(y in (ly, hy) or abs(x - c) == r for x, y in points)
            for c in (hx - r, lx + r)
        )
    return any(
        all(x == a or y == b for x, y in points) for a, b in product((lx, hx), (ly, hy))
    )


def census(side, r):
    P = list(product(range(side), repeat=2))
    choices = [shell(p, r) for p in P]
    poss = {c for opt in choices for c in opt}
    masks = [
        sum(1 << j for j, c in enumerate(sorted(poss)) if c in opt) for opt in choices
    ]
    tab = [(1 << len(poss)) - 1]
    failures = Counter()
    for mask in range(1, 1 << len(P)):
        last = mask.bit_length() - 1
        table = tab[mask ^ (1 << last)] & masks[last]
        tab.append(table)
        bits = [i for i in range(len(P)) if mask >> i & 1]
        assert bool(table) == hull_ok([P[i] for i in bits], r)
        if not table and all(tab[mask ^ (1 << i)] for i in bits):
            failures[len(bits)] += 1
    assert max(failures) <= 4
    return [side, r, sum(bool(x) for x in tab), *[failures[i] for i in range(2, 5)]]


def shared():
    anchor = shell(point(1), 1)
    clients = [anchor & shell(point(i), 1) for i in (2, 3, 4)]
    clients.append({point(i) for i in (2, 3, 4)})
    terms = []
    for mask in range(1, 16):
        shared = set.intersection(*[v for i, v in enumerate(clients) if mask >> i & 1])
        if not shared:
            terms.append([mask, (-1) ** mask.bit_count()])
    assert terms == [[7, -1], [15, 1]]
    return {
        "candidate_centre_labels": [
            sorted(index(*v) for v in group) for group in clients
        ],
        "nonzero_mask_coefficient": terms,
        "columns": "side, radius, feasible including empty, minimal failures of sizes two three four",
        "boards": [census(side, r) for side in (2, 3, 4) for r in (1, 2, 3)],
    }


def run():
    return {"six": six(), "seam": seams(), "common": shared()}


if __name__ == "__main__":
    print(render(run()))
