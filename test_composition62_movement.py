"""Small independent checks on the movement certificates."""

import json
import unittest
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from composition.sixtytwo import movement_fifth as fifth
from composition.sixtytwo import movement_second as stock
from composition.sixtytwo import movement_supply as supply

ROOT = Path(__file__).resolve().parent / "artifacts" / "campaign62"


def data(name):
    return json.loads((ROOT / f"movement_{name}.json").read_text())


def parity(x, n):
    out = []
    for _ in range(n):
        bit = x & 1
        out.append(str(bit))
        x = ((3 * x + 1) if bit else x) // 2
    return "".join(out)


class Movement(unittest.TestCase):
    def test_strict_atlas(self):
        d = data("fifteen")
        self.assertEqual(d["trace"], [7, 19, 23, 22, 22])
        self.assertEqual((len(d["charts"]), d["rank_cost"]), (60, 556))
        for i, (l, h) in enumerate(d["cells"]):
            point = Fraction(l, 10000)
            for a, b, x, y, w, _, bits, values in d["charts"]:
                if a != i:
                    continue
                x, y = map(Fraction, (x, y))
                self.assertLess(x, point)
                self.assertGreater(y, point)
                self.assertTrue(w.startswith("0") and len(w) <= 15 and bits <= 11)
                point = y
                for bit in w:
                    x, y = (((3 * t if bit == "1" else t - 1) / 2) for t in (x, y))
                self.assertTrue(
                    d["cells"][b][0] < 10000 * x < 10000 * y < d["cells"][b][1]
                )
                for v in values:
                    self.assertEqual(w.count("1") - parity(v, len(w)).count("1"), 6)
            self.assertGreater(point, Fraction(h, 10000))
        for pos, e in enumerate(d["entries"]):
            s = e["sample"]
            m = s["n"]
            self.assertEqual(len(e["short"]), [2, 0][pos])
            self.assertEqual(m, [509, 507][pos])
            self.assertEqual(len(s["trail"]), 32)
            x, y = s["X"], (s["X"] + 5) * pow(3, s["K"], 2**m) - 1
            self.assertEqual(
                parity(x, m), e["entry"] + "".join(v[0] for v in s["trail"])
            )
            self.assertEqual(
                parity(y, m)[len(e["entry"]) :], "".join(v[1] for v in s["trail"])
            )

    def test_geometry(self):
        for d, _, u, cases in data("contact")["centers"]:
            tail = None
            for q, _, w, gap, _ in cases:
                self.assertGreater(gap[0], 0)
                self.assertTrue(u[0] - w[1] <= gap[0] <= u[1] - w[0])
                if tail:
                    self.assertLess(gap[1], tail)
                tail = gap[0]
                if d == "1/16" and q == 2:
                    self.assertEqual(tail, 13890421628382)

    def test_knot(self):
        f = data("fifth")
        self.assertEqual(
            [f["count"], f["pairs"], f["fails"]], [25488, [[10, 11, 0]], 0]
        )
        self.assertEqual(sum(row[-1] for row in f["stats"]), 43680)
        for i, j in [(2, 11), (10, 11)]:
            self.assertTrue(
                all(x != y for x, y in zip(fifth.p.C[i], fifth.p.C[j], strict=True))
            )
        g = data("supply")
        self.assertEqual(len(set(g["probe"])), 4)
        for q, n, fees in g["rows"]:
            self.assertEqual(min(fees) + q, 9)
            # Every honest gap that skips four others costs at least four lies.
            self.assertTrue(q == 9 or n - 8 - 1 - (8 - q) // 4 > 10)
        for i, j in combinations(supply.BLOCK, 2):
            self.assertTrue(
                all(x != y for x, y in zip(fifth.p.C[i], fifth.p.C[j], strict=True))
            )
        p = data("pilot")
        for q, (x, y), _ in p["loops"]:
            self.assertEqual(y - x, 32 * q)
        for e, row in enumerate(p["prices"]):
            for t, fee in enumerate(row):
                self.assertEqual(fee, 8 * e + 8 + t + max(0, (2 * t - 5) * e))

    def test_sale(self):
        v = data("bill")
        self.assertEqual(
            sum(n for tag, _, n in v["counts"] if tag != "sale"), 185464547
        )
        self.assertEqual([n for tag, _, n in v["counts"] if tag == "sale"], [15067648])
        self.assertEqual([sum(x >> 4 for x in h) for h, *_ in v["nodes"]], [26, 25, 25])
        for h, k, b, n, m in v["nodes"]:
            self.assertEqual((k, b, n), (1, 5, m))
            self.assertEqual([x & 7 for x in h if x >> 4 >= 9], [4, 4])

    def test_rounding(self):
        x = data("receipts")
        for _, minimal, codes in x["prices"]:
            self.assertEqual(minimal, [5, 17, 20])
            for i in range(1, 602):
                rounded = lambda x, i=i: (x + i * 10**6) // (i * 2 * 10**6)
                distinguish = sum(rounded(a) != rounded(b) for a, b in x["fees"][:5:2])
                current = [v for j, v in codes if j <= i][-1]
                self.assertEqual(current, [int(distinguish >= 2)] * 2)

    def test_lines(self):
        m = data("mark")
        self.assertEqual(m["prior"], [57, 895042, 0])
        self.assertEqual(sum(r[-1] for r in m["lines"]), 1160)
        self.assertEqual(sum(v for _, v in data("sparse")), 1160)
        for values in m["fees"].values():
            self.assertIn([11, 0, 73, 67, 65, [4, 5]], values)
        for suppliers, _, rows in m["route"]:
            self.assertEqual(min(map(min, rows)), 129)
            self.assertEqual(suppliers["211"], [75])

    def test_stock(self):
        x = data("second")
        self.assertEqual([r[0] for r in x["stock"]], [6, 3, 3])
        for n, rows in x["stock"]:
            for _, _, b, ok, bad in rows:
                self.assertTrue(set(b) <= stock.m.B)
                self.assertEqual(len(ok) + len(bad), n)
        t = x["labels"]["total"]
        self.assertEqual(t["full"] + t["never"], 118148)
        self.assertEqual(t["scans"], 132300)

    def test_global(self):
        x = data("global")
        self.assertEqual(set(x["K"]), stock.m.SINGLE - {1243} | {1418, 1424})
        self.assertEqual(x["retained"] + len(x["patch"]), 650)
        self.assertEqual(dict(x["patch"])[7717535748], 1418)
        self.assertEqual(x["exposed"][0][-1], [487, 1418, 1428, 1429])
        self.assertEqual(
            dict(x["voucher"]), {-1: 5980} | dict.fromkeys(stock.m.B, 5949)
        )
        for n, k, slacks in [
            ("single", 18, [560, 326, 92]),
            ("first", 17, [7282, 4318, 1354]),
        ]:
            value, work, rows = x["prices"][n]
            weight = next(w for _, w, d, cols in rows if set(cols) == stock.m.B)
            self.assertEqual([k * value - work - j * weight for j in range(3)], slacks)
            self.assertGreater(
                next(w for _, w, d, cols in rows if len(cols) == 7), slacks[-1]
            )

    def test_paths(self):
        x = data("eight")
        self.assertTrue(x["physical"])
        for q in x["records"]:
            self.assertEqual(q["record"][5], 256)
            self.assertEqual(sum(n for _, n in q["levels"]), 256)
            self.assertEqual(len(q["solutions"]), q["record"][8])

    def test_orders(self):
        x = data("depth")
        self.assertEqual((x["fixed"], x["events"].count(0)), (14922, 11))
        for key in ("any", "three"):
            d = x[key]
            self.assertEqual(len(d["certificate"]), 46)
            self.assertEqual(min(v for v, _ in d["certificate"]), 0)
            _, _, r, e, _, _ = d["policy"]
            self.assertEqual(r * Fraction(d["rate"]) + e, 14922 - 48)
        self.assertGreaterEqual(
            Fraction(x["any"]["rate"]), Fraction(x["three"]["rate"])
        )
        y = data("threshold")
        self.assertEqual(y["scaled_margins"][:2], [[0, 26], [39, 14]])
        self.assertEqual(y["price_upper"], "145/218")
        self.assertEqual(y["policy"], "(24 s1323/1086 s4563/9873)")
        for fee in (0, 1, 7, 48):
            u = Fraction(3963 - fee, 5886)
            self.assertEqual(1086 + 9873 + fee + 5886 * u, 14922)
            self.assertGreaterEqual(u, Fraction(y["price_upper"]))
        self.assertEqual(len(y["scaled_margins"]), 46)
        self.assertEqual(min(y["scaled_margins"])[0], y["gap"])
        self.assertEqual(
            Fraction(y["price_upper"]), Fraction(145 * 5886 - y["gap"], 218 * 5886)
        )


if __name__ == "__main__":
    unittest.main()
