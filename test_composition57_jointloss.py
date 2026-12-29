from collections import deque
from itertools import combinations
from unittest import TestCase

from composition.fiftyseven import turnfleet as f
from composition.fortyseven.common import past


def travel():
    # Direct BFS on layouts and the set of unordered last pairs encountered.
    Q = {p: i for i, p in enumerate(combinations(range(5), 2))}
    home = tuple(range(5))
    initial = (home, 1 << Q[3, 4])
    seen = {initial}
    todo = deque([(initial, 0)])
    result = [[0, 0]] + [[None, None] for _ in range(10)]
    while todo:
        (p, u), d = todo.popleft()
        t = result[u.bit_count()]
        if t[0] is None:
            t[0] = d
        if p == home and t[1] is None:
            t[1] = d
            if u.bit_count() == 10:
                break
        for i in range(4):
            q = p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
            w = u | (1 << Q[tuple(sorted(q[-2:]))])
            if (q, w) not in seen:
                seen.add((q, w))
                todo.append(((q, w), d + 1))
    return result


class Coding(TestCase):
    def test_orders(self):
        D = past(57, "jointloss")
        self.assertEqual(
            [[r["bill"] for r in v["tests"]] for v in D],
            [[5, 6, 9, 10, 12, 14], [6, 7, 9, 11, 12, 15]],
        )
        self.assertEqual(D[0]["exchange"], D[1]["exchange"])
        for v in D:
            for r in v["tests"]:
                self.assertEqual(r["attempts"][-1][0], r["bill"] - v["mark"])
                self.assertTrue(all(k < 2500001 for n, k, h in r["attempts"]))
                self.assertGreater(r["replay"][0], 0)

    def test_route(self):
        D = past(57, "turnfleet")
        self.assertEqual(D["visits"], travel())
        self.assertEqual(D["visits"][-1], [19, 26])
        self.assertEqual([r[1] for r in D["thresholds"]], [59, 61, 60, 60, 59, 59])
        self.assertEqual(f.bounds(D["visits"], 361), [19, 25])
        for d in range(362, 368):
            self.assertEqual(f.bounds(D["visits"], d), [19, 26])

    def test_static(self):
        Z = past(57, "turnfleet")
        for d in range(1, 103):
            q, r = divmod(d, 6)
            masks = Z["static"][r][1] + q * Z["static"][6][1]
            self.assertEqual(len(masks), f.length(d))
            self.assertTrue(all(t.bit_count() == 3 for t in masks))
            for x, y in combinations(range(5), 2):
                self.assertGreaterEqual(
                    sum(((t >> x) ^ (t >> y)) & 1 for t in masks), d
                )
