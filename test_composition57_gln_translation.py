"""Independent orbit and stabilizer counts for the Work 65 matrices."""

import unittest
from itertools import combinations, combinations_with_replacement

from composition.lvii_pilot.gln import translation as t


def orbit(m):
    # Right multiplication by X=A², Y=B² only. Inverses come from powers.
    queue = [(1, 0, 0, 1)]
    H = set(queue)
    for a, b, c, d in queue:
        for x in (
            (a, (2 * a + b) % m, c, (2 * c + d) % m),
            ((a - 2 * b) % m, b, (c - 2 * d) % m, d),
        ):
            if x not in H:
                H.add(x)
                queue.append(x)
    return H


class TranslationTests(unittest.TestCase):
    def test_two(self):
        for N in range(2, 7):
            m = 2**N
            H = orbit(m)
            self.assertEqual(len(H), 2 ** (3 * N - 4))
            self.assertTrue(
                all(a % 4 == d % 4 == 1 and b % 2 == c % 2 == 0 for a, b, c, d in H)
            )
            for k in range(3):
                K = {
                    x
                    for x in H
                    if all(
                        t.stable(x, r, m, k == 2 or k == 1 and r == 0)
                        for r in range(0, m, 2)
                    )
                }
                self.assertEqual(K, set(t.kernel(N, k)))
            if N == 6:
                # The smallest precision distinguishing target depth three.
                for r in (2, 4, 6, 8):
                    for z in (2, 4, 6, 8):
                        good = all(
                            (a % 8, b % 8, c % 8, d % 8) == (1, 0, 0, 1)
                            for a, b, c, d in H
                            if c == 0
                            and t.stable((a, b, c, d), r, m)
                            and t.stable((a, b, c, d), z, m)
                        )
                        self.assertEqual(good, len({0, r % 8, z % 8}) == 3)

    def test_odd(self):
        for p, k in ((3, 1), (3, 2), (3, 3), (5, 1), (7, 1)):
            m = p**k
            H = orbit(m)
            self.assertEqual(len(H), p ** (3 * (k - 1) + 1) * (p * p - 1))
            sign = {(a, 0, 0, a) for a in (1, m - 1)}
            for j in (0, 1):
                self.assertEqual(
                    {x for x in H if t.stable(x, 0, m, j) and t.stable(x, 2, m, True)},
                    sign,
                )
            st = {x for x in H if t.stable(x, 0, m) and t.stable(x, 2, m)}
            self.assertEqual(st == sign, m == 3)
            self.assertEqual({x for x in st if t.stable(x, -2, m)}, sign)
            if k > 1:
                self.assertTrue(
                    any(x not in sign and t.stable(x, 2 * p, m) for x in st)
                )

    def test_erasures(self):
        for q in (2, 3, 4, 6):
            for r in (2, 3):
                if r > q:
                    continue
                for e in range(5):
                    a = t.price(q, r, e)
                    self.assertEqual(
                        a,
                        min(
                            sum(s)
                            for s in combinations_with_replacement(range(e + 2), q)
                            if all(sum(j) > e for j in combinations(s, q - r + 1))
                        ),
                    )

    def test_extremal(self):
        for n in range(2, 6):
            for k in range(3):
                N, x = t.adversary(n, k)
                self.assertIn(tuple(x), t.kernel(N - 1, k))


if __name__ == "__main__":
    unittest.main()
