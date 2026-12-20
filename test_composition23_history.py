"""Independent checks for the nine XXIII history panels."""

import json
import unittest
from collections import Counter
from itertools import combinations
from math import comb

from composition.campaign23 import ARCHIVE
from composition.geometry import basis
from composition.twentythree import boxes, chiral, eml, jets, marks, pascal, targets


def saved(panel, root=ARCHIVE):
    return json.loads((root / (panel + ".json")).read_text())


class History(unittest.TestCase):
    def test_jumps(self):
        data = saved("jets")
        for s in range(1, 7):
            j = 3**s
            self.assertIn((j, 3 * j - 1 - s, 3 * j), jets.levels(2 * j)[1])
        for r in data["towers"]:
            d = r["power"]
            q = max(r["exponents"][-1][0])
            for t in range(-d, d + 1):
                a, b = (sum(x * t**h for h, x in enumerate(r[k])) for k in ("a", "b"))
                self.assertEqual(a * t**d + b * (t - 3) ** d, 3**q)
        self.assertEqual(sum(v for _, v in data["missed"]), len(data["jumps"]))

    def test_repairs(self):
        for table in saved("packing")["tables"]:
            r = table["counts"]
            self.assertEqual((r["misses"], r["regret"]), (0, 0))
            one = {tuple(k): v for k, v in table["single"]}
            for pair, row, first, penalty, lex in table["pairs"]:
                a, b = map(tuple, pair)
                self.assertEqual(tuple(first), min((a, b), key=lambda k: (one[k][3], k)))
                self.assertEqual(penalty, 0)
                self.assertEqual(lex, one[b][2] - min(one[a][2], one[b][2]))
            challenge = table["challenge"]
            self.assertEqual(challenge["trials"], comb(47, 3) - comb(44, 3))
            self.assertGreater(challenge["frozen_miss"], 0)
            self.assertEqual(challenge["gap_miss"], 0)
            audit = table["audit"]
            self.assertEqual(sum(v for _, v in audit["histogram"]), comb(47, 3))
            self.assertEqual(len(audit["errors"]), int(not table["joint"]))
            self.assertEqual(len(audit["omitted"]), 1 + int(table["joint"]))
            for drops, choice, loss, children in audit["errors"]:
                self.assertEqual(loss, 63)
                self.assertEqual(children[drops.index(choice)][2], 63)
                self.assertEqual(min(c[2] for c in children), 0)
            for _, _, _, _, _, future in table["histories"]:
                self.assertEqual(len(future), 49)

    def test_pascal(self):
        data = saved("pascal")
        self.assertEqual(
            [[r["rank"] for r in a["observations"]] for a in data["checks"]],
            [[1, 9, 25, 30], [1, 9, 20]],
        )
        for mu, rank in data["controls"]:
            self.assertEqual(rank, 5 + (len(set(mu)) != 1))
        for mu in ((5, 1, 1), (1, 5, 2), (4, 4, 1)):
            self.assertEqual(pascal.three_slots(mu), 6)
        for t in data["checks"]:
            for slots in combinations(range(5), len(t["observations"]) - 2):
                counts = Counter()
                for w, z in zip(t["words"], t["alternating"]):
                    counts[tuple(w[j] for j in slots)] += z
                self.assertFalse(any(counts.values()))

    def test_marks(self):
        row = next(r for r in saved("marks")["records"] if r["t"] == 1118792 and r["recipes"] == 68)
        old = next(
            r for r in saved("marks", ARCHIVE.parent / "campaign22")["cases"] if r["t"] == 1118792
        )
        panel = old["panels"][row["menu"]]
        masks = panel["masks"]
        asks = [panel["labels"].index(x) for x in panel["order"]]
        tasks = marks.outcomes(panel, old)
        result, _ = marks.optimize(tuple(range(68)), masks, asks, tasks)
        self.assertEqual(result, (6, 5, 8, 8, 0))
        for _, n, pre, upper in row["rows"]:
            self.assertEqual((n, pre[:4], upper), (68, [6, 5, 8, 8], [3, 5, 5, 5]))

    def test_tree_codes(self):
        data = saved("targets")
        rotations = saved("rotations")
        self.assertEqual(sum(a[-1] for r in data["rows"] for a in r["paths"]), 24576)
        for f, r in zip(rotations, data["rows"], strict=True):
            for m, k, path in f["subsets"]:
                graph = f["graphs"][(m & -m).bit_length() - 1]
                nodes, compiled, live = targets.compile_path(graph, path)
                self.assertEqual((len(nodes), len(compiled)), (15, k))
                for label in ("p", "q", "z"):
                    self.assertEqual(live[f[label]], targets.signs(f[label]))
            for order, trace in r["transports"]:
                self.assertEqual(trace[-1][2:4], trace[0][:2])
                for a, b, x, y, _, fail, cols in trace:
                    self.assertTrue(fail)
                    self.assertEqual(len(basis(cols)), 13)
                    self.assertEqual(targets.recode(cols, b), y)
                    self.assertNotEqual(fail[1], fail[2])

    def test_eml(self):
        columns, rows, expected = eml.walsh_data()
        self.assertEqual(expected, saved("eml")[2]["outputs"])
        for name, program in eml.circuits().items():
            f = eml.walsh_program(program)
            for x, y in zip(rows, expected):
                self.assertEqual(eml.apply(f, x), y)
            plan = next(r for r in saved("eml") if r["name"] == name)
            carry, best = plan["policies"][1], plan["policies"][3]
            self.assertLess(best["source"]["ops"], carry["source"]["ops"])
            self.assertGreater(best["eml"]["ops"], carry["eml"]["ops"])

    def test_signed_ring(self):
        # Crossing the wrapped pair of rows changes the sign of one frequency.
        rows = [tuple((h - j) * (-1) ** h for j in range(16)) for h in range(19)]
        all_rows, top = boxes.Ring(True), boxes.Ring(False)
        for start in range(11):
            a, x = boxes.requests(rows[start : start + 9])
            vals = boxes.b.direct(a, x)
            _, actual = all_rows.query_at(start, x, a)
            self.assertEqual(vals, actual)
            _, (winner, score, atom) = top.query_at(start, x, a)
            r = boxes.b.maximum_only(a, x)
            self.assertEqual((winner, score, atom), (x[r["winner"]], r["score"], r["atom"]))

    def test_chiral(self):
        data = saved("chiral")
        self.assertEqual([r["data"]["span"] for r in data["rows"]], [34, 51, 58])
        self.assertEqual([r["best"]["bits"][-1][0] for r in data["response"]], [92, 94])
        self.assertEqual(
            [max(r["caps"][i] for r in data["adaptive"]) for i in range(4)], [100, 100, 8, 8]
        )
        delayed = data["rows"][1]
        for plan in delayed["plans"][:4]:
            self.assertEqual(plan["answers"], 3584)
            self.assertEqual(
                chiral.runs(delayed["data"]["weights"], plan["blocks"])["answers"], 3584
            )
        for row in data["adaptive"]:
            for keys, p in row["keys"]:
                sig = set()
                for state, path in zip(row["states"], row["paths"]):
                    used = 0
                    phase = 0
                    seq = []
                    for copy, mask in path:
                        if phase != copy:
                            phase, used = copy, 0
                        self.assertFalse(mask & used)
                        used |= mask
                        seq.append((used & ~state).bit_count())
                    sig.add(tuple(seq))
                self.assertEqual(len(sig), len(row["states"]))

    def test_one_missing(self):
        # A positive reply consumes the missing label. Splitting that branch
        # again needs a reset. The negative branch can reuse the same current.
        solve = chiral.tree_solver()
        for n in range(2, 8):
            st = tuple((1 << n) - 1 - (1 << j) for j in range(n))
            for d in range(1, 5):
                for r in range(d):
                    cap = sum(comb(d, i) for i in range(r + 2))
                    worst = solve(st, 0, d, r)[0]
                    self.assertEqual(worst < 100, n <= cap)
                    if n <= cap:
                        self.assertEqual(worst, n - 1)

    def test_stock(self):
        data = saved("stock")
        self.assertEqual(len(data["named"]), 1)
        self.assertEqual(len(data["minima"]), 2)
        self.assertEqual(len(data["outer"]), 210)
        for row in data["outer"]:
            self.assertEqual(sum(v for _, v in row["deficits"]), 720)
            self.assertEqual(row["counts"]["literal"], 0)
        for _, scan in data["scans"]:
            self.assertEqual(scan["services"], 35623)
            self.assertEqual(scan["counts"]["pairs"], comb(35623, 2))
            self.assertEqual(scan["counts"].get("executable", 0), 0)
            minima = [set(dict(t)) for t in data["minima"]]
            (shared,) = set.intersection(*minima)
            self.assertTrue(shared.startswith("48efe04"))
            self.assertEqual(scan["layers"], [25])
            self.assertIn(shared, scan["absent"])
            self.assertFalse(any(shared in group for group, _, _ in scan["profiles"]))
            cover = both = net = 0
            for i, (a, u, x) in enumerate(scan["profiles"]):
                for j, (b, v, y) in enumerate(scan["profiles"]):
                    count = x * (y - (i == j))
                    need = any(all(w in a or w in b for w in m) for m in minima)
                    ready = u + v >= scan["r2_needed"]
                    cover += count * need
                    net += count * ready
                    both += count * ready * need
            for expected, key in [(cover, "covered"), (net, "r2"), (both, "both")]:
                self.assertEqual(expected, 2 * scan["counts"].get(key, 0))


if __name__ == "__main__":
    unittest.main()
