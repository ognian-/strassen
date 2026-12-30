"""Verify the finite examples with exact integer operations. Python 3.10+."""

import ast
import sys
from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial
from pathlib import Path


def rank(rows):
    basis = {}
    for row in rows:
        v = list(row)
        for i, b in basis.items():
            if v[i]:
                v = [x * b[i] - y * v[i] for x, y in zip(v, b, strict=True)]
        if any(v):
            basis[next(i for i, x in enumerate(v) if x)] = v
    return len(basis)


def slots(s):
    n, d = s.numerator, s.denominator
    # Multiply every slot by d to stay integral. Only used for rational spans.
    return [
        (4 * d, 0, 0, 0),
        (d, 0, d, 0),
        (-d, n, 0, 0),
        (-d, d, 0, 0),
        (d, 0, n, 0),
        (-d, -n, d, n),
        (-d, -d, n, n),
    ]


def library(s):
    out = []
    for k in (2, 3, 4):
        for ix in combinations(range(7), k):
            rows = [slots(s)[i] for i in ix]
            if rank(rows) == k and rank(rows + [(0, 1, 1, 0)]) == k:
                out.append((ix, rows))
    return out


def test_slots():
    grid = list(
        map(
            F,
            [
                "-4",
                "-3",
                "-2",
                "-1",
                "-1/2",
                "-1/3",
                "0",
                "1/3",
                "1/2",
                "1",
                "2",
                "3",
                "4",
            ],
        )
    )
    points = 0
    values = sorted(set(grid) | {F(i, j) for i in range(-5, 6) for j in range(1, 6)})
    raw = None
    if len(sys.argv) > 1:
        tree = ast.parse((Path(sys.argv[1]) / "hub_composition.py").read_text())
        (raw,) = [
            ast.literal_eval(x.value)
            for x in tree.body
            if isinstance(x, ast.Assign)
            and isinstance(x.targets[0], ast.Name)
            and x.targets[0].id == "STRASSEN"
        ]
    for s in values:
        if raw is not None:

            def coords(f, s=s):
                return (
                    f.get((1, 1), 0) + f.get((2, 2), 0),
                    f.get((2, 1), 0) + s * f.get((1, 2), 0),
                )

            actual = [
                tuple(x * y * s.denominator for x in coords(f) for y in coords(g))
                for f, g, _ in raw
            ]
            assert actual == slots(s)
        bank = library(s)
        tt = set(values)
        if s != -2:
            tt.add(-s / (s + 2))
        if 2 * s != -1:
            tt.add(-s * s / (2 * s + 1))
        for t in tt:
            wanted = (t.denominator, 0, 0, t.numerator)
            choices = [
                (ix, rows) for ix, rows in bank if rank(rows + [wanted]) == len(ix)
            ]
            actual_cost = min((len(ix) for ix, _ in choices), default=None)
            if s == 0 and t != 0:
                expected = None
            elif s == -1 and t == 1:
                expected = 2
            elif t == 0 or (s + 1) * ((s + 2) * t + s) * ((2 * s + 1) * t + s * s) == 0:
                expected = 3
            else:
                expected = 4
            assert actual_cost == expected, (s, t, actual_cost, expected)
            points += 1
        targets = [(1, 0, 0, 0), (0, 0, 0, 1)]
        shared = [ix for ix, rows in bank if rank(rows + targets) == len(ix)]
        assert min(map(len, shared), default=None) == (
            None if not s else 3 if s == -1 else 4
        )
        if s == -1:
            assert [x for x in shared if len(x) == 3] == [(0, 5, 6)]
    print(
        f"Strassen checked {points} exact pairs, including all {len(grid) ** 2} displayed cells."
    )
    print(
        f"Shared products checked at {len(values)} encodings. Original slot comparison: {raw is not None}"
    )


# Sparse Hermitian heat generator, Gaussian integers stored as pairs.
def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def mul(x, y):
    return x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def scale(a, x):
    return a * x[0], a * x[1]


def diff(x, y):
    return add(x, scale(-1, y))


zero, unit = (0, 0), (1, 0)
roots = [unit, (0, 1), (-1, 0), (0, -1)]


def heat(branches, quarter, n, h=0):
    """Boundary Taylor derivatives at a quarter-turn angle. Subscripts run 0..n,0..h."""
    size = 2 + len(branches)
    edges = []
    for i, (a, b, z, k) in enumerate(branches, 2):
        for v, w, mass, phase, speed in [(0, i, a, unit, 0), (i, 1, b, z, k)]:
            p = scale(mass, mul(phase, roots[(speed * quarter) % 4]))
            edges.extend(
                [
                    (v, w, p, speed),
                    (w, v, (p[0], -p[1]), -speed),
                    (v, v, (-mass, 0), 0),
                    (w, w, (-mass, 0), 0),
                ]
            )

    # Column-by-column powers of -L, differentiated with the product rule.
    def column(j):
        state = [[zero for _ in range(size)] for _ in range(h + 1)]
        state[0][j] = unit
        out = []
        for order in range(n + 1):
            out.append([row[:2] for row in state])
            if order == n:
                break
            nxt = [[zero for _ in range(size)] for _ in range(h + 1)]
            for v, w, p, k in edges:
                for ell in range(h + 1):
                    for i in range(ell + 1):
                        z = scale(comb(ell, i) * k**i, mul(roots[i % 4], p))
                        nxt[ell][v] = add(nxt[ell][v], mul(z, state[ell - i][w]))
            state = nxt
        return out

    return [column(j) for j in (0, 1)]


def paths(phases, p=1, q=1):
    # r=p/q. Multiply all edge weights by pq. The n-th derivative scales by (pq)^n.
    return [
        (
            p * p if j == 1 else p * q,
            q * q if j == 1 else p * q,
            roots[z],
            2 if j < 2 else 0,
        )
        for j, z in enumerate(phases)
    ]


def test_heat():
    for p, q in [(1, 1), (2, 1), (1, 2), (4, 3), (3, 4), (7, 5)]:
        f = p * q
        for turn in range(4):
            a, b = [
                heat(paths(ph, p, q), turn, 5, 2) for ph in [(0, 2, 0, 2), (0, 1, 2, 3)]
            ]

            def gap(n, h, a=a, b=b):
                return diff(b[1][n][h][0], a[1][n][h][0])

            z = roots[(2 * turn) % 4]
            assert gap(2, 0) == scale(f**2, mul((1, 1), diff(z, unit)))
            assert gap(2, 1) == scale(2 * f**2, mul((-1, 1), z))
            if turn % 2 == 0:
                assert gap(3, 0) == scale(-(f**2) * (p - q) ** 2, (1, 1))
                if p == q:
                    assert all(
                        a[j][n][0] == b[j][n][0] for j in (0, 1) for n in range(6)
                    )
    print(
        "Heat checked 24 weight/angle pairs by direct Hermitian matrix powers and angle jets."
    )
    for count in range(1, 6):

        def bundle(phase, angles, count=count):
            return [
                (
                    1,
                    1 if angles else i + 1,
                    roots[(phase + 2 * i) % 4],
                    2 * i if angles else 0,
                )
                for i in range(count)
                for _ in range(comb(count - 1, i) if angles else comb(count, i + 1))
            ]

        a, b = [heat(bundle(phi, False), 0, count + 1) for phi in [0, 2]]
        assert (
            a[0][: count + 1] == b[0][: count + 1]
            and a[1][: count + 1] == b[1][: count + 1]
        )
        assert abs(diff(a[1][-1][0][0], b[1][-1][0][0])[0]) == 2 * factorial(count)
        a, b = [heat(bundle(phi, True), 0, 2, count - 1) for phi in [0, 2]]
        assert a[1][-1][:-1] == b[1][-1][:-1]
        assert a[1][-1][-1][0] != b[1][-1][-1][0]
    print(
        "Late first differences checked for one to five rates and one to five folded frequencies."
    )


def test_contexts():
    """Recover S,X,Y from three separate trials and predict a fresh joint setting."""
    cases = [(0, 2, 0, 2), (0, 1, 2, 3), (2, 0, 0, 2), (2, 2, 0, 0)]
    forecast = [
        ((0, 0), (0, 4)),
        ((-2, 0), (72, 0)),
        ((0, 0), (0, -4)),
        ((2, -2), (-68, 72)),
    ]
    records = []
    for ph, (d2, three_d3) in zip(cases, forecast, strict=True):
        base = heat(paths(ph), 0, 3, 1)[1]
        turn = heat(paths(ph), 1, 2)[1]
        weight = heat(paths(ph, 2, 1), 0, 3)[1]
        total = base[2][0][0]
        twice_x = diff(total, turn[2][0][0])
        assert mul(roots[1], twice_x) == base[2][1][0]
        four_y = diff(scale(-42, total), weight[3][0][0])
        # Each generator with p=2 has been scaled by 2.
        assert four_y == scale(4, roots[ph[1]])
        records.append([total, twice_x, four_y])
        twice_second = add(scale(2, total), mul((-1, 1), twice_x))
        three_third = diff(scale(-17, twice_second), mul(roots[1], four_y))
        assert twice_second == scale(2, d2) and three_third == three_d3
        # The test angle is pi/4. The doubled paths acquire a single quarter turn.
        new = [(a, b, z, tag // 2) for a, b, z, tag in paths(ph, 3, 1)]
        got = heat(new, 1, 3)[1]
        assert got[2][0][0] == scale(9, d2)
        assert got[3][0][0] == scale(9, three_d3)
    for mask, expected in enumerate(["000", "101", "110", "111"]):

        def read(row, mask=mask):
            return [x for i, x in enumerate(row) if i == 0 or mask & i]

        assert (
            "".join(str(int(read(r) != read(records[0]))) for r in records[1:])
            == expected
        )
    a, e = cases[0], (0, 2, 2, 0)

    def unseen(ph):
        branch = paths(ph)
        branch = [
            (4, 1, z, k) if i == 2 else (2, 2, z, k)
            for i, (_, _, z, k) in enumerate(branch)
        ]
        return heat(branch, 0, 3)[1]

    assert unseen(a)[2] == unseen(e)[2] and unseen(a)[3] != unseen(e)[3]
    print(
        "All 4 context signatures, four new joint predictions and the path 3 counterexample passed."
    )

    m = slots(F(-1))
    original = [m[i - 1] for i in [1, 6, 7]]
    defect = (0, -1, 1, 0)
    assert rank(original) == 3 and rank(original + [defect]) == 4
    assert rank(original + [m[1]]) == 4
    print(
        "Gadget corner control passed. Slot 2 restores the missing antisymmetric row."
    )

    primary = paths(cases[1])
    alternative = [(a, b, z, 3 * k) for a, b, z, k in primary]
    z = heat(primary, 0, 2, 1)[1][2]
    alt = heat(alternative, 0, 2, 1)[1][2]
    turn = heat(primary, 1, 2)[1][2]
    assert turn == heat(alternative, 1, 2)[1][2]
    assert z[0] == alt[0] and z[1][0] != zero
    assert z[1][0] == mul(roots[1], diff(z[0][0], turn[0][0]))
    assert alt[1][0] == scale(3, z[1][0])
    print(
        "Changing the winding from 2 to 6 kept both samples and tripled the angular derivative."
    )


if __name__ == "__main__":
    test_slots()
    test_heat()
    test_contexts()
