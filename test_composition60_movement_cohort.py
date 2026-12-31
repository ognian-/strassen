"""Known controls, both children of every policy, and a delayed-price lower witness."""

import unittest
from functools import cache

from composition.fiftyseven.rightsets import read
from composition.sixty import movement_cohort as m


@cache
def game(index):
    return read(f"movement_cohort{index}", 60)


def allowed(h, k, i, q, b):
    # All choices of group and subset size. Keep physical indices even at zero.
    @cache
    def search(g, k, b, q):
        if b < 0 or q < 0 or m.records(g, k) > 1 << b:
            return False
        if not k:
            return True
        if k == sum(x > 0 for x in g):
            return sum(map(m.bits, g)) <= b and m.bits(g[i]) <= q
        return any(
            branch(g, k, b, q, j, a) for j, s in enumerate(g) for a in range(1, s + 1)
        )

    def branch(g, k, b, q, j, a):
        d = m.bits(a)
        return search(
            g[:j] + (g[j] - a,) + g[j + 1 :], k, b - 1, q - (j == i)
        ) and search(
            g[:j] + (0,) + g[j + 1 :], k - 1, b - 1 - d, q - (1 + d) * (j == i)
        )

    return {
        (j, a)
        for j, s in enumerate(h)
        for a in range(1, s + 1)
        if branch(h, k, b, q, j, a)
    }


class DelayedPrices(unittest.TestCase):
    def test_positions(self):
        z = game(2)
        self.assertEqual(z["archive"]["reserve"], [6, 0, 2])
        self.assertEqual([x[1] for x in z["tape"]], [27] * 11)
        for i, t in enumerate(z["tape"]):
            self.assertEqual(m.play(z["game"], z["archive"], i), t)
            self.assertEqual(t[-1][:24], z["tape"][0][-1][:24])

    def test_certificates(self):
        for i in range(3):
            z = game(i)
            self.assertEqual(m.certify(z["game"], z["archive"]), z["decisions"])

    def test_laws(self):
        a, b, d = [game(i)["game"] for i in range(3)]
        self.assertEqual(a["first"], [[9, 8], [10, 8]])
        self.assertEqual(
            [p for p, _, _ in a["price"] + b["price"]], [4, 5, 7, 8, 9, 10, 11, 15]
        )
        self.assertEqual(
            [x for x in a["open"] + b["open"] if x[-2] != x[-1]], [[10, 10, 0, 4, 5]]
        )
        self.assertEqual(d["gap"], [[0, 1], [1, 1]])
        self.assertEqual(
            [t[:2] for t in d["lag"]], [[j, int(j < 25)] for j in range(1, 26)]
        )
        self.assertEqual(d["idle"][0][:2], [25, 0])

    def test_last_five(self):
        h = (1, 1, 4, 10, 10)
        self.assertEqual(allowed(h, 1, 3, 4, 5), {(4, 10)})
        self.assertEqual(allowed(h, 1, 4, 4, 5), {(3, 10)})

    def test_conflicts(self):
        for k, *v in game(2)["game"]["clash"]:
            h = tuple(x // 8 for x in v)
            assert k == 1 and h[-2] >= 9 and h[-1] <= 10
            actions = [allowed(h, k, i, v[i] % 8, 5) for i in (len(h) - 2, len(h) - 1)]
            self.assertTrue(all(actions))
            self.assertFalse(set.intersection(*actions))

    def test_singleton(self):
        from composition.sixty.movement_deadline import run

        z = read("movement_deadline", 60)
        import json

        self.assertEqual(json.loads(json.dumps(run(game(2)))), z)
        self.assertEqual(len(z["signals"]), 256)
        self.assertEqual(z["signals"][0], 16)
        self.assertEqual(len(z["clashes"]), 5)
