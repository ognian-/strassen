"""Audit signed-word calendars by separate letter and distance recurrences."""

import unittest
from itertools import product

from composition.fiftyfive.jetgates import kind, obstruction
from composition.fiftyfour.silence import SIG, atlas
from composition.fortyseven.common import past


class TestJetGates(unittest.TestCase):
    def test_calendar(self):
        z = past(55, "jetgates")
        way = atlas()[-1]
        cells = z["dictionary"]
        self.assertEqual(len(set(map(tuple, cells))), 105)
        stream = bytes.fromhex(z["packed"])
        bits = "".join(f"{v:08b}"[::-1] for v in stream)
        self.assertEqual(len(stream), 1801)
        for (i, x, y), trail in way.items():
            code = int(bits[7 * i : 7 * i + 7][::-1], 2)
            self.assertEqual(cells[code][kind(3 * x + y)], len(trail))

    def test_signed_short_words(self):
        for l in range(1, 9):
            counts = {}
            for n in range(8):
                for w in product(SIG, repeat=n):
                    x, y = divmod(l, 3)
                    a = b = z = 0
                    for t in w:
                        if abs(t) == 1:
                            d = y
                            x = (x - t * y) % 3
                        else:
                            d = x
                            y = (y - (t // 2) * x) % 3
                        if d == 2:
                            b += 1
                        if d == 1:
                            z += b
                            a += 1
                    counts.setdefault((a, b), set()).add(z % 7)
            for i, j in product(range(8), repeat=2):
                if i + j <= 7:
                    support = counts.get((i, j), set())
                    outcome = (
                        -1
                        if not support
                        else next(iter(support))
                        if len(support) == 1
                        else None
                    )
                    self.assertEqual(obstruction(kind(l), i, j), outcome)

    def test_prefix_trials(self):
        z = past(55, "jetpaths")
        self.assertEqual(z["signatures"], [16, 16, 16, 20])
        for record, cross in zip(z["contexts"], [2713, 10041], strict=True):
            for cap in range(2):
                data = [(n, t[cap][0][3]) for n, _, t in record["changes"]]
                self.assertEqual(min(k for k, fee in data if not fee), cross)
                self.assertEqual(
                    sorted(f for _, f in data), list(reversed([f for _, f in data]))
                )
            for rows in record["terminal"]:
                for k in range(2):
                    self.assertEqual(len({v[k][1] > v[k][0] for _, v in rows}), 1)

    def test_paid_address_code(self):
        z = past(55, "jetpaths")
        policy = past(55, "paidquestions")
        logs = past(55, "predecessors")
        for lane, g in enumerate(z["contexts"]):
            a = g["addresses"]
            columns = [dict(t) for _, t in policy["lanes"][lane]["questions"]]
            self.assertEqual(len({x // 8 for x in a["keys"][-1]}), 6)
            for i, (case, bit, row) in enumerate(a["codes"]):
                self.assertEqual(logs[i][0], case)
                for j, (k, answers) in enumerate(zip(row, columns, strict=True)):
                    self.assertEqual(
                        answers[k], [case[0], bit if case[0] == j // 3 else None]
                    )
                b = logs[i][-1][lane]
                for cap, log in zip(b[3:5], b[-1][3:], strict=True):
                    gain = sum(y[4] - y[3] for y in log)
                    self.assertEqual(gain > 0, bool(bit))
                    self.assertEqual(gain > cap, bool(bit))
                for _, other, w in a["codes"]:
                    if bit != other:
                        self.assertGreaterEqual(
                            sum(u != v for u, v in zip(row, w, strict=True)), 3
                        )
            # Every one of the opposite-decision witnesses survives
            # losing information in a different type of question.
            for i in range(6):
                self.assertEqual(
                    sum(
                        a["codes"][u][-1][i] != a["codes"][v][-1][i]
                        for u, v in a["keys"][2]
                    ),
                    1,
                )
