"""Independent checks for the five-digit hint tariffs."""

import json
import unittest
from fractions import Fraction
from itertools import combinations, pairwise

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._centertariff import FEW, ONE
from composition.liv_pilot.shells import panel


def hint(f, x):
    return f >> x & 1


def evaluate(it, x, fault, step=0):
    c = next(it)
    if c.isdigit():
        return int(c), step
    b = hint(x, ord(c) - 97) ^ (fault == step)
    left = evaluate(it, x, fault, step + 1)
    right = evaluate(it, x, fault, step + 1)
    return right if b else left


def linear(bits):
    V = [0]
    for b in bits:
        V.extend([v ^ b for v in V])
    return V


class Centers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ARCHIVE / "centerprice.json").read_text())
        cls.functions = {row[0]: row[1:] for row in cls.data["profiles"]}

    def test_products(self):
        # Exhaust the zero-to-two product tiers directly without affine orbit search.
        X = [sum(((x >> j) & 1) << x for x in range(32)) for j in range(5)]
        affine = linear(X)

        def reduce(w):
            if w & 1:
                w ^= (1 << 32) - 1
            g = sum(hint(w, 1 << j) << j for j in range(5))
            return w ^ affine[g]

        first = {reduce(a & b) for a, b in combinations(affine, 2)}
        second = set(first)
        for t in first - {0}:
            for a, b in combinations(linear([*X, t]), 2):
                u = reduce(a & b)
                second.update((u, u ^ t))
        self.assertEqual([len(first), len(second)], [156, 28304])
        for f, (_, k, _, _) in self.functions.items():
            u = reduce(f)
            self.assertEqual(k <= 1, u in first)
            self.assertEqual(k <= 2, u in second)
            coeff = [hint(f, x) for x in range(32)]
            for j in range(5):
                for i in range(32):
                    if i >> j & 1:
                        coeff[i] ^= coeff[i ^ (1 << j)]
            degree = max(j.bit_count() for j, c in enumerate(coeff) if c)
            self.assertLessEqual(degree, k + 1)

    def test_faults(self):
        legal = set(self.functions)
        legal.update(v ^ ((1 << 32) - 1) for v in self.functions)
        self.assertEqual(len(legal), 40712)
        for f, (support, _, _, _) in self.functions.items():
            for j in range(5):
                other = sum(hint(f, i ^ (1 << j)) << i for i in range(32))
                self.assertEqual(other != f, bool(support >> j & 1))
                self.assertEqual(
                    (f | other) in legal and (f & other) in legal, other == f
                )
        for key, (clean, robust) in self.data["witnesses"].items():
            f = int(key)
            for errors, rows in enumerate((clean, robust)):
                for depth, size, tree, _, _ in rows:
                    self.assertEqual(len(tree), 2 * size + 1)
                    total = 0
                    for x in range(32):
                        for fault in range(-1, depth if errors else 0):
                            it = iter(tree)
                            bit, spent = evaluate(it, x, fault)
                            self.assertIsNone(next(it, None))
                            self.assertEqual(bit, hint(f, x))
                            self.assertLessEqual(spent, depth)
                            if fault < 0:
                                total += spent
                    if f == FEW:
                        self.assertEqual(total, 152 if errors else 80)

    def test_inventory(self):
        board = panel(False)
        inv = self.data["books"]
        self.assertEqual(inv["shared"]["calls"], [190, 266, 260, 194, 82])
        for mask, book in inv["encoders"].items():
            f = int(mask)
            for i, rows in enumerate(board):
                for x, S in enumerate(rows):
                    values = {book[i][hint(f, x)][y - 1] for y in S}
                    self.assertEqual(len(values), len(S))
                    self.assertTrue(values <= set(range(max(map(len, rows)))))
        for x in range(32):
            a, b, c, d, e = (hint(x, j) for j in range(5))
            self.assertEqual(hint(FEW, x), 1 - d if e and not c else a)
            self.assertEqual(hint(ONE, x), a ^ b ^ d ^ ((b ^ c) & (b ^ d ^ e)))

    def test_prices(self):
        for mode, tree_bits, tree_read in [("reliable", 32, 3), ("transient", 212, 7)]:
            data = self.data["cases"][mode]
            for rate, cold, fee, erased, front in data["lifetime"]:
                if rate != "1/32":
                    continue
                probes = {
                    h
                    for lo, hi, *_ in front
                    for a in (lo, hi)
                    if a is not None
                    for h in (a - 1, a, a + 1)
                    if h >= 1
                }
                for h in probes:
                    # Use units of one 992nd of a bit. The install is separate.
                    scores = {"raw": 4960 * h, "hidden": 4556 * h + 992 * 18741 * cold}
                    for tag, (mask, bits, raw, prod, look, write) in data[
                        "devices"
                    ].items():
                        if tag == "reverse":
                            continue
                        scores[tag] = (
                            992 * (12818 * cold + bits)
                            + 31 * write
                            + 1120 * erased
                            + h * (3840 + 992 * fee + 31 * (raw + prod + look))
                        )
                    winners = {
                        n for n, s in scores.items() if s == min(scores.values())
                    }
                    actual = {
                        tag
                        for lo, hi, tag, _, _ in front
                        if lo <= h and (hi is None or h <= hi)
                    }
                    self.assertEqual(winners, actual)
            tree = [z for z in data["sweeps"] if z[0] == "tree"]
            self.assertEqual(len(tree), 8)
            for z in tree:
                (
                    _,
                    transpose,
                    cached,
                    erased,
                    read,
                    hit,
                    write,
                    delivered,
                    sent,
                    ops,
                    setup,
                    cold,
                    free,
                    paid,
                ) = z
                self.assertEqual(delivered, 992 - erased)
                self.assertEqual(read, 32 + erased if cached and not transpose else 992)
                self.assertEqual(
                    ops, 2 * (992 - erased) + tree_read * read + hit + write
                )
                self.assertEqual(setup, 12736 + tree_bits + cached)
                self.assertEqual(Fraction(paid) - Fraction(free), read)
                self.assertEqual(
                    Fraction(free), setup + sent + Fraction(cold + ops, 32)
                )

    def test_run_transfer(self):
        # 31 destinations per centre, split into a prescribed number of runs.
        for r in range(32, 993):
            assigned = [0] * 32
            trace = []
            for j in range(r):
                x = j % 32
                how_many = 1 if j + 32 < r else 31 - assigned[x]
                self.assertGreater(how_many, 0)
                assigned[x] += how_many
                trace.extend([x] * how_many)
            self.assertEqual(assigned, [31] * 32)
            self.assertEqual(1 + sum(a != b for a, b in pairwise(trace)), r)
            for mode, data in self.data["cases"].items():
                scores = {}
                for tag, (_, bits, raw, products, lookups, writes) in data[
                    "devices"
                ].items():
                    if tag != "reverse":
                        scores[tag] = (
                            32 * bits + writes + r * (raw + products + lookups)
                        )
                winners = {k for k, s in scores.items() if s == min(scores.values())}
                if mode == "reliable":
                    expected = {
                        k
                        for k, ok in (
                            ("and", r <= 144),
                            ("four", 144 <= r <= 168),
                            ("tree", r >= 168),
                        )
                        if ok
                    }
                else:
                    expected = {
                        k for k, ok in (("and", r <= 72), ("four", r >= 72)) if ok
                    }
                self.assertEqual(winners, expected)


if __name__ == "__main__":
    unittest.main()
