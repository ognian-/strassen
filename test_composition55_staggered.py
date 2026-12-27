"""Enumerate the assignments on each day from physical indices."""

from functools import cache
from itertools import permutations
from unittest import TestCase

from composition.fiftyfour.common import past


def cost(w, h, mix):
    a, b, c = mix
    L = "A" * a + "B" * b + "C" * c + "W"

    @cache
    def solve(t, dead, pre):
        if t == len(w):
            return 0
        names = w[t - len(pre) : t + 1]
        free = set(range(len(L))) - dead

        def ok(p):
            return all(L[x] in (w, "C", "W") for x, w in zip(p, names, strict=True))

        def delta(q, p):
            return sum(x != v for x, v in zip(q, p, strict=False))

        answers = [p for p in permutations(free, len(names)) if ok(p)]
        ans = 100
        for p in answers:
            if not dead and p[:-1] != pre:
                continue
            worst = solve(t + 1, dead, p[1:] if len(p) == h else p)
            if len(dead) < 2:
                for i in free - {len(L) - 1}:
                    worst = max(
                        worst,
                        min(
                            (
                                delta(p, q)
                                + solve(t + 1, dead | {i}, q[1:] if len(q) == h else q)
                                for q in answers
                                if i not in q
                            ),
                            default=100,
                        ),
                    )
            ans = min(ans, delta(pre, p) + worst)
        return ans

    return solve(0, frozenset(), ())


class Staggered(TestCase):
    def test_strict(self):
        for row in past(55, "staggered")["named"]:
            if row["word"].isupper():
                self.assertEqual(
                    cost(row["word"], row["h"], row["mix"]), row["prices"][0][0]
                )

    def test_horizon(self):
        rows = past(55, "staggered")["small"]
        for h, n, size, counts, gaps in rows:
            self.assertEqual(size, 2 ** (n - 1) * (h + 2) * (h + 3) // 2)
            self.assertEqual(size, sum(k for _, k in counts))
            if n <= h + 1 or h == 1:
                self.assertFalse(gaps)
        self.assertEqual(next(z for *_, z in rows if z), [["ABBA", 2, 0, 3, 0]])
