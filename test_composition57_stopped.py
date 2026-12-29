from functools import cache
from itertools import product
from unittest import TestCase

from composition.fiftyseven import stopped as s
from composition.fortyseven.common import past


def literal(q, home):
    # Every remaining individual action is a choice. Limit the horizon
    # rather than making any assumption about the first split.
    @cache
    def can(c, X, left):
        if len({s.truth(w)[q] for w in X}) == 1 and (
            not home or all(not a % b for w in X for a, b in zip(c, w, strict=True))
        ):
            return True
        if not left:
            return False
        for i in range(3):
            u = (*c[:i], c[i] + 1, *c[i + 1 :])
            pos = tuple(w for w in X if not u[i] % w[i])
            neg = tuple(w for w in X if u[i] % w[i])
            if (not pos or can(u, pos, left - 1)) and (
                not neg or can(u, neg, left - 1)
            ):
                return True
        return False

    return can


class Stopped(TestCase):
    def test_exact_actions(self):
        for q, h in product(range(2), repeat=2):
            reachable = literal(q, h)
            solve = s.fees(q)
            _, _, late, maybe, marked, _ = s.classify([1, 2, 4], q)
            for D in (late, maybe, marked):
                for key, G in D.items():
                    c = key[0][0] if D is marked else key[0]
                    X = tuple(sorted(G))
                    n = solve(c, X, h)
                    self.assertTrue(reachable(c, X, n))
                    if n:
                        self.assertFalse(reachable(c, X, n - 1))

    def test_ratios(self):
        solve = s.fees(1)
        for d in (2, 3, 10, 154):
            X = ((1, d, d), (1, 2 * d, d))
            self.assertEqual(s.trace(X[0], 1, (0, d)), s.trace(X[1], 1, (0, d)))
            self.assertEqual(solve((d, d - 1, d), X, False), 1)
            self.assertEqual(solve((0, 0, 0), X, False), d)
            Y = ((d, 1, d), (d, 1, 2 * d))
            self.assertEqual(s.trace(Y[0], 1, (2, d)), s.trace(Y[1], 1))
            self.assertEqual(solve((d, 1, d), Y, False), 2 * d)
            self.assertEqual(solve((0, 0, 0), Y, False), d)

    def test_indicated(self):
        z = past(57, "stopped")
        self.assertEqual(
            [x["erased"]["sums"][0] - x["optional"]["sums"][0] for x in z],
            [20, 6, 56, 8, 0, 4, 0, 8],
        )
        self.assertTrue(all(min(row["missed"]["effect"]) > 0 for row in z))
