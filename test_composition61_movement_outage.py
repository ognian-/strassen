"""Check price arithmetic, literal failure histories and the two-sided tariff."""

from collections import Counter
from unittest import TestCase

from composition.sixtyone import movement_both as v
from composition.sixtyone import movement_outage as p


class TestOutage(TestCase):
    def test_prices(self):
        data = p.read("movement_outage", 61)
        self.assertEqual(data["absent"]["charges"], [[5920, 234, 360], [200, 9, 12]])
        for key in ["first", "second"]:
            row = data[key]
            unit = row["unit"]
            self.assertEqual(
                row["slack"], 16 * unit - sum(w * d for _, w, d, _ in row["rows"])
            )
            self.assertEqual(
                max(
                    sum(w for _, w, d, m in row["rows"] if int(m, 16) >> j & 1)
                    for j in range(1669)
                ),
                unit,
            )
            if key == "first":
                self.assertGreater(row["rows"][2][1], row["slack"])
            else:
                self.assertEqual(
                    (row["columns"], row["patterns"], sum(t for _, t in row["calls"])),
                    (245, 100, 2799),
                )
        h = p.read("movement_double_games", 60)["rows"]
        self.assertEqual(len(h), 52)
        rows = [(a, int(m, 16), e) for a, m, e in h]
        for j in p.B:
            q = p.children(rows, j, 1)
            self.assertTrue(
                all(x in rows or (a, m, 1) in rows for x in q for a, m, _ in [x])
            )

    def test_controls(self):
        a = p.read("movement_outage", 61)
        self.assertEqual(a["old_hits"], [1] * 6 + [2, 2])
        self.assertEqual(a["forced"], [16427, [1419]])
        x, y, z = a["policies"]
        self.assertEqual(x["errors"], [[16427, 1419], [2147483691, 1419]])
        self.assertEqual(y["errors"] + z["errors"], [])
        self.assertEqual([len(s["stock"]) for s in [x, y, z]], [20, 20, 21])
        for slot, patch in x["replace"]:
            self.assertIn(slot, [16427, 2147483691])
            for absent, q in patch:
                self.assertEqual(q[0], 1419)

                def visit(t, path, absent=absent):
                    if isinstance(t, int):
                        return
                    j, a, b = t
                    self.assertNotIn(j, path)
                    if path:
                        self.assertNotEqual(j, absent)
                    visit(a, path + [j])
                    visit(b, path + [j])

                visit(q, [])

    def test_both(self):
        s = p.read("movement_both", 61)
        self.assertEqual(s["sizes"], [list(v.untouched(n)) for n in [4, 5, 6]])
        t = s["sums"]
        counts = Counter()
        for m, k, h, d, a in s["rows"]:
            self.assertFalse(m >> k & 1)
            self.assertEqual(d + h, 536)
            counts.update(dict(a))
        self.assertEqual(counts, {-1: 843, 0: 7349, 1: 4772, 2: 266})
        self.assertEqual(t["cold"] - t["overwrite"], 126 * 536 - t["headers"])
        self.assertEqual(t["return"] - t["saved"], 132300)
        self.assertEqual(s["same_side"][2] - s["same_side"][0], 2111512)
