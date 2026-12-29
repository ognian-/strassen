from itertools import product
from unittest import TestCase

from composition.fiftyseven import twolaps as h
from composition.fortyseven.common import past


def execute(T, lengths, state=2):
    # Independent first-return streams, no physical points.
    phase = [0, 0]
    prior = [None, None]
    m, n = sorted(lengths[:2], reverse=True)
    r = lengths[2]
    bound = m + n + r + m if r < m else (16 * (m - 1).bit_length() + 27) * r
    for _ in range(bound):
        i, t, no, yes = T[state]
        assert not phase[i] or t == prior[i]
        phase[i] = (phase[i] + 1) % lengths[t]
        state = yes if not phase[i] else no
        prior[i] = t
        if state < 2:
            assert not any(phase)
            return state
    raise AssertionError((lengths, bound))


class TwoPositions(TestCase):
    def test_literal(self):
        z = past(57, "twolaps")
        machine = h.Program().table()
        self.assertEqual(len(machine), 256)
        self.assertEqual(machine, z["machine"])
        for i, t, a, b in machine[2:]:
            self.assertIn(i, [0, 1])
            self.assertIn(t, [0, 1, 2])
            self.assertTrue(0 <= a < 256 and 0 <= b < 256)
        for a, b, r in product(range(1, 14), repeat=3):
            self.assertEqual(execute(machine, (a, b, r)), int(a * b == r))
        for a, b in [
            (1, 256),
            (11, 7),
            (13, 29),
            (37, 31),
            (6, 3),
            (16, 16),
            (15, 17),
            (17, 17),
            (109, 11),
        ]:
            for d in (-1, 0, 1):
                self.assertEqual(execute(machine, (a, b, a * b + d)), int(not d))
        self.assertEqual(z["boards"][-1]["totals"], [29027363, 190749])
        self.assertEqual(sum(r["triples"] for r in z["boards"]), 4697)

    def test_guards(self):
        program = h.Program()
        start = program.race(0, 1)
        full = h.Program().table()
        for case in [(2, 2, 22), (5, 1, 26)]:
            self.assertEqual(execute(program.rows, case, start), 1)
            self.assertEqual(execute(full, case), 0)
        self.assertFalse(26 % 5 == 0)
        self.assertGreater(22 // 2, 4 * 2)

    def test_preserving_phase(self):
        c = h.Clock(42, 731)
        q = h.Program().table()
        for a, b, r in [(6, 14, 1), (7, 6, 42), (3, 2, 7), (21, 2, 42)]:
            x, y, z = [c.translations[c.blocks[c.layer[t]][0]] for t in (a, b, r)]
            for j in (0, 5, 14):
                home = c.translations[j][c.zero]
                self.assertEqual(
                    h.play(q, home, [x, y, z]), h.play(q, c.zero, [x, y, z])
                )
