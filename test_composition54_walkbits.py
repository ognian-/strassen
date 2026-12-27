"""Separate checks of wire costs and walk orders."""

from collections import Counter, defaultdict
from math import comb, log
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.walkbits import crossings
from composition.liv_pilot.punctures import (
    balanced,
    cells,
    conjugacy,
    necklace,
    ray_reader,
    reduce_word,
    spatial,
)


class Traffic(TestCase):
    def test_fixed_raw_and_cyclic(self):
        points = [p for p, _, r, _ in cells(3) if r < 3]
        read = ray_reader(3, points)
        costs = [0, 0, 0]
        for w in balanced(3):
            E = spatial(w)
            s = tuple(crossings(E, points))
            self.assertEqual(reduce_word(s), read(E))
            for j, u in enumerate((s, read(E), conjugacy(s))):
                costs[j] += 8 + 6 * len(u)
        W = past(54, "walkbits")["wire"]
        self.assertEqual(
            costs,
            W["word"]["bill"]["fixed"]["total"][2:4]
            + [W["free"]["bill"]["fixed"]["total"][3]],
        )

    def test_reversals(self):
        W = past(54, "walkbits")["wire"]
        words = list(balanced(3))
        for target in ("word", "free"):
            i, subset, F, C = W[target]["example"][0]
            points = [p for j, (p, *_) in enumerate(cells(3), 1) if j in subset]
            s = ray_reader(3, points)(spatial(words[i]))
            self.assertEqual(len(s if target == "word" else conjugacy(s)), 3)
            self.assertEqual([F[3], C[3] + 6 * len(points)], [38, 39])

    def test_multinomial_sandwich(self):
        for n in range(1, 4):
            based = Counter()
            cycles = defaultdict(set)
            for w in balanced(n):
                e = spatial(w)
                h = tuple(sorted(e))
                based[h] += 1
                cycles[h].add(necklace(e))
            for G, count in based.items():
                vertices = Counter(x for x, y in G)
                exits = Counter(G)
                upper = den = 1
                H = 0
                for x, v in vertices.items():
                    den *= v
                    u = v
                    for (a, b), c in exits.items():
                        if a == x:
                            upper *= comb(u, c)
                            H += c * log(3 * c / v)
                            u -= c
                    self.assertEqual(u, 0)
                self.assertLessEqual(count, upper)
                self.assertGreaterEqual(count * den, upper)
                self.assertGreaterEqual(len(cycles[G]) * 3 * n, count)
                self.assertLessEqual(H, 3 * n * log(3) - log(upper) + 1e-10)
                energy = sum(
                    (vertices[x] ** 0.5 - vertices[y] ** 0.5) ** 2 for (x, y) in exits
                )
                energy += sum(
                    v * (6 - sum(x == a or x == b for a, b in exits))
                    for x, v in vertices.items()
                )
                self.assertLessEqual(energy, 12 * H + 1e-10)
