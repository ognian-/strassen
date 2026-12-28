from unittest import TestCase

from composition.fiftysix import walls


class Walls(TestCase):
    def test_even(self):
        for m in [8, 10, 12, 100]:
            self.assertEqual(walls.lower(m), [4 * m, 3, m - 3])

    def test_odd(self):
        for m in [3, 5, 7, 9, 79]:
            self.assertEqual(walls.lower(m), [2, 2, m - 2])

    def test_pack(self):
        for m in [3, 5, 6, 7, 8]:
            for r, c, s, i, w, word in walls.board(m)["pivots"]:
                p = list(range(2 * m))
                for j in word:
                    p[j], p[j + 1] = p[j + 1], p[j]
                fixed = [0, m] if m % 2 else [0, 1, m, m + 1]
                self.assertEqual([p[v] for v in fixed], fixed)
                self.assertEqual(len(word), r)
                self.assertEqual(sum(1 << v for v in p[i : i + m]), w)
