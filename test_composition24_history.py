"""Independent algebra, costs and prefix checks for the XXIV history panels."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial, prod

from composition.campaign24 import ARCHIVE
from composition.twentyfour import jets, packing, pascal, witness


def saved(panel, root=ARCHIVE):
    return json.loads((root / (panel + ".json")).read_text())


class History(unittest.TestCase):
    def test_jets(self):
        for row in saved("jets"):
            j, a, b = row["j"], row["a"], row["b"]
            # Invert the second-order binomial in one pass by the formal derivative.
            vals = [1, j * (a + b)]
            for h in range(1, j):
                k, z = divmod(
                    (h + j) * (a + b) * vals[-1] - (h - 1 + 2 * j) * a * b * vals[-2], h + 1
                )
                self.assertEqual(z, 0)
                vals.append(k)
            self.assertEqual(
                [Fraction(v, 6 ** (2 * j + h)) for h, v in enumerate(vals)],
                [Fraction(x, row["clearing"]) for x in row["coeff"]],
            )
            for data in row["measurements"]:
                p = data["prime"]
                self.assertEqual(data["levels"][-2:], jets.theorem(a, b, j, p))
                self.assertEqual(data["smith"], sorted(data["smith"]))
                self.assertEqual(sum(data["smith"]), 2 * j * (j + 1))
        for j in (3, 5, 7, 9, 13, 17, 21, 31, 33, 81):
            for a, b in product(range(-2, 4), repeat=2):
                v = jets.inverse(a, b, j)
                for p in (2, 3) if j in (3, 9, 81) else (2,):
                    self.assertEqual(jets.profile(v, p)[-2:], jets.theorem(a, b, j, p))

    def test_witness(self):
        data = saved("witness")
        self.assertEqual(data["control"]["minimum"][-1][1], [None, [9, 4, [-4, -6, -6, -9]]])
        for r in data["logs"]:
            j, a, b = r["j"], r["a"], r["b"]
            self.assertEqual(r["left"][0], j * 6 ** (j - 1))
            self.assertEqual(r["left"][1] - r["right"][1], j * (a - b) * 6 ** (j - 2))
            self.assertEqual(bool(r["minor_gcd"]), a != b)
            for k, same, details, menu, amplitudes, test in r["checks"][1]:
                masks = [set(t[2]) for t in details if t[1]]
                need = 0 if not masks else 1 if set.intersection(*masks) else 2
                self.assertEqual(len(menu), need)
                self.assertTrue(all(set(menu) & v for v in masks))
                self.assertFalse(test[2])
                self.assertEqual(bool(test[1]), bool(test[-1]))
        r = next(r for r in data["logs"] if (r["j"], r["a"], r["b"]) == (3, -2, 2))
        A, B = ([x // r["content"] for x in r[side]] for side in ("left", "right"))

        def score(u, v):
            return tuple((u * x + v * y) % 6 for x, y in zip(A, B))

        self.assertEqual(score(0, 2), score(1, 1))
        self.assertEqual(witness.evaluate(A, B, 1, False)[3], [0, 2])

    def test_packing(self):
        report = saved("packing")
        pairs = list(combinations(range(47), 2))
        for row in report["rows"]:

            def clipped(v):
                return v[row["winner"]] - min(v)

            loss = {p: clipped(v) for p, v in zip(pairs, row["costs"], strict=True)}
            cert = row["certificates"]
            early_min = row["minimax"]["minimum"]
            for name in ("common", "first", "ties"):
                self.assertEqual(early_min[name], cert[1]["winners"])
            self.assertEqual(early_min["bill"], cert[-1]["winners"])
            self.assertEqual(
                [v["winners"] for v in cert],
                [[[9]], [[9]], [[9, 26]]] if row["joint"] else [[[0, 26]]] * 3,
            )
            for r in cert[-1]["winners"]:
                for v in row["costs"]:
                    self.assertEqual(clipped(v), max([0] + [v[row["winner"]] - v[i] for i in r]))

            def check(Q):
                return [loss[tuple(sorted(set(Q) - set(g)))] for g in combinations(sorted(Q), 2)]

            case = row["controls"]["one"]["example"]
            if case:
                self.assertEqual(case[-2], check(list(combinations(range(47), 4))[case[0]]))
            early = row["undisclosed"]
            self.assertEqual(len(early["common"]), comb(47, 3))
            triple, worst, futures = early["failure"]
            self.assertEqual(min(worst) > 0, True)
            for h, score in futures:
                Q = sorted([*triple, h])
                bills = dict(zip(combinations(Q, 2), check(Q)))
                self.assertEqual(
                    score, [min(v for pair, v in bills.items() if k in pair) for k in triple]
                )
        self.assertEqual(report["control"]["errors"][0][2], 63)
        engine = packing.Pricing()
        for keys, v in report["support"]:
            rows = [engine.rows[i][j] for i, j in keys]
            A = set(v["cut"])
            for p, (ids, cols, ranks, det, vals) in zip((2, 3), v["bases"]):

                def rank(indices):
                    return len(packing.echelon(rows, p, sorted(indices))[0])

                self.assertEqual(rank(v["common"]), len(v["common"]))
                self.assertEqual(rank(v["union"]), len(ids))
                self.assertEqual(
                    rank(A if p == 2 else set(range(len(rows))) - A), v["bound"][p - 2]
                )
                self.assertEqual(det % p == 0, False)
            self.assertEqual(sum(v["bound"]), len(v["common"]))
        # A case with provably incompatible single-row supports.
        split = packing.shared([[2], [3]])
        self.assertEqual(split["common"], [])
        self.assertEqual(split["union"], [0, 1])

    def test_marks(self):
        logs = saved("marks")
        old = saved("marks", ARCHIVE.parent / "campaign22")
        self.assertEqual((logs["totals"]["histories"], logs["totals"]["families"]), (515903, 1384))
        for t, menu, pre, mid, early in [(1118792, 0, 8, 8, 6), (1196568, 1, 6, 5, 3)]:
            record = next(x for x in logs["cases"] if x["t"] == t and x["menu"] == menu)
            n, side, ids, tree = record["examples"]["gap"]
            row = next(x for x in record["rows"] if x[0] == side)
            self.assertEqual([x[2] for x in row[2:5]], [pre, mid, early])
            source = next(x for x in old["cases"] if x["t"] == t)
            panel = source["panels"][menu]
            masks = panel["masks"]
            L = len(panel["labels"])
            base = sum(1 << j for j, label in enumerate(panel["labels"]) if label.bit_count() % 2)
            tags = {1 << j for j in range(L)}
            tags.update({(1 << i) ^ (1 << j) for i in range(L) for j in range(L)})

            def traverse(keys, node):
                if isinstance(node, list):
                    i, a, b = node
                    left = [h for h in keys if masks[h] >> i & 1]
                    r = [h for h in keys if h not in left]
                    self.assertTrue(left and r)
                    return 1 + max(traverse(left, a), traverse(r, b))
                self.assertEqual(-node, sum(1 << ids.index(k) for k in keys))
                for tag in tags:
                    avail = []
                    for k in keys:
                        wanted = (base ^ tag) & masks[k]
                        choices = {
                            i
                            for i, m in enumerate(masks)
                            if m & wanted == wanted and source["valid"][i]
                        }
                        avail.append(choices or {-1})
                    self.assertTrue(set.intersection(*avail))
                    prices = {min(source["cost"][i] if i >= 0 else -1 for i in g) for g in avail}
                    self.assertEqual(len(prices), 1)
                return 0

            self.assertEqual(traverse(ids, tree), pre)

    def test_pascal(self):
        report = saved("pascal")
        self.assertEqual(len(report["steps"]), 38)
        self.assertEqual(sum(r["ray"]["defect"] != "0" for r in report["steps"]), 8)
        self.assertEqual(report["sharp"]["one"], 18)
        for t in report["checks"]:
            mu = t["content"]
            self.assertEqual(sum(t["classes"]), factorial(sum(mu)) // prod(map(factorial, mu)))
            self.assertEqual(t["threshold"], 2 + int(len(set(mu)) == 1))
            self.assertEqual(t["pairs"][1][1], 24 - int(t["threshold"] == 3))
        kernel = Counter()
        for w in pascal.words((2, 2, 2, 2)):
            sign = pascal.SIGNS[pascal.ORDERS.index(tuple(dict.fromkeys(w)))]
            for a, b in combinations(range(8), 2):
                kernel[a, b, w[a], w[b]] += sign
        self.assertFalse(any(kernel.values()))

    def test_chiral(self):
        for t in saved("chiral"):
            n, k = t["n"], t["k"]
            for mode in ("fixed", "adaptive"):
                for r in t[mode]:
                    self.assertEqual(r["depth"], max(len(p) for p in r["mixed"]["paths"]))
                    hits = set()
                    decisions = {}
                    states = [s for s in range(1 << n) if s.bit_count() == k]
                    for s, path in zip(states, r["mixed"]["paths"], strict=True):
                        T = cost = resets = 0
                        answers = []
                        for m, fresh in path:
                            self.assertEqual(
                                decisions.setdefault(tuple(answers), (m, fresh)), (m, fresh)
                            )
                            if fresh:
                                T = 0
                            resets += fresh
                            self.assertFalse(T & m)
                            T |= m
                            h = (s & m).bit_count()
                            a = (s & T).bit_count()
                            cost += m.bit_count() + 3 * fresh + h * h + t["bits"][a]
                            answers.append(a)
                        self.assertLessEqual(cost, r["mixed"]["mixed"])
                        self.assertLessEqual(resets, r["resets"])
                        hits.add(tuple(answers))
                    self.assertEqual(len(hits), comb(n, k))
                    if mode == "fixed":
                        self.assertTrue(all(p == path for p in r["mixed"]["paths"]))
        t = saved("chiral")[-1]
        self.assertEqual([t[m][1]["mixed"]["mixed"] for m in ("adaptive", "fixed")], [68, 72])

    def test_eml(self):
        report = saved("eml")
        for size, e, stats, starts in report["chain"]["widths"]:
            for a, b in starts:
                self.assertEqual(a, [17 * size, 34, 33 + size])
                self.assertEqual(b[1:], [37, 36 + size])
            for h, (a, b) in enumerate(starts):
                self.assertEqual(b[0], 209 * size - 10 * int((-h) % 16 < size))
        # Enumerate all 2^15 contiguous partitions independently of the DP.
        blocks = {
            (i, j): (s, lowered, max(u, v))
            for i, j, s, lowered, u, v in report["frontier"]["blocks"]
        }
        direct = {}
        for mask in range(1 << 15):
            i = x = y = c = 0
            for j in range(1, 17):
                if j == 16 or mask >> (j - 1) & 1:
                    u, v, k = blocks[i, j]
                    x += u
                    y += v
                    c = max(c, k)
                    i = j
            direct[c, x, y] = True
        fresh = [(c, x, y) for c, x, y in direct] + [(63, 87, 2101)]
        for p in report["frontier"]["policies"]:
            blocks = {
                (i, j): (s, lowered, u, v)
                for i, j, s, lowered, u, v in report["frontier"]["blocks"]
            }
            for cap, (a, b, reset), total, starts, choices in p["table"]:
                affordable = [(s, lowered) for k, s, lowered in fresh if k <= cap]
                self.assertEqual(
                    (a, b),
                    min(affordable, key=lambda pair: pair if p["cost"] == "source" else pair[::-1]),
                )
                if reset.rstrip()[-1].isdigit():
                    i = x = y = 0
                    for j in map(int, reset.split()):
                        s, lowered, u, v = blocks[i, j]
                        self.assertLessEqual(max(u, v), cap)
                        x += s
                        y += lowered
                        i = j
                    self.assertEqual((x, y, i), (a, b, 16))
                if cap == 43:
                    self.assertEqual(
                        total, [1671, 25107] if p["load"] == "batch" else [1259, 16347]
                    )
        for row in report["controls"]:
            actual = [Fraction(0)] * 4
            for i, f, g, L, R in row["seeds"]:
                actual = [
                    v + Fraction(2) ** (f + g) * L[j // 2] * R[j % 2] for j, v in enumerate(actual)
                ]
            self.assertEqual(actual, list(map(Fraction, row["programs"]["merged"]["matrix"])))
            self.assertEqual(
                [x - y - 8 * z for x, y, z in zip(row["target"], actual, row["Z"])],
                list(map(Fraction, row["L"])),
            )

    def test_stock(self):
        row = saved("stock")
        W = row["shared"]["witness"]
        source = dict(saved("stock", ARCHIVE.parent / "campaign22")["source"])
        self.assertEqual(len(source), row["initial"])

        def cell(body, i, j, k):
            return sum(r["factors"][0][i] * r["factors"][1][j] * r["factors"][2][k] for r in body)

        for steps, heights in [
            ([*W["steps"], W["target"]], W["heights"]),
            ([W["joint"], W["target"]], W["fused"]),
            (row["at_33"]["steps"], row["at_33"]["heights"]),
        ]:
            s = set(source)
            for op, h in zip(steps, heights, strict=True):
                inputs, outputs = [op[k + "_terms"] for k in ("required", "produced")]
                for index in product(range(9), repeat=3):
                    self.assertEqual(cell(inputs, *index), cell(outputs, *index))
                for v in inputs:
                    s.remove(v["term_sha256"])
                for v in outputs:
                    s.add(v["term_sha256"])
                self.assertEqual(len(s), h)
            self.assertEqual(h, 33 if len(steps) == 10 else 31)
        self.assertEqual(row["shared"]["cost"], 5)
        self.assertEqual(row["retained_pair"]["triples"], [[8, 7, 8], [8, 7, 7]])
        self.assertTrue(all(W["guards"].values()))
        self.assertTrue(all(row["at_33"]["guards"].values()))
        self.assertEqual(row["at_33"]["distances"], [[1, 2, 3, 2]] * 2)
        r, f, t = row["at_33"]["steps"][-3:]
        self.assertEqual(t, W["target"])
        self.assertEqual(r["required_counter"], f["produced_counter"])
        self.assertEqual(f["required_counter"], r["produced_counter"])
        self.assertEqual(row["control"]["counts"]["covered"], 0)


if __name__ == "__main__":
    unittest.main()
