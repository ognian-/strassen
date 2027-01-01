"""Independent checks for the two degrees, moving slot and singular family."""

from itertools import combinations
from unittest import TestCase

from composition.sixtyone import movement_singular as m


def allowed(jobs, omit):
    states = {0}
    for i, (l, r) in enumerate(jobs):
        if i not in omit:
            states = {
                s | 1 << j for s in states for j in range(l, r + 1) if not (s >> j & 1)
            }
    return bool(states)


class Physical(TestCase):
    def test_cut(self):
        boards = m.read("movement_singular", 61)["physical"]
        for jobs, triples, pairs, hits, counts in boards:
            n = len(jobs)
            ends = list(combinations(range(n), 2))
            old = {t for t in combinations(range(n), 3) if allowed(jobs, t)}
            self.assertEqual(triples, len(old))
            target = {p for t in old for p in combinations(t, 2)}
            self.assertEqual(pairs, len(target))
            views = []
            for cut in range(1, n - 1):
                fresh = [(a + (a > cut), b + (b + 1 >= cut)) for a, b in jobs]
                views.append({p for p in ends if allowed(fresh, p)})
            self.assertEqual(list(map(len, views)), hits)
            for k, (good, _) in enumerate(counts, 1):
                self.assertEqual(
                    sum(set().union(*c) == target for c in combinations(views, k)), good
                )
        self.assertEqual(
            [next(i for i, (x, _) in enumerate(q[-1], 1) if x) for q in boards[-2:]],
            [2, 3],
        )

    def test_larger_models(self):
        cases = [
            ((1, 1), (1, 1, 1, 2), (1, 1, 4), 0),
            ((), (1, 2), (1, 1, 1), 3),
            ((), (1, 5), (1, 6), 4),
            ((1,), (1, 1, 1), (1, 1, 1), 2),
            ((), (1, 9), (1, 1, 1, 9), 1),
            ((1,), (1, 1, 1, 1, 1, 7), (1, 1, 1, 1), 1),
        ]
        for model in cases:
            self.assertTrue(m.c.prior.contracts(*model))
            self.assertEqual(m.decode(m.obs(model)), m.c.key(*model))
        panel = m.read("movement_singular", 61)
        self.assertEqual([r[0] for r in panel["first"]], [18, 42, 72])
        for _, _, models, profiles in panel["first"]:
            for (n, a, b, z), hist in zip(models, profiles, strict=True):
                moments = tuple(sum(x**k * y for x, y in hist) for k in (1, 2, 3))
                self.assertEqual(moments, m.sums(n, a, b))
                self.assertEqual(z, moments[-1])
        self.assertEqual(len(m.family(128)[2]), 32)
