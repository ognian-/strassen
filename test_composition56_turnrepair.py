"""Generate arc weights by physical centres and check the reverse window order."""

import unittest
from itertools import product

from composition.fiftysix import turnrepair as t
from composition.fortyseven.common import past


class Strip(unittest.TestCase):
    def test_reverse(self):
        for result in past(56, "turnrepair")["turns"]:
            r = result["jump"]
            L, k, W = result["profile"]
            edges, n, _Z, G = t.windows(r, L, W)
            # Reverse along a word, charge each transition as before.
            _, p = t.inequalities([(b, a, w) for a, b, w in reversed(edges)], n, k)
            self.assertLessEqual(max(p), result["graph"][-1])
            self.assertGreater(sum(W), (25 if r == 3 else 39) * k)

            # Count every independent window by an opposite reverse scan.
            def visit(left, G=G):
                count = 1
                while left:
                    j = left.bit_length() - 1
                    left ^= 1 << j
                    count += visit(left & ~G[j])
                return count

            self.assertEqual(visit((1 << len(G)) - 1), len(edges))

    def test_blocked(self):
        for result in past(56, "turnrepair")["turns"]:
            r = result["jump"]
            d, V = result["pinned"]

            def centers(i, h, r=r):
                a = h - max(i, 0)
                b = h + min(i, 0)
                return {
                    (u, v)
                    for u, v in product(
                        range(a - r, a + r + 1), range(b - r, b + r + 1)
                    )
                    if max(abs(a - u), abs(b - v)) == r and (max(u, v), v - u) < (h, i)
                }

            X = centers(d, 0)
            for c, (i, h) in enumerate(V):
                self.assertTrue(X & centers(i, h))
                self.assertEqual((t.STRIP[r][i + r + 1] + h) % len(V), c)
