"""Reprove the binary lower bound independently in the original 9 by 9 matrices."""

from functools import cache
from itertools import product
from unittest import TestCase

from composition.sixtythree.rightsets_two import inputs, lx


def elements(x):
    while x:
        b = x & -x
        yield b.bit_length() - 1
        x ^= b


def plus(M, x):
    return M + [v ^ x for v in M]


def basis(L):
    rows = {}
    for x in L:
        while x:
            t = x & -x
            if t not in rows:
                rows[t] = x
                break
            x ^= rows[t]
    return list(rows.values())


def components(x):
    return [x >> (9 * i) & 511 for i in range(9)]


@cache
def rank(x):
    return len(basis(components(x)))


def words(q):
    M = [0]
    for v in q:
        M = plus(M, v)
    return M


def verify(inputs_, pair):
    kernel = words(pair)

    def clean(x):
        return min(x ^ v for v in kernel)

    @cache
    def low(x):
        return min(rank(x ^ v) for v in kernel)

    pool = sorted(set(map(clean, words(inputs_))))
    assert len(pool) == 64 and rank(0) == 0
    M = [0]
    while len(M) < 64:
        y = max(
            (t for t in pool if t not in M),
            key=lambda t: sum(2 ** low(h ^ t) for h in M),
        )
        M = plus(M, y)
    assert sorted(M) == pool

    @cache
    def removals(x):
        d = low(x)
        answers = set()
        for v in kernel:
            y = x ^ v
            if rank(y) != d:
                continue
            R = components(y)
            C = [sum(((w >> i) & 1) << j for j, w in enumerate(R)) for i in range(9)]
            for a, b in product(words(basis(C))[1:], words(basis(R))[1:]):
                z = sum(b << (9 * j) for j in elements(a))
                if rank(z ^ y) < d:
                    answers.add(clean(z))
        return answers

    def reject(A):
        tight = []
        for t, x in A:
            d = t.bit_count()
            r = low(x)
            if r > d:
                return True
            if d == r and d:
                tight.append((d, t, x))
        assert tight
        d = min(t[0] for t in tight)
        covered = {}
        for h, t, x in tight:
            if h > d + 1:
                continue
            for i in elements(t):
                R = removals(x)
                covered[i] = covered[i] & R if i in covered else R
                if not covered[i]:
                    return True
        i = min(covered, key=lambda j: len(covered[j]))
        bit = 1 << i
        for z in covered[i]:
            C = tuple((t ^ bit, x ^ z) if t & bit else (t, x) for t, x in A)
            if not reject(C):
                return False
        return True

    D = [low(x) for x in M]
    size = 2048
    universe = (1 << size) - 1
    # Bit t of W[k] says that the proposed word t contains at least k ones.
    W = [sum(1 << j for j in range(size) if j.bit_count() >= k) for k in range(7)]
    even = [sum(1 << j for j in range(size) if not j >> i & 1) for i in range(11)]

    @cache
    def legal(k, t):
        if not t:
            return W[k]
        i = (t & -t).bit_length() - 1
        b = 1 << i
        a = legal(k, t ^ b)
        return ((a & even[i]) << b) | ((a >> b) & even[i])

    @cache
    def orientations(tied):
        possible = universe
        for i in elements(tied):
            possible &= even[i] | ~even[i - 1]
        return possible

    schedule = {
        d: sorted(range(d), key=lambda i, d=d: -D[d + i]) for d in (1, 2, 4, 8, 16, 32)
    }

    def test(R, tied, empty):
        d = len(R)
        if d == 64:
            assert reject(tuple(zip(R[1:], M[1:], strict=True)))
            return 1
        possible = orientations(tied)
        if d == 32:
            for i in elements(empty):
                possible &= ~even[i]
        for i in schedule[d]:
            possible &= legal(D[d + i], R[i])
            if not possible:
                return 0
        total = 0
        for t in elements(possible):
            total += test(plus(R, t), tied & ~(t ^ (t << 1)), empty & ~t)
        return total

    return test([0], 2046, 2047)


class Rank(TestCase):
    def test_no_eleven(self):
        T, goal, _, pair = inputs()
        S = words(goal)
        self.assertTrue(set(pair) <= set(S))
        self.assertEqual(len(set(S)), 256)
        self.assertEqual(verify(goal, pair), 165)
        W = lx.decode(lx.read("sevenlabels")["packed"][0][1:])
        self.assertEqual(lx.tensor(W), T)
        self.assertEqual(len(W), 15)
        self.assertIn(lx.FIX, W)
        for x, y, z in W:
            if (x, y, z) != lx.FIX:
                self.assertEqual((y & 54).bit_count() % 2, 0)
                self.assertEqual(z & 260, 0)
