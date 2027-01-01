"""LXI. Local controls for the prices of calibration and delayed service."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path

from composition.sixtyone import renewal as game
from composition.sixtyone import renewal_band as band
from composition.sixtyone import renewal_clients as clients
from composition.sixtyone import renewal_labels as labels
from composition.sixtyone import renewal_marks as marks
from composition.sixtyone import renewal_node as node
from composition.sixtyone import renewal_pairs as pairs
from composition.sixtyone import renewal_references as refs


class Renewal(unittest.TestCase):
    def test_strict_tree(self):
        for ppm, k, m, queries, cases, tune in (
            (10, 12, 10, (819, 2049), (6, 907, 0, 111), "B"),
            (10, 14, 9, (3277, 8193), (10, 449, 1, 52), "C"),
            (31, 19, 14, (104861, 262153), (1, 14572, 214, 1597), "B"),
        ):
            r = game.install(ppm, k, m, queries, cases, tune)
            self.assertGreater(r["rounded_advantage"], 0)
            self.assertGreaterEqual(r["advantage"], r["rounded_advantage"])
            seeds, _, _ = game.controls(Q(ppm, 10**6), k)
            self.assertTrue(all(Q(x, 2**k) in seeds for x in queries))
        self.assertEqual(game.V1, Q(88252150393, 175072000000))

    def test_curve_cells(self):
        for p, excess, f in (
            (7, 22, [1, 4, 4, 4, 4, 1]),
            (13, 64, [4, 1, 1, 4, 4, 4]),
            (31, 16, [1] * 6),
        ):
            data = [
                node.curve(p, a, 3)[0] for x in (3, 6, 12) for a in (x, pow(x, -1, p))
            ]
            self.assertEqual([x[0][1] for x in data], f)
            self.assertEqual({x[0][0] for x in data}, {excess})
            self.assertEqual(len({x[2][0] for x in data}), 1)

    def test_plane_and_loss(self):
        cells = node.geometry()
        self.assertEqual(sum(cells.values()), 18)
        for j in range(3):
            self.assertEqual(
                sum(n for k, n in cells.items() if k.split()[j] in ("01", "10")), 4
            )
        self.assertEqual(node.bolza()["values"][:2], [Q(1, 16), Q(1, 8)])
        self.assertEqual(sum(x[-1] for x in node.inspection()), 4)

    def test_name_auction(self):
        raw = json.loads(Path("artifacts/campaign60/clients.json").read_text())
        counts, _ = clients.inventory(raw, False)
        self.assertEqual((counts[42], counts[170]), (21, 91))
        self.assertEqual(
            [
                k
                for k in counts
                if all(clients.sep(k, i, i + 1) for i in range(0, 8, 2))
            ],
            [170],
        )
        for unique in combinations((51, 60, 240), 2):
            self.assertEqual(clients.distance(list(enumerate((*unique, 170)))), 1)
        early = (12, 19, 21, 34, 58, 58, 60, 112)
        completed = (12, 19, 21, 34, 186, 186, 60, 240)
        for k, seen in zip(early, completed, strict=True):
            self.assertEqual({t for t in counts if t & 127 == k}, {seen})
        self.assertEqual(clients.distance(list(enumerate((*completed, 128)))), 3)

    def test_common_name(self):
        raw = pairs.read(59, "sharedlengths")["grid"]
        base = (124, 124, 77) * 3 + (687, 687, 687)
        unpriced = (130, 130, 77, 328, 130, 77, 130, 130, 77, 328, 189, 692)
        aligned = (124, 124, 77) * 3 + (417, 189, 692)

        def bill(p):
            return sum(raw[x][i] for i, x in enumerate(p))

        self.assertEqual(
            [bill(p) for p in (base, unpriced, aligned)], [633448, 633292, 633300]
        )
        self.assertEqual(labels.COUNTS[2, 3, 1, 5, 1], bill(base) + bill(aligned))

        def load(p, order):
            s = [set(p[i::3]) for i in order]
            return len(s[0]) + len(s[1] - s[0]) + len(s[2] - s[1]), (s[0] & s[2]) - s[1]

        for q in (unpriced, aligned):
            costs = []
            for x, y in product(permutations(range(3)), repeat=2):
                k, a = load(base, x)
                j, b = load(q, y)
                costs.append(
                    k + j - max((int(t in a) + int(t in b) for t in a | b), default=0)
                )
            self.assertEqual(max(costs), pairs.actual(base, q)[-1])
            self.assertEqual(max(costs), 8 if q == aligned else 9)


class Registers(unittest.TestCase):
    def test_slopes(self):
        for b in (2, 2.5, 3):
            a, c = (band.slopes(b, lock) for lock in (False, True))
            self.assertGreater(c[0], a[0])
            self.assertGreater(min(a[2], c[2]), 0.09)
            for t in (b, 2.5, 3.5):
                self.assertAlmostEqual(band.beta(b, t, 1, False), 2 * b / (2 * b - t))

    def test_mixed_return(self):
        for clock in (False, True):
            _, raw, corrected = band.paid(2, 2 ** (-14), "time", clock)
            self.assertLess(abs(corrected - 25 / 6), 0.03)
            self.assertGreater(abs(raw - 25 / 6), 0.1)
        for b in (2, 2.5, 3):
            sample = band.temporal(b, 2 ** (-10))
            self.assertGreater(sample["single_joint_moment"], 0.0)
            self.assertLess(sample["max_refresh_per_hH"], 35.0)

    def test_marginal_tags(self):
        for n in range(12, 33):
            rho = Q(n, 96)
            a = Q(1, 80)
            for x, y in permutations((a, a * rho, a * (1 - rho) / 64), 2):
                self.assertEqual(refs.decode(x, y), (a, a * rho))
        self.assertEqual(refs.green()["min_reference"], Q(1, 40))

    def test_unnamed_band(self):
        laws = json.loads((refs.ROOT / "campaign60/driftinverse.json").read_text())[
            "laws"
        ]
        output = refs.ratios([t for t in laws if t["order"] == 96 and t["h"] == 65536])
        self.assertTrue(19 < output["tag_ppm"] < 20)
        self.assertEqual(output["critical"], ["weight", "time"])
        for entry in output["controls"]:
            (a, b), (c, d) = entry["cross"]
            self.assertEqual(entry["D"] * a * d, b * c)
            self.assertEqual(a - entry["tag"] * d, 2 * entry["epsilon_per_unit"])

    def test_full_gain_action(self):
        for p in (13, 17):
            for row in ((0, 0), (0, 1, 4), (1, 3, 9), (3, 2, 2, 0)):
                direct = min(tuple(sorted(x * k % p for x in row)) for k in range(1, p))
                self.assertEqual(marks.orbit(p, row), direct)

    def test_orientation(self):
        self.assertTrue(marks.first_conflict(17, False, (1, 16), False))
        self.assertFalse(marks.first_conflict(17, False, (1, 16), False, pilot=3))
        self.assertFalse(marks.first_conflict(13, False, (0, 0, 1, 1), True))
        self.assertFalse(marks.first_conflict(17, True, (0, 0, 1, 1, 2, 6, 7), True))
        row = marks.conflict_ratios(5)
        self.assertEqual(row["ratios"], [3, 6])
        self.assertTrue(row["quadratic"])
        self.assertTrue(row["loss_confusion"])
        self.assertEqual(len(row["after_loss_surviving"]), 2)
        self.assertEqual(len(row["before_loss"]), 6)
        self.assertEqual(row["whole_packet_tags"], 2)
        self.assertEqual(row["mixed_ratios"], [3, 4, 6, 11, 13, 14, 16])
        self.assertEqual(
            set(row["after_loss_surviving"][0]), {i * i % 17 for i in range(1, 17)}
        )
        self.assertIsNone(marks.least_colours({1}))
        self.assertEqual(len(marks.least_colours({4, 13, 16})), 4)

    def test_one_bit_before_loss(self):
        readings = {}
        for offset, row in marks.subjects(17, True):
            for gain in range(1, 17):
                pilot = 3 * gain % 17
                wire = [gain * row[i] % 17 for i in (0, 5, 5, 7, 11)] + [pilot]
                for lost in range(7):
                    bag = tuple(sorted(x for i, x in enumerate(wire) if i != lost))
                    tag = pow(pilot, 8, 17)
                    self.assertEqual(readings.setdefault((bag, tag), offset), offset)
        edge = marks.conflict_ratios(3)
        self.assertEqual(
            set(edge["ratios"]) | set(edge["mixed_ratios"]),
            {x for x in range(1, 17) if pow(x, 8, 17) == 16},
        )


if __name__ == "__main__":
    unittest.main()
