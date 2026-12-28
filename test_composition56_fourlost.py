from unittest import TestCase

from composition.fiftysix import fourlost as f


class Four(TestCase):
    def test_profile(self):
        for sites in [[0, 2], [0, 2, 6], [1, 3, 7, 9]]:
            n = 11
            g, r = f.profile(n, sites)
            for i in range(n):
                left = min((i - x - 1) % n + 1 for x in sites)
                right = min((x - i) % n for x in sites)
                self.assertEqual(g[i], left + right)
            self.assertEqual(sum(r), n * (n * n - sum(g)))

    def test_four(self):
        t = f.family(4)
        self.assertEqual(t["endpoint"], 8)
        self.assertEqual(len({w[1][0] for w in t["candidates"]}), 4)
        self.assertEqual({w[1][-1] for w in t["candidates"]}, {8})

    def test_five(self):
        ex = f.census(7)
        self.assertEqual(ex["max"], [5, 2, 4, 2])
        _, words = ex["first"][0]
        self.assertEqual({sum(f.profile(7, x)[0]) for x in words}, {17, 19})
