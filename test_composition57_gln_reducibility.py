"""Independent tree search, signed Weyl stabilizers and arithmetic of the D4 witness."""

import unittest
from functools import lru_cache
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial, prod

from composition.lvii_pilot.gln import reducibility as r


def part(a):
    return tuple(sorted(x for x in a if x))


@lru_cache(None)
def maximum(p, n, ordinary, full):
    # Direct maximization over all possible square roots of each previous class.
    best = 0
    alloc = [tuple(range(x // 2 + 1)) if full else (0, x // 2) for x in ordinary]
    for b in range(p + 1):
        a = p - b
        for split in product(*alloc):
            sizes = [n]
            bonus = a == b and n % 2 == 0
            for x, i in zip(ordinary, split, strict=True):
                sizes.extend((i, x - i))
                bonus &= 2 * i == x
            nxt = (a, b, part(sizes))
            if nxt == (p, n, ordinary):
                continue
            if not full and not bonus and any(split):
                continue
            value = a * b
            if bonus:
                value += (
                    2**a
                    * factorial(a)
                    * prod(range(1, n, 2))
                    * prod(factorial(i) for i in split)
                )
            best = max(best, value + maximum(*nxt, full))
    return best


def explicit_W(m):
    return [
        (u, s)
        for u in permutations(range(m))
        for s in product((1, -1), repeat=m)
        if prod(s) == 1
    ]


def index_W(W, v, n):
    stab = 0
    for u, s in W:
        b = (v[0] - s[0] * v[u[0]]) % n
        if not 2 * b % n and all(
            (v[i] - s[i] * v[u[i]]) % n == b for i in range(1, len(v))
        ):
            stab += 1
    # Sizes of real D blocks and the remaining A blocks
    from collections import Counter

    order = 1
    for k, j in Counter(min(i, (-i) % n) for i in v).items():
        order *= factorial(j)
        if not 2 * k % n:
            order *= 2 ** (j - 1)
    assert stab % order == 0
    return stab // order


class ClockTests(unittest.TestCase):
    def test_all_trees(self):
        for m in range(3, 13):
            self.assertEqual(maximum(m, 0, (), True), r.extremum(m))
        maximum.cache_clear()

    def test_weyl(self):
        for m in [3, 4, 5]:
            W = explicit_W(m)
            for n in (5, 8, 12) if m < 5 else (6,):
                for v in combinations_with_replacement(range(n // 2 + 1), m):
                    self.assertEqual(index_W(W, v, n), r.reduction_index(v, n, 1))

    def test_primitive(self):
        # One prime active, and every codimension-two face, by direct signed permutations.
        W = explicit_W(4)
        x, n, P = r.witness(4)
        self.assertEqual(len(P), 15)
        freq = [0, 0]
        for j in [0, 1]:
            for i, p in enumerate(P):
                d = (n // 4 // p) * (2**j)
                a = index_W(W, tuple(d * t % n for t in x), n)
                self.assertEqual(a, 2 if j == (i >= 3) else 1)
                freq[j] += a - 1
                for q in P[:i]:
                    self.assertEqual(index_W(W, tuple(d // q * t % n for t in x), n), 1)
        self.assertEqual(freq, [3, 12])

    def test_fixed_and_odd(self):
        for m in range(3, 16):
            if m % 2:
                self.assertEqual(r.extremum(m), comb(m, 2))
            if m <= 8:
                for s in [False, True]:
                    t, n = r.phases(m, s)
                    C = list(r.certificates(t, n))
                    self.assertEqual(len(C), r.one_layer(m) if s else r.extremum(m))
                    self.assertEqual(len({r.labels(m, c) for c in C}), len(C))


if __name__ == "__main__":
    unittest.main()
