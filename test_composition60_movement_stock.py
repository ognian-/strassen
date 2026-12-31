"""Replay all projected receipts and compare the indexed tape with literal joins."""

from collections import Counter, defaultdict
from unittest import TestCase

from composition.fiftyseven.movement import read
from composition.sixty import movement_tape as tape
from composition.sixty.movement_stock import HARD, t


class Control(TestCase):
    def test_stock(self):
        a = read("movement_stock", 60)
        keys = a["stock"]["1423"]["stock"]
        self.assertEqual(a["common"], [1341, 1424, 1425])
        self.assertNotIn(1423, keys)
        self.assertEqual(len(set(keys)), 19)
        self.assertEqual(a["stock"]["failed"]["fail"], [36, 2147483684])
        self.assertEqual([w for _, _, w in a["hard"]["first_second"]], [2273, 2273])
        self.assertEqual(a["hard"]["total_325ths"], 5813)
        self.assertEqual(sum(a["hard"]["mixture"]), 325)
        options = defaultdict(list)
        for label, initial, words in a["roots"]:
            for w in words:
                options[initial].append((label, w, True))
                for j in t.indices(t.JOINT):
                    options[initial ^ 1 << j].append((label, w, False))
        trees = dict(a["trees"])
        self.assertEqual(
            set(trees), {r for r, V in options.items() if len({a for a, _, _ in V}) > 1}
        )
        self.assertEqual(len(trees), 650)
        self.assertEqual(trees[HARD], a["stock"]["1423"]["hard"])

        def play(Q, y, w, credit, seen):
            if isinstance(Q, int):
                self.assertEqual(Q, y)
                self.assertLessEqual(len(seen), 5)
                return
            j, l, r = Q
            self.assertNotIn(j, seen)
            b = w >> keys.index(j) & 1
            play((l, r)[b], y, w, credit, seen | {j})
            if credit:
                play((r, l)[b], y, w, False, seen | {j})

        for v, Q in trees.items():
            for y, w, e in options[v]:
                play(Q, y, w, e, set())

    def test_tape(self):
        a = read("movement_tape", 60)
        for d, c in zip(a["stats"], a["charges"], strict=True):
            self.assertEqual(sum(c.values()), d["charged"])
            self.assertEqual(c["fresh_join"] + d["hit"], d["cells"])
        self.assertEqual(
            [x["output"] for x in a["charges"][1:]], [276739, 356183, 195205, 356821]
        )
        self.assertEqual(a["stats"][2]["overwrite"], 2054408)
        m = 3 + sum(1 << j for j in (3, 4, 5, 6))
        words = read("boundarydraws", 55)[0]["words"].copy()
        moves = list(tape.block(words, m))
        self.assertEqual(len(moves), 5)
        for tip, col in tape.EDITS:
            q = words[tip]
            words[tip] = q[:col] + str(3 - int(q[col])) + q[col + 1 :]
        src = t.catalogs(words)
        named = src(m)
        winners = []
        for i, l in enumerate(src(2047 ^ m)):
            costs = [t.join(l, v)[1] for v in named]
            best = min(costs)
            winners.extend((i + 1) * (j + 1) for j, c in enumerate(costs) if c == best)
        self.assertEqual(sum(winners), moves[-1][1]["checksum"])
        self.assertEqual(len(winners), moves[-1][0]["output"])
        self.assertEqual(len(tape.catalog(m, words, {}, Counter())), 945)
