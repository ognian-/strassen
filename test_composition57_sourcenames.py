from collections import Counter
from itertools import product
from unittest import TestCase

from composition.fortyseven.common import past


def evaluate(rows, v, x, m):
    return (
        sum(a * b for a, b in zip(rows[abs(v) - 1], x, strict=True))
        * (1 if v > 0 else -1)
        % m
    )


def exact(rows, i, j, m):
    p = [
        (evaluate(rows, i, x, m), evaluate(rows, j, x, m))
        for x in product(range(m), repeat=2)
    ]
    both = Counter(p)
    joint = Counter(tuple(sorted(x)) for x in p)
    first, last = (Counter(k) for k in zip(*p, strict=True))
    unmarked = Counter(z for r in p for z in set(r))
    return [
        max(both.values()),
        max(last.values()),
        max(first.values()),
        unmarked[0],
        max(unmarked.values()),
        max(joint.values()),
        sum(x == y for x, y in both),
        sum((y, x) in both for x, y in both),
    ]


class LostNames(TestCase):
    def test_all_twelve(self):
        r = past(57, "sourcenames")[1]
        for i, j, _, a, b, _ in r["source"]:
            for v, h in ((j, a), (-j, b)):
                self.assertEqual(exact(r["rows"], i, v, 12), r["prices"][h])
        for i, j, levels in r["binary"]:
            for h, stage in enumerate(levels, 1):
                for v, current in zip((j, -j), stage, strict=True):
                    self.assertEqual(exact(r["rows"], i, v, 2**h), current)

    def test_marked(self):
        r = past(57, "sourcenames")[1]
        for (_, _, _, f, g, t), result in r["final"]:
            unmarked = Counter()
            for x in product(range(12), repeat=2):
                v = [evaluate(r["rows"], j, x, 12) for j in (f, g, t)]
                for y in set(v[1:]):
                    unmarked[v[0], y] += 1
            self.assertEqual(
                (unmarked[0, 0], max(unmarked.values())), tuple(result[-2:])
            )
            self.assertEqual(result[-2:], [2, 3])

    def test_signed(self):
        for r, sizes in zip(
            past(57, "sourcenames"),
            ((28, 23, 22), (10, 1, 1), (1596, 1158, 1143)),
            strict=True,
        ):
            self.assertEqual(len(r["source"]), sizes[0])
            self.assertEqual(
                [sum(n for (bad, _, _), n in h if bad) for h in r["counts"]],
                [sizes[1], sizes[2], sizes[2]],
            )
            for i, j, k, x, y, pair in r["source"]:
                for a, b, c, d, s in pair:
                    self.assertEqual({i, j}, {abs(b), abs(d)})
                    self.assertLess(a, c)
                    self.assertEqual((b * d) < 0, bool(s))
                    fees = r["prices"][y if s else x]
                    self.assertGreater(fees[4], max(fees[1:3]))
