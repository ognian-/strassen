import unittest

from composition.fiftyseven.rightsets import read


class Seam(unittest.TestCase):
    def test_population(self):
        D = read("spiralseam", 59)
        self.assertEqual(D["upper"][-1], 39)
        self.assertEqual(sum(D["counts"].values()) + len(D["remaining"]), D["tested"])
        self.assertEqual(D["counts"]["2/clique"], 12)
        remaining = D["remaining"]
        self.assertEqual(len(remaining), 224)
        self.assertTrue(all({165, 179}.intersection(t) for t in remaining))
        self.assertTrue(all({177, 466}.intersection(t) for t in remaining))
        self.assertEqual(sum(177 in t for t in remaining), 216)
        self.assertFalse(set.intersection(*map(set, remaining)))
        self.assertFalse({165, 179}.intersection(D["upper"][:2]))
        self.assertTrue(all(t[-1] is None for t in D["trials"]))
