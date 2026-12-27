"""Cross-check bank decoding directly on actual walks and small legal swaps."""

import json
from collections import defaultdict
from unittest import TestCase

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import motionsummary as m
from composition.fiftyfour.walkbits import crossings
from composition.liv_pilot.punctures import balanced, conjugacy, necklace, reduce_word


class Summary(TestCase):
    def test_all_twelve_site_banks(self):
        D = json.loads((ARCHIVE / "motionsummary.json").read_text())
        cells = [p for p, *_ in m.cells(3)]
        groups = defaultdict(list)
        for w in balanced(3):
            edges = m.spatial(w)
            groups[tuple(sorted(edges))].append((w, edges))
        for free in (False, True):
            bank = D["free" if free else "based"]["menus"]
            self.assertEqual(len(bank), 4)
            self.assertTrue(all(len(u) <= 12 for u in bank))
            for G in groups.values():
                for U in bank:
                    seen = {}
                    for word, e in G:
                        w = tuple(crossings(e, [cells[j - 1] for j in U]))
                        obs = conjugacy(w) if free else reduce_word(w)
                        target = necklace(e) if free else word
                        if seen.setdefault(obs, target) != target:
                            break
                    else:
                        break
                else:
                    self.fail("no menu recovers every target")

    def test_four_copies_coarse(self):
        n = 4
        points = [p for p, *_ in m.cells(n)]
        seen = {}
        menus = {}
        for w in balanced(n):
            steps = m.spatial(w)
            X, Y = zip(*(p for p, _ in steps), strict=True)
            data = min(X), max(X), min(Y), max(Y)
            if data not in menus:
                choice = m.box(data, n)
                self.assertLessEqual(len(choice), 27)
                menus[data] = m.ray_reader(n, [points[i - 1] for i in choice])
            t = menus[data](steps)
            key = tuple(sorted(steps)), t
            self.assertEqual(seen.setdefault(key, w), w)
        self.assertEqual(len(seen), 34650)

    def test_halving_corners(self):
        for n in range(3, 17):
            d = n - 1
            L = d // 4 + 1
            windows = list(range(-d, 1, L))
            self.assertLessEqual(len(windows), 4)
            for x in windows:
                for y in windows:
                    X = min(d, x + d + L - 1)
                    Y = min(d, y + d + L - 1)
                    size = sum(
                        3 * x < a < 3 * X and 3 * y < b < 3 * Y
                        for (a, b), _, r, _ in m.cells(n)
                        if r < n
                    )
                    self.assertLessEqual(size, 3 * d * d)

    def test_origin_mark(self):
        for n in range(3, 12):
            W = [(1, 3, 6) * k + (1, 6, 3) + (1, 3, 6) * (n - 1 - k) for k in range(n)]
            self.assertEqual(len(set(W)), n)
            self.assertEqual(len({(w[0], necklace(m.spatial(w))) for w in W}), 1)
