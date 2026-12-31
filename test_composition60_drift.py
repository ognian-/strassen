"""LX. Independent checks of hidden flags, gain timing and a nested inverse."""

import json
import math
import unittest
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import numpy as np
from scipy.special import betainc, poch

from composition.fiftyeight.radial import law
from composition.sixty import drift, driftaperture, driftinverse, driftlocked

ROOT = Path(__file__).parent / "artifacts"
D = ROOT / "campaign60"


def get(name):
    return json.loads((D / (name + ".json")).read_text())


def pair(x, y, sign, a, b):
    # Direct sum over two uniform-chain states, no mass update routines.
    plus = (
        (4, 4, 5, 2, 5),
        (4, 4, 3, 6, 3),
        (5, 3, 4, 4, 4),
        (2, 6, 4, 4, 4),
        (5, 3, 4, 4, 4),
    )

    def outcome(t, i, f):
        p = min(1, (5 - i) * t)
        return p if f else 1 - p

    return sum(
        Q(plus[i][j] if sign > 0 else 8 - plus[i][j], 100)
        * outcome(x, i, a)
        * outcome(y, j, b)
        for i, j in product(range(5), repeat=2)
    )


class TestDrift(unittest.TestCase):
    def test_faces(self):
        z = get("drift")
        old = json.loads((ROOT / "campaign59/replies.json").read_text())
        self.assertEqual(z["uninterrupted"], old["1111"]["guarantee"])
        self.assertEqual(z["ideal"], old["choice"]["guarantee"])
        self.assertEqual(
            [r["score"] for r in z["benchmarks"]],
            [old[k]["guarantee"] for k in ("4", "planned")],
        )
        self.assertEqual(z["prefixes"]["named"][0]["score"], old["211"]["guarantee"])
        self.assertEqual(z, json.loads(json.dumps(drift.run(), default=str)))

    def test_dual_and_perturbed_or(self):
        z = get("drift")
        lo, hi = Q(z["ideal_prior"]), Q(z["uncut_prior"])
        self.assertGreater(Q(z["false_upper_at_10"]), Q(z["ideal"]))
        kinds = {
            pair(x, y, 1, 1, 1) / pair(x, y, -1, 1, 1)
            for x, y in product(drift.KNOTS[1:], repeat=2)
        }
        self.assertEqual(kinds, {1, Q(539, 541)})
        for record in z["drift"]:
            delta = Q(record["ppm"]) / 10**6
            for sign in (-1, 1):
                alpha = Q(1, 5) / (1 - delta)
                beta = Q(1, 2) / (1 - delta)
                corners = [
                    pair((1 + i) * alpha, (1 + j) * beta, sign, 0, 0)
                    for i, j in product((delta, -delta), repeat=2)
                ]
                lhs = max(corners) if sign > 0 else min(corners)
                ref = pair(Q(1, 5), Q(1, 2), sign, 0, 0)
                self.assertEqual(
                    ref - lhs, 0 if sign > 0 else Q(record["conditional_minus_loss"])
                )
            f = Q(record["critical_fee"])
            self.assertEqual(
                Q(z["ideal"]) - Q(record["uncalibrated"]),
                Q(z["original_seed"]) * Q(81, 100) * f,
            )
        self.assertGreater(Q(z["drift"][3]["advantage"]), 0)
        self.assertEqual(Q(z["drift"][4]["advantage"]), 0)
        for _, pt, poly in z["all_rates"]["tab"]:
            for p in (lo, hi):
                f = lambda v, p=p: p * Q(v[0]) + (1 - p) * Q(v[1])
                self.assertEqual(f(pt), max(map(f, poly)))

    def test_interior_bernstein(self):
        tab = get("drift")["all_rates"]["tab"]
        for t in (Q(1, 128), Q(2, 7), Q(1, 2), Q(9, 10)):
            delta = t / 10000
            weights = [v[0] * t**j * (1 - t) ** (6 - j) for j, v in enumerate(tab)]
            minus = sum(
                x * Q(v[1][1]) for x, v in zip(weights, tab, strict=True)
            ) / sum(weights)
            w = (1 + delta) / (1 - delta)
            self.assertEqual(minus, pair(w / 5, w / 2, -1, 0, 0))

    def test_private_bits(self):
        record = get("drift")
        dyadic = record["dyadic"]
        lo, hi = map(Q, dyadic["interval"])
        for j in range(1, dyadic["first"] + 1):
            q = Q(int(lo * 2**j) + 1, 2**j)
            self.assertEqual(q < hi, j == 21)
        self.assertEqual(q, Q(dyadic["coin"]))
        table = record["interior"]["tree"]
        self.assertEqual(table[0][0], "1/2")
        self.assertEqual(table[0][1][0][0], "1/5")
        self.assertEqual(table[0][2][0][0], "1/2")

    def test_gate_threshold(self):
        g = get("drift")["gates"]
        h = Q(11, 14) + Q(1, 14**3)
        v = 1 - h
        self.assertEqual(6 * v * Q(11, 14) - 1, Q(g["hidden"]) * v)
        self.assertGreater(Q(g["powers"]["26"]), Q(g["hidden"]))
        self.assertEqual(g["powers"]["27"], g["hidden"])
        self.assertEqual(Q(g["conjunction"]) * 2, Q(g["single"]))
        for _, p, t, s, _ in g["rows"]:

            def activate(y):
                return -math.expm1(4096 * math.log1p(-(y ** float(Q(g["u"])))))

            self.assertAlmostEqual(activate(t), p)
            self.assertAlmostEqual(activate(s) ** 2, p)

    def test_unlabelled_union(self):
        z = get("drift")["gates"]["weighted"]
        for q in (Q(1, 2), Q(1, 5), Q(3, 4)):
            actual = sum(r * q**i for i, r in z["mixed"]["polynomial"])
            self.assertEqual(actual, 1 - (1 - q**6) ** 2 * (1 - q**8))
        for record in z["matched"]:
            self.assertEqual(sum(record["binary_logs"]), 1404)
        self.assertNotEqual(*[record["power"] for record in z["matched"]])

    def test_prefix_partition_prices(self):
        p = get("drift")["prefixes"]
        vals = {k: [Q(v["score"]) for v in z] for k, z in p.items()}
        self.assertEqual(vals["menu2"][1], vals["12"][1])
        self.assertLess(vals["012"][1], vals["menu2"][1])
        self.assertGreater(
            vals["menu3"][1],
            max(a[1] for k, a in vals.items() if k.startswith("merge")),
        )
        self.assertGreater(vals["named"][1], vals["menu3"][1])
        self.assertEqual(vals["named"][3], vals["merge02"][3])
        self.assertGreater(vals["named"][3], vals["menu2"][3])
        self.assertGreater(vals["012"][3], vals["012"][2])


def tapes(m):
    # Independent quadrature for the real tap. Keep every stride and every start.
    c = np.cos(np.arange(2 * m) * np.pi / m)
    nodes, weights = np.polynomial.legendre.leggauss(136)
    r = (nodes + 1) / 2
    b = np.array(
        [
            np.sum(weights * (1 - r) ** 2 * (1 - r * t) / (1 - 2 * r * t + r * r)) / 2
            for t in c
        ]
    )
    return (4 + c) / 12, b


def streams(m, a, word):
    days = np.arange(1, len(word) + 1) * word
    histories = []
    for n in (m, 2 * m):
        coords = np.array(
            [(i, j) for i, j in product(range(n), repeat=2) if math.gcd(j, n) == 1]
        )
        z = (coords[:, 0, None] + coords[:, 1, None] * days) % n
        histories.append(a[(2 * m // n) * z].T)
    return histories


def passes(m, a, word, cal, ppm):
    xx, yy = streams(m, a, word)
    hits = np.zeros((xx.shape[1], yy.shape[1]), np.uint8)
    for i, (x, y) in enumerate(zip(xx, yy, strict=True), 1):
        gap = np.abs(x[:, None] - y)
        gain = (0 if i in cal else ppm / 1e6) * (x[:, None] + y)
        hits += gap > 0.0005 + gain
    return hits.min() >= (2 if len(word) == 4 else 1)


class TestPolygon(unittest.TestCase):
    def test_all_sensor_enclosures(self):
        z = get("driftaperture")
        for r in z:
            m = r["m"]
            self.assertEqual([list(c) for c in driftaperture.sensors(m)], r["reports"])
            for i, obs in enumerate(tapes(m)):
                np.testing.assert_allclose(
                    obs[: m + 1],
                    np.asarray(r["reports"][i]) / 10**14,
                    atol=2e-13,
                    rtol=0,
                )

    def test_tariffs_and_witnesses(self):
        z = get("driftaperture")
        for r in z:
            m = r["m"]
            a, b = tapes(m)
            self.assertTrue(passes(m, a, [1, 1], (), 10))
            self.assertEqual(passes(m, b, [1, 1], (), 10), m == 15)
            self.assertTrue(passes(m, b, [1, -1], (), 10))
            cases = r["phases"]["independent"]["cases"]
            high = next(c for c in cases if c["ticks"] == 4 and c["ppm"] == 5000)
            for _points, _count, (word, cal) in high["fronts"][2]:
                for tap in (a, b):
                    self.assertTrue(passes(m, tap, word, cal, 5000))
            target = (
                [(0, 2), (2, 1), (3, 0)]
                if m == 15
                else [(0, 4), (1, 3), (2, 2), (5, 0)]
            )
            self.assertEqual([tuple(row[0][-2:]) for row in high["fronts"][1]], target)
            self.assertEqual(high["coverage"][2], 512 if m == 15 else 1598)
            self.assertEqual(
                r["old"][1],
                [779611, 1330457, 1930288, 5409403]
                if m == 15
                else [394897, 394897, 949618, 3860140],
            )
            if m == 15:
                for refs in ((), (1,), (2,)):
                    self.assertFalse(passes(m, b, [1, 1], refs, 32))

    def test_locked_witnesses(self):
        for r in get("driftlocked"):
            m = r["m"]
            obs = tapes(m)
            for item in r["report"]:
                y = obs[item["observer"]]
                s, t, g, h = item["witness"]
                dates = np.asarray(item["gaps"]) + 1
                a, b = (y[(s + g * dates) % (2 * m)], y[(t + h * dates) % (2 * m)])
                eps = item["ppm"] / 10**6

                def enough(u, v, d, eps=eps):
                    lo = max(1, np.max((v - 2 * d / (1 - eps)) / u))
                    hi = min((1 + eps) / (1 - eps), np.min((v + 2 * d / (1 - eps)) / u))
                    return lo <= hi

                lo, hi = 0, 0.1
                for _ in range(55):
                    d = (lo + hi) / 2
                    if enough(a, b, d) or enough(b, a, d):
                        hi = d
                    else:
                        lo = d
                self.assertAlmostEqual(hi, float(Q(item["fixed"])), places=12)
                self.assertLessEqual(item["certified"][1], item["certified"][0])
            rows = next(
                c
                for c in r["report"]
                if c["ppm"] == 5000 and c["ticks"] == 4 and c["observer"] == 1
            )
            self.assertEqual(rows["certified"], [19, 8] if m == 15 else [0, 0])

    def test_determinant_witness(self):
        v = ((10**13, 10**13 + 10**10), (10**13 + 10**10, 10**13))
        self.assertTrue(all(driftlocked.threshold((x,), 5000) == 0 for x in v))
        self.assertGreater(driftlocked.threshold(v, 5000), 0)


class TestInverse(unittest.TestCase):
    def test_series_and_clocks(self):
        for t in (0.1, 0.25, 1, 3, 100, 1e4):
            self.assertAlmostEqual(
                float(np.exp(-3 * driftinverse.psi(t))),
                float(law(t, "original3", 160)),
                places=11,
            )
        for j in (3, 19, 80):
            for s in (0.05, 0.25, 0.5):
                total = sum(
                    poch(2.5, k) * (1 - s) ** k / math.factorial(k) for k in range(j)
                )
                self.assertAlmostEqual(total * s**2.5, betainc(2.5, j, s), places=11)

    def test_calibration(self):
        z = get("driftinverse")
        for row in z["samples"]:
            j = row["limit"]
            self.assertEqual(sum(row["histogram"]), j**3)
            self.assertLess(Q(row["rounding"]), Q(1, 10**12))
            self.assertEqual(row, driftinverse.acquired(j))
            mass = row["successes"] / row["calibrations"]
            inverse = sum(
                poch(1.5, k) / math.factorial(k) * sum(row["histogram"][k + 1 :]) / j**3
                for k in range(j)
            )
            self.assertAlmostEqual(row["estimate"], mass - inverse, places=11)

    def test_identification(self):
        z = get("driftinverse")
        for k, r in enumerate(z["laws"][:9]):
            high = z["laws"][k + 9]
            self.assertLess(abs(r["truncated"] - high["truncated"]), 6e-7)
            if r["h"] == 65536:
                self.assertEqual(17, r["bits"])
            if r["h"] >= 4096:
                self.assertEqual(
                    min(
                        range(3),
                        key=lambda j, r=r: abs(
                            float(driftinverse.TARGETS[j]) - r["truncated"]
                        ),
                    ),
                    k // 3,
                )
        for r in z["thresholds"]:
            self.assertEqual(r["both_unknown_ppm"] > 10, r["h"] != 65536)
            self.assertGreater(r["one_unknown_ppm"], 10)
