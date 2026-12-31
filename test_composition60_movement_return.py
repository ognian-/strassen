"""Independent checks for the final-seat owner cuts."""

import json
from pathlib import Path
from unittest import TestCase

from composition.fiftyfour._borrow import Routes
from composition.fiftysix.firstvacancy import supplies
from composition.fiftythree.owners import sources


class Returns(TestCase):
    def test_components(self):
        data = json.loads(Path("artifacts/campaign60/movement_return.json").read_text())
        P, F = sources()
        for u, w in zip(data["vertices"], F, strict=True):
            old, _, fresh = supplies(Routes(P, w))
            for hide, side in u["cuts"]:
                A = set(side)
                self.assertEqual(
                    [x for x in old + fresh if x & A and x - A], [set(hide)]
                )
                self.assertTrue(old[2] | old[36] <= A)
                self.assertFalse((old[79] | old[80]) & A)
            self.assertEqual(
                min(c[-1] for _, _, cases in u["costs"] for c in cases), 123
            )
        for t in (data["sellers"]["prices"][i] for i in [0, 2]):
            self.assertEqual(t["worst"], [[13, 14]])
            self.assertEqual([j for j, a, b in t["bits"] if max(a[0], b[0]) <= 77], [8])
