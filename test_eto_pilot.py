"""Independent finite checks on the XXIV reading of Eto, Appendix C."""

import json
import unittest
from collections import Counter
from itertools import combinations, permutations, product
from math import gcd, prod
from pathlib import Path

from composition import eto_pilot as pilot
from composition.campaign6 import report_json

EVIDENCE = Path(__file__).parent / "artifacts/campaign24/eto_pilot.json"
DATA = json.loads(EVIDENCE.read_text())


def integer_rank(mat):
    """Eliminate rows below a leading nonzero entry, without field reduction."""
    mat = [list(r) for r in mat]
    d = 0
    for j in range(len(mat[0])):
        idx = next((k for k in range(d, len(mat)) if mat[k][j]), None)
        if idx is None:
            continue
        mat[idx], mat[d] = mat[d], mat[idx]
        v = mat[d]
        for k in range(d + 1, len(mat)):
            if mat[k][j]:
                a = mat[k]
                mat[k] = [u * v[j] - w * a[j] for u, w in zip(a, v, strict=True)]
        d += 1
    return d


def signed(x, y):
    # The paper uses the number of coordinates in which both words are zero.
    return (-1) ** (3 - (x | y).bit_count())


def determinant(a):
    total = 0
    for s in permutations(range(len(a))):
        inv = sum(x > y for x, y in combinations(s, 2))
        total += (-1) ** inv * prod(a[i][j] for i, j in enumerate(s))
    return total


class Eto(unittest.TestCase):
    def test_artifact(self):
        self.assertEqual(report_json(pilot.run()) + "\n", EVIDENCE.read_text())

    def test_all_singleton_sets(self):
        # Work with the unmodified CZ signs and all 70 sets. No orbit
        # reduction or orthogonal-complement routines from the pilot.
        parts = [
            (0, *w)
            for w in product(range(3), repeat=7)
            if 1 in w and 2 in w and w.index(1) < w.index(2)
        ]
        self.assertEqual(len(parts), 966)
        success = Counter()
        for cols in combinations(range(8), 4):
            h = [[signed(x, j) for x in range(8)] for j in cols]
            for labels in parts:
                # The three group sums agree at each singleton column.
                equations = [
                    [a * (int(g == 0) - int(g == k)) for a, g in zip(row, labels)]
                    for row in h
                    for k in (1, 2)
                ]
                rk = integer_rank(equations)
                if rk == 8:
                    success["zero"] += 1
                    continue
                # A row lying in the constraint span is zero on every solution.
                for row in h:
                    total = [a * int(g == 0) for a, g in zip(row, labels)]
                    if integer_rank(equations + [total]) == rk:
                        success["blocked"] += 1
                        break
                else:
                    self.fail((cols, labels))
        self.assertEqual(sum(success.values()), 70 * 966)

    def test_balanced_boundary(self):
        # Inspect actual column pairs in the paper convention. Every common
        # sign class supports at most four columns on two singleton rows.
        for i, j in combinations(range(8), 2):
            for t in (1, -1):
                y = [k for k in range(8) if signed(i, k) * signed(j, k) == t]
                self.assertEqual(len(y), 4)
                for x in set(range(8)) - {i, j}:
                    self.assertEqual(sum(signed(i, k) * signed(x, k) for k in y), 0)
            for x in set(range(8)) - {i, j}:
                self.assertEqual(sum(signed(k, x) * signed(k, i) for k in range(8)), 0)
        self.assertEqual(
            DATA["balanced"],
            dict(balanced=24, forced_zero=36, too_few_small_columns=45),
        )

    def test_four_copies(self):
        # Directly solve for all rational weights on three active rows,
        # with row zero as the singleton, against the affine basis.
        viable = Counter()
        for rows in combinations(range(1, 16), 3):
            mat = [
                [(-1) ** ((i & j).bit_count()) for i in rows] for j in (0, 1, 2, 4, 8)
            ]
            self.assertEqual(integer_rank(mat), 3)
            if integer_rank([r + [1] for r in mat]) == 3:
                allowed = []
                for coeff in set(permutations((1, 1, -1))):
                    full = [
                        sum(
                            c * (-1) ** ((i & j).bit_count())
                            for c, i in zip(coeff, rows)
                        )
                        for j in range(16)
                    ]
                    if all(full[j] == 1 for j in (0, 1, 2, 4, 8)):
                        allowed.append(full)
                self.assertEqual(len(allowed), 1)
                self.assertEqual(set(allowed[0]), {1, -3})
                viable[allowed[0].count(-3)] += 1
        self.assertEqual(
            sorted([k, v] for k, v in viable.items()), DATA["four"]["triple_exceptions"]
        )
        planes = [
            set(c) for c in combinations(range(16), 4) if c[0] ^ c[1] ^ c[2] ^ c[3] == 0
        ]
        for k, n, b in DATA["four"]["column_sets"]:
            tally = Counter(
                any(t <= set(g) for t in planes) for g in combinations(range(16), k)
            )
            self.assertEqual([tally[True], tally[False]], [n, b])

    def test_restrictions(self):
        for name, c in DATA["maps"].items():
            m, n = c["target"]
            # Reverse both word complements on T_-1 before applying the maps.
            p = Counter()
            for i, j in product(range(8), repeat=2):
                flip = 7 if name == "signs" else 0
                x, u = c["rows"][i ^ flip]
                y, v = c["columns"][j ^ flip]
                p[x, y] += u * v * (-1 if flip else 3) ** (3 - (i | j).bit_count())
            self.assertEqual(
                p,
                Counter({key: c["multiplier"] for key in product(range(m), range(n))}),
            )

    def test_diagonal_correction(self):
        data = DATA["theory150"]
        self.assertEqual(data["profiles"], [[1, 80, 125, 10]] * 2)
        # Reconstruct the bank and the selector independently over Z.
        for a, b, r in product(range(1, 7), range(1, 7), range(6)):
            values = [
                1 if (x + a * y + b * z) % 7 == r else -6
                for x, y, z in product(range(7), repeat=3)
            ]
            self.assertEqual(sum(values), -1715)
            self.assertEqual(values[data["omitted_row"]], -6)
            self.assertEqual({d * (d + 5) for d in values}, {6})
        self.assertEqual(data["unit_wire"], 216)

    def test_corner_smith(self):
        d = DATA["corners"]
        self.assertEqual(
            d["differences"], [[-(1 << 26), 4096], [0, 8192], [1 << 26, 4096]]
        )
        b = d["bank"]
        minors = [1]
        for k in range(1, 5):
            sets = list(combinations(range(4), k))
            minors.append(
                gcd(
                    *(
                        determinant([[b[i][j] for j in cols] for i in rows])
                        for rows, cols in product(sets, repeat=2)
                    )
                )
            )
        self.assertEqual([n // m for m, n in zip(minors, minors[1:])], [1, 8, 8, 64])
        self.assertEqual(d["ranks"], [4, 2])

    def test_price_controls(self):
        x, y, z = DATA["crofton"]
        self.assertEqual(prod(x), prod(y))
        self.assertGreater(prod(z), 8 * prod(x))
        self.assertEqual(DATA["rational_grid"]["linear"], 7)
        self.assertEqual(DATA["rational_grid"]["reciprocal"], 2)
        c = DATA["composite"]
        self.assertEqual(c["ranks"], [1, 2])
        for p, a in zip((2, 3), c["local"]):
            self.assertEqual(integer_rank(a), 1)
            for v in [c["shared"], c["diagonal"]]:
                self.assertTrue(
                    all(
                        (a[i][j] - v[i][j]) % p == 0
                        for i, j in product(range(2), repeat=2)
                    )
                )
