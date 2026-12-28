import json
from collections import Counter
from itertools import permutations
from pathlib import Path
from unittest import TestCase

from composition.fiftysix import crossingdate as c


class Crossing(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign56/crossingdate.json"
            ).read_text()
        )

    def test_histories(self):
        rows = c.populations()
        self.assertEqual(len(set(map(tuple, rows))), 480)
        for t in (0, 1):
            histories = [c.evaluate(rows, w, t) for w in c.ORDERS]
            hist = [c.response(h, 3) for h in histories]
            self.assertIn(len(set(hist)), {5, 6} if t else {5})
            if t:
                self.assertEqual(
                    [sorted(d for _, d in q[1]) for q in self.data["known_tie"]],
                    [[10, 70, 160], [6, 66, 168]],
                )
            self.assertEqual({sum(r.values()) for r in histories}, {240 if t else 480})

    def test_words(self):
        for mark in ("0", "1"):
            rows = c.populations()
            H = {w: c.evaluate(rows, w, int(mark)) for w in c.ORDERS}
            for plan in self.data["prices"][mark].values():
                for kind in ("open", "closed"):
                    records = []
                    for w in permutations(range(4)):
                        p = list(w)
                        transcript = []
                        for i in plan[kind]:
                            if i > 0:
                                p[i - 1], p[i] = p[i], p[i - 1]
                            else:
                                transcript.append(
                                    c.response(H[tuple(p)], 0 if i == -6 else -i)
                                )
                        if kind == "closed":
                            self.assertEqual(w, tuple(p))
                        records.append(tuple(transcript))
                    self.assertEqual(
                        sorted(Counter(records).values()), sorted(plan["full"])
                    )

    def test_doubling(self):
        D = self.data["doubling"]
        self.assertEqual(len(D["shortcut_pairs"]), 32)
        for fees in D["bits"]:
            self.assertEqual([i for i, n, _ in fees if n == 1], [15])

    def test_braid(self):
        _, _, (a, b, d) = self.data["braid"]
        self.assertNotEqual(a, b)
        self.assertEqual(d, [[1], [2], [3], [4]])
        self.assertEqual(a[0], [1, 2, 3, 1, -3, -2, -1])
