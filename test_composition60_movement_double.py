"""Minimum stock address alternatives, with labelled history replays."""

from collections import defaultdict
from itertools import combinations
from unittest import TestCase

from composition.fiftyseven.movement import read
from composition.sixty.movement_double import CORE, HARD, A, B, exclude, mask, t


class Addresses(TestCase):
    def follow(self, tree, label, word, credit, columns, path=frozenset()):
        if isinstance(tree, int):
            self.assertEqual(tree, label)
            self.assertLessEqual(len(path), 5)
            return
        j, *children = tree
        self.assertNotIn(j, path)
        answer = word >> columns[j] & 1
        self.follow(children[answer], label, word, credit, columns, path | {j})
        if credit:
            self.follow(children[answer ^ 1], label, word, False, columns, path | {j})

    def test_games(self):
        r = read("movement_double_games", 60)
        G = r["games"]
        self.assertEqual(len(r["rows"]), 52)
        self.assertEqual(
            [q for q, _, _ in G],
            [[j] for j in sorted(B)] + [list(v) for v in combinations(sorted(B), 2)],
        )
        for q, n, tree in G:
            if len(q) == 1:
                self.assertEqual(n, 5857)
                self.assertIsNone(tree)
                continue
            keys = {j: j for j in range(1669) if j != 1424 and (j in q or j not in B)}
            for a, s, e in r["rows"]:
                self.follow(tree, a, int(s, 16), e, keys)

    def test_ledger(self):
        p = read("movement_double_prices", 60)
        for key in ["single", "double"]:
            d = p[key]
            weighted = d["rows"]
            rows = {int(x, 16): n for _, _, n, x in weighted}
            self.assertEqual(rows[mask(A)], 1)
            self.assertEqual(rows[mask(B)], 2)
            self.assertEqual(sum(n * w for _, w, n, _ in weighted), d["bound"])
            self.assertEqual(
                d["bound"] * d["denom"], sum(w for _, w in d["weights"]) * d["unit"]
            )
            self.assertEqual(
                max(
                    sum(w for _, w, _, x in weighted if int(x, 16) >> j & 1)
                    for j in range(1669)
                ),
                d["unit"],
            )
            for x, n in rows.items():
                self.assertGreaterEqual(
                    sum(w for j, w in d["weights"] if x >> j & 1), n * d["denom"]
                )
        self.assertEqual(len(p["double"]["rows"]), 25)
        E = exclude(p["double"]["rows"])
        self.assertEqual((E["patterns"], E["positions"]), (99, 465))
        self.assertEqual(sum(x for _, x in E["calls"]), 17355)

    def test_replay(self):
        d = read("movement_double_policies", 60)
        pilot, single, both = d["results"]
        self.assertEqual(pilot["failed"], [36, 2147483684])
        self.assertEqual(len(single["keys"]), 19)
        self.assertEqual(set(single["keys"]) & B, {1428, 1429})
        self.assertNotIn(1424, single["keys"])
        base = read("movement_stock", 60)
        self.assertEqual(set(base["stock"]["1423"]["stock"]) & B, {1419})
        self.assertEqual(set(base["common"]) & set(single["keys"]), CORE)
        self.assertEqual(
            set(both["keys"]), (set(single["keys"]) - {1423}) | {294, 1065}
        )
        self.assertEqual(len(both["keys"]), 20)
        options = defaultdict(set)
        for a, w, rows in d["roots"]:
            for y in rows:
                options[w].add((a, y, True))
                for j in t.indices(t.JOINT):
                    options[w ^ 1 << j].add((a, y, False))
        tickets = {r for r, V in options.items() if len({a for a, _, _ in V}) > 1}
        self.assertIn(HARD, tickets)
        for s in [single, both]:
            self.assertEqual(len(s["trees"]), 650)
            self.assertEqual(set(dict(s["trees"])), tickets)
            positions = {
                j: k for k, (j, *_) in enumerate(d["positions"]) if j in s["keys"]
            }
            for r, Q in s["trees"]:
                for y, w, e in options[r]:
                    self.follow(Q, y, w, e, positions)
