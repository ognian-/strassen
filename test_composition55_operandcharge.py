"""Independent controls on operand membership, annotations and the changed path."""

import json
import unittest

from composition.fiftyfive import operandcharge as q
from composition.fiftyfour import _signed as s
from composition.fortyseven.common import past


class OperandCharge(unittest.TestCase):
    def test_explicit_summands(self):
        for j in range(3):
            u = s.factor(q.CENTRE, j)
            possible = set()
            for a, x in enumerate(s.F):
                for b, y in enumerate(s.F):
                    if tuple(v + w for v, w in zip(x, y, strict=True)) == s.F[u]:
                        possible.add(a)
                        possible.add(b)
            self.assertEqual(len(possible), 30)
            candidates = [
                (q.CENTRE & ~(127 << (7 * j)))
                | ((a % 81) << (7 * j))
                | ((a // 81) << 21)
                for a in range(162)
            ]
            self.assertEqual(
                {a for a, x in enumerate(candidates) if q.near(x, j)},
                possible if j else set(),
            )
            other = (j + 1) % 3
            self.assertFalse(any(q.near(x ^ (1 << (7 * other)), j) for x in candidates))

    def test_changed_ledger(self):
        words = s.source()
        record = json.loads(s.FILE.read_text())
        params = s.from_inputs(past(54, "stock")["inputs"], 506)
        W, marks = s.insert(words[506], record["circuits"]["506"], record["pairs"])
        alt = q.changed(params, W, marks)
        self.assertEqual([len(W) // 2, alt["joins"]], [394, 181])
        self.assertEqual(sum(r[-1] for r in q.charges(words[506])), 1)
        self.assertFalse(q.charges(W))
        self.assertEqual(sum(j - i for i, j in alt["erased"]), 426)
