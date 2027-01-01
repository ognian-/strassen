"""Use actual projective lines, signed histories, and a one-lie physical replay."""

from itertools import combinations
from unittest import TestCase

from composition.sixtyone import movement_keep as k


def play(loc, second, e, both):
    def follow(credits, paid, left):
        live = [i for i, x in enumerate(credits) if x]
        if len(live) == 1:
            j = live[0]
            assert j == loc
            # The last game has just three hypotheses and two singleton tests.
            plus = (j + 1) % 8
            minus = (j - 1) % 8
            options = {t: credits[j] for t in (plus, minus, None)}

            def finish(options):
                if len(options) == 1:
                    assert second == next(iter(options))
                    return 0
                t = next(a for a in options if a is not None)
                children = []
                for ans in [False, True]:
                    u = {a: x - int(ans != (a == t)) for a, x in options.items()}
                    if u[second] > 0:
                        children.append(finish({a: x for a, x in u.items() if x > 0}))
                return 1 + max(children)

            return paid + finish(options)
        if not both and paid == 8 * e and max(credits) == 1 and len(live) == 8:
            assert credits[loc] == 1
            return paid + 8
        j = max(live, key=credits.__getitem__)
        answers = []
        for ans in (0, 1):
            d = int(ans != (j == loc))
            if left >= d:
                n = tuple(max(0, x - (ans != (i == j))) for i, x in enumerate(credits))
                answers.append(follow(n, paid + 1, left - d))
        return max(answers)

    return follow((e + 1,) * 8, 0, e)


class Retained(TestCase):
    def test_gains(self):
        q = k.read("movement_keep", 61)
        rows = k.p.records()
        for both in (True, False):
            for e in range(2):
                count = []
                for (target, z, v), (_, _, _, zero) in zip(
                    rows, q["statuses"], strict=True
                ):
                    self.assertEqual(int(bool(zero)), target)
                    self.assertFalse(v[2 * z])
                    count.append(play(z, zero[0] if zero else None, e, both))
                self.assertEqual(max(count), 8 * (e + 1) + int(both))
        # Direction becomes recoverable on the first word with one extra calibrated exposure.
        for j in range(8):
            pair = [v[2 * ((j + 1) % 8)] for t, x, v in rows if not t and x == j]
            self.assertEqual(sorted(pair), [8, 10])

    def test_suffix(self):
        q = k.read("movement_keep", 61)
        mats = k.p.quartet()
        self.assertEqual(q["graph"]["minimum"], [0, 4, 4, 10])
        self.assertEqual(sum(row[1] for row in q["graph"]["menus"]), 1578)
        for mask, n, w, z in q["graph"]["menus"]:
            for index, m in enumerate(mats):
                M = k.p.times(m, k.p.matrix(w))
                self.assertTrue(k.p.tr(M) % 2)
                for i, v in enumerate(k.p.DIRS):
                    self.assertEqual(z[i] >> index & 1, int(k.p.area(M, v, 13) == 0))
        for d in range(1, 12):
            masks = [3] * ((d + 1) // 2) + [6] * ((d + 1) // 2) + [5] * (d // 2)
            dist = min(
                sum((m >> i ^ m >> j) & 1 for m in masks)
                for i, j in combinations(range(4), 2)
            )
            self.assertEqual(dist, d)

    def test_signs(self):
        q = k.read("movement_keep", 61)
        for power, _, rows in q["signed"]:
            for move, _, directed, unordered, _ in rows:
                if power == 2:
                    self.assertEqual((directed, unordered), (0, 0))
                elif move == [2, 2, 1, 1]:
                    self.assertEqual((directed, unordered), (48, 0))
