from unittest import TestCase

from composition.fiftyseven import scans as s
from composition.fortyseven.common import past


class SignedCalendar(TestCase):
    def test_calendar(self):
        row = past(57, "scans")
        self.assertEqual([x[0] for x in row["results"]], list(s.SPANS))
        prices = {x[0]: x[1:5] for x in row["results"]}
        for u, w in [
            (0, [346, 170, 0, 0]),
            (1, [346, 163, 1, 1]),
            (17, [335, 146, 22, 7]),
            (18, [333, 152, 140, 18]),
            (24, [326, 139, 204, 23]),
        ]:
            self.assertEqual(prices[u], w)
        p, w, *_ = s.b.instance()
        old = s.s.history(*p, w)["terminal"]
        for n, tape, base in row["witnesses"]:
            joins, remain, inv, width = prices[n]
            self.assertEqual(2 * joins, len(tape))
            self.assertEqual(2 * joins, len(set(tape)))
            self.assertEqual(tape[0], 0)
            inverted = [a - v for j, v in enumerate(tape) for a in tape[:j] if a > v]
            self.assertEqual([len(inverted), max(inverted, default=0)], [inv, width])
            visible = s.replay(p, w, {"word": tape, "base": base})
            self.assertEqual(len(visible), remain * 2)
            self.assertEqual(s.s.history(*p, visible)["terminal"], old)

    def test_interchange(self):
        q = past(57, "scans")["pivot"]
        self.assertEqual(q["discrepancies"], [6, 2])
        self.assertEqual(q["axes"], [0, 1])
        self.assertEqual(q["calendar"], [9] * 14)
        self.assertEqual(q["inserted"], [601, 615])
        self.assertEqual(q["tape"][-1], 691)
