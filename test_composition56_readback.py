import unittest
from itertools import combinations

import numpy as np
from sympy import Matrix

from composition.fiftyfour import _addresses as ad
from composition.fiftysix import readback as r


class Recovery(unittest.TestCase):
    def test_exact_candidates(self):
        d = 1000003
        A = np.diag([d, 1, 1, 1])
        w = np.array([5 * d + 2, 1, 2, -1])
        V = np.array([[7, 2, 0, -1], [1, 1, 0, 1], [2, 1, 2, 1], [-3, 1, 0, 3]])
        q, y, *_ = r.price(A, w, V, d)
        self.assertEqual(y, [5 * d + 2, d, 2 * d, -d])
        for name, T in (("population", np.eye(4, dtype=int)), ("catalogue", V)):
            worst = 0
            for v in T:
                z = (int(v[0]) * pow(2, -1, d)) % d
                vals = []
                for n in range(-4, 5):
                    b = z + n * d
                    v0 = Matrix(A).inv() * (Matrix(v) - b * Matrix(w))
                    self.assertTrue(all(x.is_Integer for x in v0))
                    vals.append(max(abs(b), *map(abs, v0)))
                worst = max(worst, min(vals))
            self.assertEqual(worst, q[name]["minimum"][0])

    def test_two_move_prices(self):
        for label, mask, index, w in [
            ("open", 639, 45, "08"),
            ("frozen", 12903, 82, "9a"),
        ]:
            word = r.schedule(label)
            O = list(range(16))
            seen = []
            for j, batch in enumerate(["", *word.split(".")]):
                O = ad.permute(O, batch)
                if j == index:
                    seen.append(ad.permute(O, w))
                for k in range(15):
                    if k == 7 and label == "frozen":
                        continue
                    u = ad.permute(O, format(k, "x"))
                    self.assertTrue(
                        mask not in ad.observe(u) and 65535 - mask not in ad.observe(u)
                    )
                self.assertFalse(any(z in ad.observe(O) for z in [mask, 65535 - mask]))
            self.assertTrue(any(z in ad.observe(seen[0]) for z in [mask, 65535 - mask]))

    def test_earth_distance(self):
        for chosen in list(combinations(range(16), 8))[::853]:
            mask = sum(1 << j for j in chosen)
            for frozen in (True, False):
                a, w, t = r.moves(list(range(16)), mask, frozen)
                distances = []
                for j in range(16):
                    pos = sorted((j + x) % 16 for x in range(8))
                    if not frozen or sum(x < 8 for x in pos) == sum(
                        x < 8 for x in chosen
                    ):
                        distances.append(
                            sum(abs(x - y) for x, y in zip(chosen, pos, strict=True))
                        )
                self.assertEqual(min(distances), a)
                stop = ad.permute(list(range(16)), w)
                self.assertEqual(set((stop[t:] + stop[:t])[8:]), set(chosen))
