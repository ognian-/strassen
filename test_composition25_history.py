"""Independent small certificates for the Campaign XXV history panels."""

import json
import unittest
from collections import Counter
from functools import cache
from itertools import product
from math import comb, factorial

from composition.campaign24 import ARCHIVE as PRIOR
from composition.campaign25 import ARCHIVE
from composition.twentyfive import (
    chiral,
    eml,
    jets,
    marks,
    packing,
    pascal,
    stock,
    witness,
)


@cache
def archive(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class History25(unittest.TestCase):
    def test_jets_new_sizes(self):
        for p, j in [(2, 5), (2, 7), (2, 15), (2, 39), (3, 81)]:
            for a, b in [(-9, 6), (11, 4), (1, -1), (7, 7), (-8, 8), (2, -4)]:
                series = jets.old.inverse(a, b, j)
                self.assertEqual(series, jets.series(a, b, j))
                e = jets.old.profile(series, p)[-1]
                for k, u, v in product((1, 2, 6), (-1, 5), (0, 1)):
                    q = p**k
                    after = jets.old.inverse(a + q * u, b + q * v, j)
                    self.assertEqual(e, jets.old.profile(after, p)[-1])
                    before = jets.old.local(series, p, e, k)
                    now = jets.old.local(after, p, e, k)
                    self.assertEqual(
                        jets.first_change(before, now),
                        jets.prediction(a, b, j, p, k, u, v),
                    )
                    self.assertFalse(
                        any((lhs - r) % (q // p) for lhs, r in zip(before, now))
                    )
        results = Counter()
        for row in archive("jets")["reverse"]:
            for key, n in row["counts"]:
                results[tuple(key)] += n
        self.assertEqual(results, {(True, True): 633, (False, True): 4467})

    def test_witness_intersections(self):
        for p, k, same in product((2, 3), (1, 2, 3), (False, True)):
            q = p**k
            for A, B in [
                ([2, 4, 0], [4, 2, 4]),
                ([3, 3], [6, 6]),
                ([3, 18], [6, 9]),
                ([0, 5], [0, -5]),
            ]:
                rows = []
                for x, y in product(range(q), repeat=2):
                    if same and x != y:
                        continue
                    rows.append(
                        (
                            tuple((u * x + v * y) % q for u, v in zip(A, B)),
                            tuple(u * x % q for u in A),
                        )
                    )

                def valid(index):
                    table = {}
                    return all(
                        table.setdefault(
                            (pool, left[index] if index is not None else 0), left
                        )
                        == left
                        for pool, left in rows
                    )

                loss, mask = witness.linear(A, B, p, k, same)
                self.assertEqual(bool(loss), not valid(None))
                if loss:
                    self.assertEqual(
                        mask, sum(1 << i for i in range(len(A)) if valid(i))
                    )
        results = archive("witness")
        counts = {tuple(key): v.bit_count() for key, rows, v in results["common"]}
        self.assertEqual(counts[27, False, "each", "first"], 27)
        self.assertEqual(counts[27, True, "each", "first"], 20)
        self.assertEqual(counts[27, False, "jet", "all"], 1)
        for row in results["panels"]:
            for t in row["measurements"]:
                for m in (t["first"], t["end"]):
                    a, b = m["two"], m["three"]
                    left, right = m["cover"]
                    self.assertTrue(
                        all(
                            i in left or j in right or not x & y
                            for i, x in enumerate(a)
                            for j, y in enumerate(b)
                        )
                    )
                    self.assertTrue(all(x & m["menu"] for x in a + b))
                    self.assertEqual(
                        m["menu"].bit_count() + len(left) + len(right), len(a + b)
                    )

    def test_packing_physical_tree(self):
        p = archive("packing")
        for t in p["tables"]:
            for triple, detail in t["cases"]:
                for z in detail:
                    for complete, h in enumerate(z["choices"]):
                        values = z["values"]
                        for rec, r in zip(h["adaptive"], packing.RESETS):
                            if rec is None:
                                continue
                            d, b, tree = rec

                            def verify(path, labels):
                                if not path:
                                    mask = 7
                                    for i in labels:
                                        mask &= values[i]
                                    if complete:
                                        self.assertEqual(
                                            len({values[i] for i in labels}), 1
                                        )
                                    self.assertTrue(mask)
                                    return 0, 0, 0
                                m, x, y = path
                                u = [i for i in labels if m >> i & 1]
                                v = [i for i in labels if not m >> i & 1]
                                self.assertTrue(u and v)
                                self.assertEqual(len(u), m.bit_count())
                                a, c, e = verify(x, u)
                                f, g, h = verify(y, v)
                                return (
                                    1 + max(a, f),
                                    len(u) + max(c, g),
                                    max(e + int(bool(a)), h),
                                )

                            length, cost, resets = verify(tree, list(range(44)))
                            self.assertEqual((length, cost), (d, b))
                            self.assertLessEqual(resets, r)
        self.assertEqual(p["control"][2], 63)
        self.assertEqual([len(x["cases"]) for x in p["tables"]], [261, 224])
        self.assertEqual(
            sum(
                row[0]["choices"][0]["adaptive"][0] is None
                for t, row in p["tables"][0]["cases"]
            ),
            11,
        )
        self.assertEqual(packing.depths(44), (43, 9, 6))

    def test_marks_common_answer(self):
        # Pairwise overlap with empty total intersection is insufficient.
        self.assertEqual(marks.blocks([(4, x, None) for x in (3, 5, 6)]), (3, 5, 6))
        self.assertEqual(marks.blocks([(1, 7, None), (2, 7, None)]), (1, 2))
        m = archive("marks")
        self.assertEqual(
            [m["counts"][k] for k in ("old_gap", "gap0", "gap1", "gap2")],
            [393, 388, 266, 260],
        )
        self.assertEqual(len(m["rejected"]), 24)
        p = m["optimizer"]
        self.assertEqual(
            [p["counts"][key] for key in ("gap0", "gap1", "gap2")], [391, 259, 249]
        )
        self.assertEqual(sum(a - b for pair, (a, b, c) in p["complete"]["rows"]), 2201)
        self.assertEqual(
            [
                sum(x["late"][h] < y["late"][h] for x, y in zip(m["rows"], p["rows"]))
                for h in range(3)
            ],
            [45, 16, 12],
        )
        self.assertEqual(
            sum(bad for pair, (bad, price, case) in m["complete"]["rows"]), 138852
        )
        for r in m["rows"]:
            if "trace" not in r:
                continue
            for limit, w in zip((0, 1, 10), r["trace"]):
                self.assertEqual(
                    marks.replay(r["states"], r["goal"], w[3], limit), tuple(w[:3])
                )

    def test_scalar_cells(self):
        for mu in ((1, 1, 2, 2), (2, 2, 2, 2)):
            total, one, pairs, triple = pascal.scalar_rows(mu)
            expected = Counter()
            for word in pascal.old.words(mu):
                j = pascal.old.ORDERS.index(tuple(dict.fromkeys(word)))
                for k, (u, v) in enumerate(pascal.old.PAIRS):
                    expected[k, 4 * word[u] + word[v], j] += 1
            for k, t, j in product(range(6), range(16), range(24)):
                self.assertEqual(pairs[k][t][j], expected[k, t, j])
        p = archive("pascal")
        for r in p["checks"]:
            weight = r["weighted"]
            self.assertEqual(
                weight["attachments"] - sum(r["content"]), weight["revisited"]
            )
            self.assertEqual(len(r["epochs"]), 24 if r["order"] == 3 else 12)
            if r["order"] == 2:
                for (i, x), (j, y) in r["epochs"]:
                    self.assertFalse(
                        set(pascal.old.PAIRS[i]) & set(pascal.old.PAIRS[j])
                    )
        self.assertEqual(len({tuple(z["delta"]) for z in p["controls"]}), 29)
        self.assertEqual(
            [t["collisions"]["disjoint"] for mu, t in p["finite"]], [74, 74]
        )

    def test_ordered_currents(self):
        q = archive("chiral")
        self.assertEqual(
            [b["raw"][1][0] - b["raw"][1][1] for b in q["bridge"]], [-1, -22, -602]
        )
        for r in q["bridge"][:2]:
            for i in (0, 1):
                data = chiral.literal(3, chiral.D, r["m"], i - 1)
                self.assertEqual([row[2] for row in data], r["raw"][i])
        case = q["panels"][1]
        self.assertEqual([len(row["fixed"]) for row in case["trials"]], [4, 5, 5, 4])
        self.assertEqual([t["bill"]["peak"] for t in case["trials"]], [9, 6, 6, 9])
        self.assertEqual([t["adaptive"]["cost"] for t in case["trials"]], [7] * 4)
        self.assertEqual(
            [t["bill"]["peak"] for t in q["panels"][2]["trials"]], [8, 8, 10, 8]
        )

    def test_equal_contents(self):
        q = archive("chiral")
        addresses = q["bridge"][0]["cells"]
        self.assertEqual(
            Counter(g for g, t in addresses), {0: 4, 1: 4, 2: 4, 3: 4, 4: 4, 5: 3}
        )
        self.assertTrue(all(t // 4 != t % 4 for g, t in addresses))
        coefficients = q["newton"]
        self.assertEqual(len(coefficients), 47)
        self.assertTrue(all(x > 0 for x in coefficients[:45]))
        self.assertEqual(coefficients[45:], [0, 0])
        self.assertEqual(chiral.universal(addresses), coefficients)
        for m in range(1, 48):
            residual = sum(
                x * (m - 2) ** j for j, x in enumerate((42, 180, 284, 217, 83, 13))
            )
            factor = (
                2**68
                * 3**23
                * m**21
                * (3 * m - 1)
                * (2 * m - 1) ** 4
                * (4 * m - 3) ** 12
                * (2 * m - 3)
                * residual
            )
            self.assertEqual(
                factor, sum(comb(m - 1, k) * x for k, x in enumerate(coefficients))
            )
        m = 91
        rows = chiral.shape(m)
        self.assertEqual(
            chiral.determinant([rows[g][t][:-1] for g, t in addresses]),
            sum(comb(m - 1, k) * x for k, x in enumerate(coefficients)),
        )
        for i, b in enumerate(q["signed"], 1):
            self.assertEqual(b["cells"], addresses)
            self.assertEqual(b["raw"][1][0] - b["raw"][1][1], chiral.signed_gap(i))
            pairs = pascal.scalar_rows((i,) * 4)[2]
            determinant = chiral.determinant(
                [*[pairs[g][t] for g, t in addresses], b["rows"][1]]
            )
            scale = factorial(4 * i) // (24 * factorial(i) ** 4) * i**2
            denom = factorial(4 * i) // factorial(4 * i - 4)
            cofactor = sum(comb(i - 1, k) * x for k, x in enumerate(coefficients))
            self.assertEqual(
                determinant * denom**23, cofactor * scale**23 * chiral.signed_gap(i)
            )
        self.assertEqual(
            chiral.difference(3, chiral.SIGNED, 9, 0)[2], chiral.signed_gap(9)
        )

    def test_signed_block_limits(self):
        r = archive("eml")
        previous = json.loads((PRIOR / "eml.json").read_text())
        columns, rows, expected = eml.old.prior.walsh_data()
        edit = eml.edit(
            tuple(range(8)),
            columns,
            rows,
            expected,
            previous["chain"]["widths"][7][3][0],
        )
        self.assertEqual(json.loads(json.dumps(edit)), r["edits"][112])
        for w in r["controls"]:
            self.assertEqual(w["programs"]["maps"]["offline"][1]["stream"][0], 26)
            self.assertIn(
                [[False, False, False, True, True, False], [[9, 8], [326, 20]]],
                w["rewrites"],
            )
        costs = Counter()
        for x in range(128):
            cuts = [i for i in range(1, 8) if x >> (i - 1) & 1] + [8]
            costs[36 + 2 * max(b - a for a, b in zip([0, *cuts], cuts))] += 1
        for t in r["edits"]:
            m = len(t["edit"])
            if m == 8:
                self.assertEqual(dict(t["peaks"]), costs)
            for cap, cuts, peaks in t["cuts"]:
                limit = (cap - 36) // 2
                if limit:
                    self.assertEqual(len(cuts), (m + limit - 1) // limit)
                    self.assertLessEqual(max(peaks), cap)
                else:
                    self.assertIsNone(cuts)
        self.assertEqual(
            sum(
                x["mode"] == "blocked" and x["cap"] == 43 and x["batches"] == 28
                for x in r["policies"]
            ),
            2,
        )

    def test_stock_occurrence_proof(self):
        p = archive("stock")
        old = json.loads((PRIOR / "stock.json").read_text())
        self.assertEqual(p["control"], old["control"])
        solution = p["solutions"]["no_repeat"]
        self.assertEqual(
            solution["heights"], [26, 27, 28, 29, 30, 31, 32, 31, 32, 31, 32]
        )
        self.assertTrue(all(solution["guards"].values()))
        self.assertEqual(p["counts"]["legal"], 80)

        def coefficients(rows):
            cov = Counter()
            for row in rows:
                for j, v in row["entries"]:
                    cov[j] += v
            return {k: x for k, x in cov.items() if x}

        for step in solution["steps"]:
            self.assertEqual(
                coefficients(step["required_terms"]),
                coefficients(step["produced_terms"]),
            )
        sources = {s for s, j in solution["uses"][-2][0]}
        self.assertIn(8, sources)
        self.assertEqual(len(sources), 2)
        a, b = solution["steps"][-2]["required_terms"]
        left, right = [tuple(map(tuple, x["factors"])) for x in (a, b)]
        z = tuple(map(tuple, solution["steps"][-2]["produced_terms"][0]["factors"]))
        self.assertTrue(set(stock.join(left, right)) & set(stock.old.orient(z)))
