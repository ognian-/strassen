"""Direct complete trails, one-cycle cell moments and fixed directed counts."""

import json
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from math import comb
from unittest import TestCase

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import motioncycles as m


def trails(x):
    moves = Counter(pairwise(x))

    def visit(path):
        if len(path) == len(x):
            yield path
            return
        for a, b in moves:
            if a == path[-1] and moves[a, b]:
                moves[a, b] -= 1
                yield from visit(path + (b,))
                moves[a, b] += 1

    return visit(x[:1])


class Legal(TestCase):
    def test_cells(self):
        for d in range(2, 11):
            for r in range(1, d):
                for u in range(1, d):
                    for h in range(max(0, r + u - d), min(r, u) + 1):
                        den, W = m.cycle(d, r, u, h)
                        for j in range(1, min(r, u) + 1):
                            v = sum(comb(k, j) * w for k, w in W.items())
                            self.assertEqual(
                                v * r * u * comb(d - 1, j),
                                den * comb(r, j) * comb(u, j) * (r * u - j * h),
                            )

    def test_repeated_trails(self):
        for x in [
            (1, 1, 1, 3, 2, 2, 1, 2, 3, 3, 1),
            (3, 3, 6, 6, 3, 4, 4, 4, 2, 3, 6, 6),
            (1, 3, 2, 1, 4, 1, 1, 2, 3, 1, 1, 4),
        ]:
            words = list(trails(x))
            for mode in [m.G, m.L]:
                expected, _ = m.legal(x, mode)
                total = Counter()
                for w in words:
                    total.update(m.actual(w, mode))
                for j in range(2, len(x)):
                    self.assertEqual(expected.get(j, 0), Fraction(total[j], len(words)))

    def test_sources(self):
        raw = json.loads((ARCHIVE / "motioncycles.json").read_text())["named"]
        for key, row in raw.items():
            t, g, v = key.split(".")
            x = tuple(m.VALUES.index(a) + 1 for a in m.source(int(t), int(g), v))
            for model, test in row.items():
                if v == "original":
                    self.assertEqual(
                        test["weight_digest"],
                        raw[f"{t}.{g}.euler"][model]["weight_digest"],
                    )
                    self.assertGreater(test["microbits"][-1], 0)
                if test["splice"] is not None:
                    b, i, j, k, diff = test["splice"]
                    self.assertEqual([x[i], x[j], x[k]], [b, b, b])
                    y = x[:i] + x[j:k] + x[i:j] + x[k:]
                    self.assertEqual(Counter(pairwise(x)), Counter(pairwise(y)))
                    mode = m.G if model == "square" else m.L
                    self.assertEqual(
                        diff,
                        round(
                            1e6
                            * (m.bits(m.actual(y, mode)) - m.bits(m.actual(x, mode)))
                        ),
                    )

    def test_first_failure(self):
        x = (1, 1, 1, 1, 2, 1)
        self.assertEqual(
            sorted(m.bits(m.actual(w, m.G)) for w in trails(x)), [0, 0, 0, 2]
        )
        self.assertEqual(m.bits(m.legal(x, m.G)[0]), 0.5)
