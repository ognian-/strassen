"""Independent one-edit and bill checks."""

from unittest import TestCase

from composition.fiftyfive.selectorbank import (
    EQUAL,
    JOINT,
    ORDER,
    edits,
    envelope,
    noise,
    proof,
    update,
)
from composition.fiftyfour._receivers import PAIRS, SINGLES, closure
from composition.fiftythree.receipts import frequencies


class Memory(TestCase):
    def test_shift(self):
        for K in range(512):
            d = (
                K
                | sum((K >> j & 1) << (j + 1) for j in range(8))
                | (((K >> 8) & 1) << 7)
            )
            self.assertEqual(update(K), d)
        for how, items in edits():
            if how[0] == "splice":
                for i, x in enumerate(items):
                    r = list(f"{i:09b}"[::-1])
                    del r[how[1]]
                    self.assertEqual(x, int(str(how[2]) + "".join(r)[::-1], 2))

    def test_alias(self):
        for x in range(512):
            B = 1 << x
            for j in range(9):
                B |= 1 << (x ^ 1 << j)
            self.assertEqual(B, noise(1 << x, 1))
            if EQUAL >> x & 1:
                B |= 1 << (x ^ 384)
            self.assertEqual(B, noise(1 << x, 2))
        for s, K, a, b in ((JOINT, 506, 4, 36), (ORDER, 487, 32, 34)):
            rows = frequencies(s)
            bad = {
                q: sum(1 << x for x, v, _ in rows if v and not v & q)
                for q in (0, *SINGLES, *PAIRS)
            }
            L = closure(noise(bad[a], 1))[K]
            for x, v, _ in rows:
                for j in range(-1, 9):
                    u = x ^ (1 << j) if j >= 0 else x
                    self.assertTrue(not v or v & (b if L >> u & 1 else a))
            d = next(v for x, v, _ in rows if x == 3)
            self.assertFalse(d & (b if L >> 387 & 1 else a))
            self.assertGreater(proof(rows, bad, 2, K, a, b)[3], 50000)

    def test_tie(self):
        lines = [(0, 245, "old"), (33 * 160, 237, "new"), (521 * 160, 165, "direct")]
        h = envelope(lines)
        self.assertEqual(
            [(x, y) for x, y, *_ in h], [(1, 660), (660, 1084), (1085, None)]
        )
        for k in range(1, 1500):
            self.assertEqual(
                {name for x, y, _, _, name in h if x <= k and (y is None or k <= y)},
                {
                    name
                    for x, y, name in lines
                    if x + y * k == min(a + b * k for a, b, _ in lines)
                },
            )
