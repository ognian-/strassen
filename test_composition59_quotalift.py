"""Check the staged paths after each individual exchange."""

from collections import Counter
from unittest import TestCase

from composition.fiftyseven.movement import read


class TestQuotaLift(TestCase):
    def replay(self, d, X, Y, B, P, path):
        P = list(P)
        for i, j, _ in path:
            P[i], P[j] = P[j], P[i]
            A = Counter(
                next((k for k in range(d) if (X[x] - Y[z]) % 3 ** (k + 1)), d)
                for x, z in enumerate(P)
            )
            self.assertTrue(all(A[k] for k in range(d)))
            self.assertLessEqual(A[d], B)
        self.assertEqual(P, list(range(3 * d)))

    def test_journeys(self):
        D = read("quotalift", 59)
        cases = set()
        for X, Y, B, freq, actions, S in D["complete"]:
            self.assertLessEqual(max(i for i, _ in freq), 7)
            cases.update(actions)
            for P, path in S.values():
                self.replay(2, X, Y, B, P, path)
        self.assertIn("clear", cases)
        for d, B, h, X, Y, P, path in D["dominant"]:
            self.assertEqual(path is None, h > B + 1)
            if path is not None:
                self.replay(d, X, Y, B, P, path)
            if h == B:
                from composition.fiftynine.quotalift import journey

                kinds, replay = journey(X, Y, P, B)
                self.assertGreater(kinds["heavy"], 0)
                self.assertEqual(replay, path)
        for d, B, q, X, Y, P, path in D["staircase"]:
            self.assertEqual(len(path), 3 * q - (B + 1) // 2)
            self.replay(d, X, Y, B, P, path)

    def test_failed_release(self):
        from itertools import permutations

        D = read("quotalift", 59)
        for a, d, m, X, Y in D["chain"]:
            self.assertEqual(d, 2 * a + 3)
            self.assertEqual(dict(X)[0] + dict(Y)[0] - m, 2)
        a, d, m, L, R = D["chain"][0]
        X, Y = [[v for v, n in rows for _ in range(n)] for rows in (L, R)]
        x = [0, 1, 3, 9, 27] + X

        def good(t, b):
            A = Counter(
                next((k for k in range(d) if (u - v) % 3 ** (k + 1)), d)
                for u, v in zip(x[: len(t)], t, strict=True)
            )
            return all(A[k] for k in range(d)) and A[d] <= b

        early = [1, 4, 12, 36, 108]
        self.assertEqual([u for u in permutations(early) if good(u, 0)], [tuple(early)])
        for v in set(permutations(Y)):
            y = early + list(v)
            for i in range(len(x)):
                for j in range(i):
                    y[i], y[j] = y[j], y[i]
                    self.assertFalse(good(y, 1))
                    y[i], y[j] = y[j], y[i]
