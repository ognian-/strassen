"""Contrast the last-question guard with explicit reply-by-reply play."""

import json
import unittest
from functools import cache
from itertools import pairwise
from pathlib import Path

from composition.fiftyfive.stopaddress import games
from composition.fiftythree.queries import outcome


def direct(V, A):
    labels = [tuple(a) for a in A]
    if len(A) == 4:
        labels.append((1, 5))
    choices = [
        sum(1 << i for i, v in enumerate(labels) if v in outcome(R, (0, 1), "pick"))
        for w, x, R in V
    ]
    n = len(labels)
    waived = [k for k in range(1 << n) if k.bit_count() <= 2]
    all_answers = set(waived)
    bit = [
        sum(1 << i for i, (w, x, R) in enumerate(V) if x >> k & 1)
        for k in range(max(x for w, x, R in V).bit_length())
    ]

    @cache
    def solve(possible, clean, t):
        common = (1 << n) - 1
        mandatory = 0
        for i, k in enumerate(choices):
            if possible >> i & 1:
                common &= k
            if clean >> i & 1 and k.bit_count() == 1:
                mandatory |= k
        if common or not mandatory:
            return all_answers
        accepted = {j for j in waived if j & mandatory == mandatory}
        if t:
            for yes in bit:
                left = solve((possible & yes) | clean, clean & yes, t - 1)
                if left <= accepted:
                    continue
                right = solve((possible & ~yes) | clean, clean & ~yes, t - 1)
                accepted.update(left & right)
        return accepted

    a = (1 << len(V)) - 1
    answer = [sorted(solve(a, a, t)) for t in (1, 2, 3)]
    solve.cache_clear()
    return answer


class TestWaived(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/waived.json").read_text())

        cls.ledger = cls.data["truth"]

    def test_explicit_replies(self):
        for (shape, A, V, T), (name, series) in list(
            zip(games(), self.ledger, strict=True)
        )[2:]:
            self.assertEqual(shape, name)
            self.assertEqual([x[1] for x in series[:3]], direct(V, A))

    def test_monotonicity(self):
        for shape, series in self.ledger:
            for (p, a, _, _), (q, b, _, _) in pairwise(series):
                self.assertLess(p, q)
                self.assertTrue(set(a) <= set(b))
            for t, waivers, counts, path in series:
                self.assertEqual(bool(waivers), bool(path))
                self.assertEqual(len(counts), t)
                self.assertEqual(sorted(set(waivers)), waivers)
                self.assertTrue(all(k.bit_count() <= 2 for k in waivers))
        self.assertIn(0, self.ledger[2][1][-1][1])

    def test_fixed_ancestors(self):
        _shape, A, V, T = list(games())[1]
        tries, edits, checks = self.data["repair"]
        labels = [tuple(a) for a in A]
        clients = [
            (x, {j for j, a in enumerate(labels) if a in outcome(R, (0, 1), "pick")})
            for w, x, R in V
        ]
        parents = {
            j: (i, k, v)
            for i, (k, l, r) in enumerate(T)
            if k >= 0
            for j, v in ((l, 0), (r, 1))
        }
        for cut, short, ok, index, z in tries:
            if ok:
                self.assertEqual([x[1][0] for x in checks], [16, 16])
                self.assertTrue(edits)
                continue
            prefix = []
            while index:
                index, k, v = parents[index]
                prefix.append((k, v))
            self.assertEqual(len(prefix), cut)
            live = [
                (i, sum((x >> k & 1) != v for k, v in prefix))
                for i, (x, F) in enumerate(clients)
            ]

            @cache
            def feasible(hypotheses, t, short=tuple(short)):
                common = set.intersection(*(clients[i][1] for i, m in hypotheses))
                if common and (
                    t or all(m for i, m in hypotheses) or common.intersection(short)
                ):
                    return True
                if not t:
                    return False
                for query in range(28):
                    if len({clients[i][0] >> query & 1 for i, m in hypotheses}) == 1:
                        continue
                    for y in 0, 1:
                        nxt = [
                            (i, m + ((clients[i][0] >> query & 1) != y))
                            for i, m in hypotheses
                        ]
                        if not feasible(tuple((i, m) for i, m in nxt if m <= 1), t - 1):
                            break
                    else:
                        return True
                return False

            self.assertFalse(
                feasible(tuple((i, m) for i, m in live if m <= 1), 12 - cut)
            )
            feasible.cache_clear()

    def test_honest_and_single_lie(self):
        for (_shape, A, V, _), (_name, series) in zip(
            games(), self.ledger, strict=True
        ):
            labels = [tuple(a) for a in A]
            if len(A) == 4:
                labels.append((1, 5))
            for bound, sets, _, path in series:
                if not sets:
                    continue
                it = iter(path)

                def read(it=it):
                    k = next(it)
                    if k < 0:
                        return k
                    return k, read(), read()

                tree = read()
                self.assertEqual(list(it), [])
                for word, x, R in V:
                    served = outcome(R, (0, 1), "pick")
                    possible = [k for k, a in enumerate(labels) if a in served]
                    for lie in range(bound + 1):
                        node = tree
                        depth = 0
                        while isinstance(node, tuple):
                            query, yes, no = node
                            depth += 1
                            node = yes if (x >> query & 1) ^ (depth == lie) else no
                        self.assertLessEqual(depth, bound)
                        if node != -1:
                            self.assertIn(labels[-2 - node], served)
                        elif not lie and len(possible) == 1:
                            self.assertTrue(sets[0] >> possible[0] & 1)

    def test_paid_consequences(self):
        a, b = [{t: w for t, w, n, p in series} for shape, series in self.ledger[:2]]
        self.assertEqual(a, {7: [], 8: [33, 257, 288]})
        self.assertEqual(b, {8: [3], 9: [1, 3, 5, 9, 17, 33]})
        tries, edits, _checks = self.data["repair"]
        self.assertEqual([x[:3] for x in tries if x[2]], [[10, [1, 3], True]])
        self.assertEqual(len(edits), 123)
        for prices, p, q, fixed in [
            ([19, 16, 13, 13], 3, 1, 19),
            ([19, 19, 16, 16, 14, 13], 3, 2, 19),
            ([18, 15, 13, 13], 3, 1, 18),
            ([18, 18, 16, 15, 13, 13], 5, 4, 18),
        ]:
            self.assertEqual(
                min(q * y + p * x for x, y in enumerate(prices)), q * fixed
            )
