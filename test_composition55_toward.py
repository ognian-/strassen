"""Independent checks for the marked triangular walks."""

import unittest
from collections import Counter
from itertools import permutations

from composition.fiftyfive import toward as t
from composition.liv_pilot.punctures import ray_reader, spatial


def edges(w, start=(0, 0, 0)):
    p = list(start)
    ans = Counter()
    for c in w:
        ans[tuple(p), c] += 1
        p[ord(c) - 88] += 1
    return ans


class Winding(unittest.TestCase):
    def test_strips(self):
        self.assertEqual(
            t.strips(2, 2), [2, 2, 39, [(0, 169), (1, 280), (2, 150), (3, 24), (4, 1)]]
        )
        # On a single row there is one necessary threshold between each
        # consecutive pair of connected intervals of possible Y positions.
        prices = Counter()
        for subset in range(1, 16):
            for veto in range(8):
                allowed = (subset & (subset >> 1) & ~veto).bit_count()
                prices[subset.bit_count() - 1 - allowed] += 1
        self.assertEqual(t.strips(3, 1), [3, 1, 15, sorted(prices.items())])

    def test_cancellation(self):
        a, b = t.PAIR
        count = edges(a)
        count.subtract(edges(b))
        for x, y, z, k, s in t.spelling(3, t.MARKS, t.PAIR):
            p = x, y, z
            i, j = (k + 1) % 3, (k + 2) % 3
            # The three vertices of a covered triangle sum to this centroid.
            for u, v in [(i, j), (j, i)]:
                q = [3 * x, 3 * y, 3 * z]
                q[u] += 2
                q[v] += 1
                self.assertNotIn((q[0] - q[2], q[1] - q[2]), t.MARKS)
            left, right = chr(88 + i), chr(88 + j)
            if s < 0:
                left, right = right, left
            for _ in range(abs(s)):
                count.update(edges(left + right, p))
                count.subtract(edges(right + left, p))
        self.assertFalse(any(count.values()))

    def test_components(self):
        read = ray_reader(3, t.MARKS)

        def result(w):
            e = spatial(tuple({"X": 1, "Y": 3, "Z": 6}[x] for x in w))
            return read(e)

        for w in t.PAIR:
            self.assertEqual(result(w), ())
            seen = {w}
            q = [w]
            for u in q:
                for i in range(8):
                    v = u[:i] + u[i + 1] + u[i] + u[i + 2 :]
                    if v not in seen and not result(v):
                        q.append(v)
                        seen.add(v)
            self.assertEqual(len(seen), 2)
            self.assertEqual(len(seen & set(t.PAIR)), 1)
        z = t.certificate()
        self.assertEqual(
            [
                z[x]
                for x in (
                    "area",
                    "winding",
                    "free",
                    "based",
                    "integral",
                    "both",
                    "positive",
                )
            ],
            [10, 16, 16, 18, 19, 21, 22],
        )
        self.assertEqual(
            max(max(order(p, i) for i in range(4)) for p in permutations(range(4))), 4
        )

    def test_lifts(self):
        for n in range(1, 8):
            faces = [
                ((x, y, z), k)
                for k in range(3)
                for x in range(n + (k == 0))
                for y in range(n + (k == 1))
                for z in range(n + (k == 2))
            ]
            crossing = {}
            for f in faces:
                for v in t.rhombus(*f):
                    crossing.setdefault(v, set()).add(f)
            self.assertEqual(len(crossing), 6 * n * n)
            for fs in crossing.values():
                chain = t.lift(n, fs)
                self.assertEqual({f for f, x in chain}, fs)
                self.assertEqual(chain[-1][1], ())


def order(p, i):
    v = p[i]
    length = 1
    while v != i:
        v = p[v]
        length += 1
    return length
