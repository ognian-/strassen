"""Independent checks for the LVII joint context observations."""

import json
from itertools import combinations, product
from unittest import TestCase

import numpy as np

from composition.fiftyfour.common import past
from composition.fiftyseven.horizons import TARGET
from composition.fiftyseven.horizons_advice import boxes
from composition.fiftyseven.horizons_geometry import EDGES
from composition.fiftyseven.horizons_purchases import quotient
from composition.fiftysix._cornerread import alphabets


class Horizons(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(TARGET.read_text())

    def test_purchases(self):
        for u in range(64):
            base = np.array([u >> k & 1 for k in range(6)]).reshape(2, 3)
            answers = quotient(base)
            rows = set()
            colors = set()
            for a, b in np.ndindex(2, 3):
                future = tuple(
                    base[min(1, a + x), min(2, b + y)] for x, y in np.ndindex(2, 3)
                )
                rows.add(future)
                colors.add((future, answers[a, b]))
            self.assertEqual(len(rows), len(colors))
            self.assertEqual(len(rows), len(set(answers.flat)))
        cases = self.data["mixed"]["cases"]
        a, b = [np.array(cases[str(k)]) for k in (14, 15)]
        for k in (16, 20):
            self.assertEqual(cases[str(k)], (a + (k - 14) * (b - a)).tolist())

    def test_installation(self):
        raw, sig, active, arrivals = alphabets()

        def distance(u, v):
            return sum(v.index(x) > v.index(y) for x, y in combinations(u, 2))

        for ledger in self.data["turnover"]["recent"]["levels"]:
            cost = gap = 0
            for j, (t, u, low) in enumerate(
                zip(ledger["path"], ledger["turns"], ledger["prefix"], strict=True)
            ):
                i, o, m, s = t
                self.assertEqual(sig[i], o)
                self.assertIn((s, m), arrivals)
                cost += distance(active[j % 9], raw[i])
                gap = max(gap, cost - low)
                self.assertEqual(
                    (u[1], u[2], sig[u[3]]), (2, distance(raw[i], raw[u[3]]), u[4][0])
                )
                self.assertLessEqual(u[2], ledger["cap"])
            self.assertEqual((cost, gap), (low, ledger["gap"]))

    def test_levels(self):
        for q, B, d, h, n, _, bad, moves in self.data["releases"]["quota"]:
            self.assertEqual((n, len(moves)), (3 * q - h // 2, n))
            self.assertLessEqual(max(bad), max(B, 0))
            self.assertGreaterEqual(3 ** (d - 2 * q - 1), q)
        table = self.data["releases"]["physical"]["out"]
        for row in table:
            fees = [a + b for a, b in zip(*row["fees"], strict=True)]
            for w, (price, _) in enumerate(row["common"]):
                # Attainability by an independent monotone forward check.
                for x in (price - 1, price):
                    owing = 0
                    for y in fees:
                        if owing > x:
                            break
                        owing = max(0, owing + y - x)
                        if owing > w:
                            break
                    else:
                        self.assertEqual(x >= price, owing == 0)
                        continue
                    self.assertLess(x, price)

    def test_rank(self):
        record = self.data["rank"]
        self.assertEqual(record["totals"], [441, 651])
        for j in record["best"]:
            row = record["classes"][j]
            paid = spent = 0
            for X, n in past(56, "rankflag")["masses"]:
                for s in row["prefix"]:
                    spent += n
                    if not X[s - 1]:
                        break
                else:
                    paid += n
                    cell = 0
                    for r in row["rank_sites"]:
                        cell = 4 * cell + X[r - 1] - 1
                    plan = row["branches"][int(cell not in row["yes_cells"])]
                    if plan == "reject":
                        self.assertFalse(all(X))
                        continue
                    for s in plan:
                        spent += n
                        if not X[int(s) - 1]:
                            break
                    else:
                        self.assertTrue(all(X))
            self.assertEqual(
                (paid, record["base"] - spent), (row["flags"], row["savings"])
            )
        for case in self.data["frames"]:
            for K, r, e, price in case["projections"]:
                k = K.bit_count()
                self.assertLessEqual(e, r - k)
                self.assertEqual(4 * r + 3 * (k + e), price)
                if k == 2:
                    self.assertIn(price, (14, 21))

    def test_profile_null(self):
        seq = [0, 5, 7, 10, 14, 18, 24, 27, 42]
        for w in range(3):
            floor = 0
            for i in range(7):
                a = 4 if i >= 4 else 0

                def replay(t, i=i, a=a):
                    return (
                        seq[i]
                        - seq[a]
                        + max(seq[j] - seq[t if t <= j else a] for j in range(i + 1, 8))
                    )

                for lost in combinations(range(i, 8), w):
                    floor = max(
                        floor, min(replay(t) for t in range(i, 9) if t not in lost)
                    )
            self.assertEqual(boxes(np.array([seq]), 8, 4, w)[0], floor)
        joint = self.data["advice"]["40960"]["shared"]["2:2"]
        self.assertTrue(all(r[0] == 3 for r in joint["parity"]))
        self.assertEqual(joint["elapsed"][4][0], 1)

    def test_positive_triples(self):
        rows = self.data["primitive"]["orbits"]
        self.assertEqual(sum(r[2] for r in rows), 1024)
        self.assertEqual(len(rows), 34)
        for mask, _, _, rank, free, inner, witness in rows:
            self.assertEqual(free % inner, 0)
            if not rank:
                continue
            if witness is None:
                continue
            for z in witness:
                z3 = {}
                for x, (a, b) in zip(z, EDGES, strict=True):
                    t = frozenset([5, a, b])
                    z3[t] = x
                    z3[frozenset(range(6)) - t] = -x
                for e in combinations(range(6), 2):
                    self.assertEqual(sum(v for t, v in z3.items() if set(e) <= t), 0)
            self.assertTrue(all(mask >> j & 1 or x == 0 for j, x in enumerate(z)))

    def test_angular_pairs(self):
        for k, row in self.data["rings"]["cases"].items():
            r = int(k)
            for c, t, d, u in row[2]:
                self.assertEqual((c + t - r) % 2, 1)
                self.assertEqual((d + u - r) % 2, 1)
                self.assertNotEqual(c + t, d + u)
                self.assertEqual(abs(r * (t - u)), r * r + u * t)
        for d, a, b, n, whole, extra in self.data["loops"]["joint"]:
            common = max(0, 2 - d)
            if n == 5:
                self.assertEqual(extra, 4 * common)
            else:
                self.assertEqual(extra, 2 * common if a == b else 0)
            self.assertLessEqual(extra, whole)

    def test_turn_words(self):
        for d, (price, route, columns) in self.data["turns"]["minimum"].items():
            home = list(range(5))
            v = home.copy()
            menu = set()
            for i in [*route, None]:
                menu.update(sum(1 << j for j in v[:r]) for r in range(1, 5))
                if i is not None:
                    v[i], v[i + 1] = v[i + 1], v[i]
            self.assertEqual(home, v)
            self.assertEqual(price, len(columns) + len(route))
            self.assertTrue(set(columns) <= menu)

            def word(i, columns=columns):
                return [int(z >> i & 1) for z in columns]

            for i, j in combinations(home, 2):
                distance = sum(a != b for a, b in zip(word(i), word(j), strict=True))
                self.assertGreaterEqual(distance, int(d))
            panel = json.loads(TARGET.with_name("sixturns.json").read_text())
            M = next(q["marginals"] for q in panel if q["n"] == 6 and q["mark"])
            informative = 0
            for z in columns:
                h = z.bit_count()
                positive = {
                    tuple(M[t][: h + 1]) for t in range(32) if t.bit_count() == h
                }
                negative = {x[::-1] for x in positive}
                informative += positive.isdisjoint(negative)
            self.assertGreaterEqual(informative, int(d))

    def test_branch(self):
        ledger = json.loads(TARGET.with_name("horizons_branch.json").read_text())
        for chart in ledger["charts"]:
            n, r, _, _, _, _, M = chart["event"]
            words = set()
            for _, word, _, _, A, T, Y in chart["rows"]:
                self.assertEqual(A ** (n - 1) * (A + 3 ** (2 * r)) % 3**M, T)
                self.assertEqual(Y * Y % 3**M, T)
                words.add(tuple(word))
            self.assertEqual(len(words), 81)
        for key in ("4", "8"):
            d = int(key)
            vectors = np.array(list(product(range(3), repeat=d)))
            for case in ledger["schedules"][key]:
                reads = np.zeros((len(vectors), d + 1), dtype=np.int64)
                for changes in case["changes"]:
                    for j, v in changes:
                        reads[:, j] = vectors @ v % 3
                for j in range(case["g"]):
                    reply = np.delete(reads, j, axis=1) @ (3 ** np.arange(d))
                    self.assertEqual(len(np.unique(reply)), 3**d)

    def test_seed_first_guarantee(self):
        from composition.fiftysix.retained import expand, hits, letters

        source = past(54, "priorityclauses")
        masks = [expand(p, len(source["marks"])) for p in source["parts"]]
        _, lookup = letters("first", source, masks)
        path = past(56, "retained")["path"]
        slots = [lookup[tuple(step[1:4])] for step in path]
        self.assertEqual(len(hits(slots, 2)), 12)
        for i, step in enumerate(path):
            revised = slots.copy()
            revised[i] = lookup[step[1], 2, 1]
            self.assertTrue(hits(revised, 1))
