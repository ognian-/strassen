"""Recompute held-error counts directly from chronological pilot pairs."""

import json
from collections import Counter
from itertools import product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from composition.fiftyfive import sectorside as side
from composition.fiftyfour import _angles
from composition.fiftyfour.common import past


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/sectorside.json").read_text())


class ExtraProbe(TestCase):
    def test_orders(self):
        D = data()
        with patch.object(_angles, "choices", return_value=side.cohort()):
            L = side.grouped(dict(past(54, "sectors"))["ordered"])
            T = side.grouped(D["scores"])
        self.assertEqual(len(T), 48)
        self.assertEqual(sum(sum(map(len, z.values())) for _, z in T), 672)
        for shuffle, rows in enumerate(D["fees"]):
            for q, train, test, choice, net in rows:
                known = list(side.faces(L, q, shuffle))
                later = list(side.faces(T, q, shuffle))
                self.assertEqual(sum(len(z) for _, z in known), train[0])
                self.assertEqual(sum(len(z) for _, z in later), test[0])
                for i, selectors in enumerate(((0,), (0, 1), (0, 2), (0, 1, 2))):
                    losses = 0
                    for x, z in later:
                        asks = selectors
                        while True:
                            counts = Counter(
                                a
                                for y, w in known
                                if all(x[m] == y[m] for m in asks)
                                for a in w
                            )
                            if counts or not asks:
                                break
                            asks = asks[:-1]
                        vote = max((-1, 0, 1), key=lambda j: counts[j])
                        losses += sum(t != vote for t in z)
                    self.assertEqual(test[1][i], losses)
                self.assertEqual(net, 0)
                self.assertEqual(choice, 0)

    def test_weighted(self):
        A, B = 2, 3
        xy = list(product((-10, 0, 10), repeat=A))
        rest = list(product((-5, 5), repeat=B))
        choices = [a + b for a in xy for b in rest]
        for m in range(6):
            for d in range(-50, 51):
                tables = {}
                for z in choices:
                    g = d + sum(z)
                    lo, hi = tables.get(z[:m], (0, 0))
                    tables[z[:m]] = min(lo, g), max(hi, g)
                self.assertEqual(
                    max(min(-a, b) for a, b in tables.values()), side.gap(A, B, d, m)
                )
