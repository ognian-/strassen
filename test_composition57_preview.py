"""Independent value controls using the original unclipped record lengths."""

import unittest

import numpy as np

from composition.fiftyfive.motiondelay import G, L, autom
from composition.fortyseven.common import past


def public(m, n):
    # All unclipped transition matrices. Sorting and deduplication
    # preserve the maximum over visible source letters.
    _, step, costs = autom(m)
    costs = np.unique(costs, axis=0)
    # Costs >=15 are dominated by a literal and a six-bit simulation.
    # This independent recurrence keeps them all for the first 3 dates.
    z = np.zeros((1, len(step), len(step)), dtype=np.int16)
    out = [0]
    for _ in range(n):
        bank = []
        for c in costs:
            # For each online successor and next letter take the rival max.
            rival = (z[:, :, step] - c[None, None, :, :]).max(axis=-1)
            move = (rival[:, step, :] + c[None, :, :, None]).min(axis=2)
            bank.append(move.max(axis=0))
        z = np.array(bank)
        out.append(int(z[:, 0, 0].max()))
    return out


class TestPreview(unittest.TestCase):
    def test_receipts(self):
        for name, gain, upper in (("line", 5, 3), ("square", 6, 4)):
            data = past(57, "preview")[name]
            self.assertEqual(data["disclosed"]["rate"], [gain, 4])
            self.assertEqual(data["envelope"]["rate"], [upper, 2])
            for k, offset, value, *_ in data["envelope"]["records"]:
                self.assertEqual((offset, value), (k * upper, k * upper))
            for a, b in zip(data["hidden"]["records"], data["disclosed"]["records"]):
                self.assertGreaterEqual(a[2], b[2])
                self.assertLessEqual(2 * a[2], a[0] * upper)
        cycle = past(57, "previewcycle")
        self.assertEqual(cycle["rate"], [7, 4])
        self.assertEqual(cycle["records"][-1][-1], 11)
        for k, _, v, *_ in cycle["records"]:
            self.assertEqual(v, 2 * k - k // 4)

    def test_raw(self):
        for m, name in ((L, "line"), (G, "square")):
            a = past(57, "preview")[name]
            self.assertEqual(
                public(m, 3), [r[2] for r in a["disclosed"]["records"][:4]]
            )

    def test_private(self):
        hidden = past(57, "preview")["line"]["hidden"]["records"]
        self.assertEqual(
            [r[2] for r in hidden], [0, 0, 0, 3, 5, 6, 7, 9, 10, 12, 13, 14, 16]
        )


if __name__ == "__main__":
    unittest.main()
