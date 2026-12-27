"""Independent checks for destructive costs and deletion."""

import unittest
from functools import cache
from itertools import permutations, product
from math import comb

from composition.fiftyfive import overwrite as O


@cache
def plans(n):
    if n == 1:
        return (None,)
    return tuple(
        (i, n - i, x, y) for i in range(1, n) for x in plans(i) for y in plans(n - i)
    )


def evaluate(plan, B, L):
    if plan is None:
        return O.bits(L), {(0, 1): L * O.bits(B[1])}
    i, j, x, y = plan
    a, p = evaluate(x, B, L)
    b, q = evaluate(y, B, L)
    merged = p | q | {tuple(sorted((i, j))): B[i] * B[j] * O.bits(B[i + j])}
    return max(a, b + O.bits(B[i]), O.bits(B[i + j])), merged


def test_response(jobs, n):
    sites = range(1, n + 1)
    return any(
        all(a <= x <= b for (a, b), x in zip(jobs, p))
        for p in permutations(sites, len(jobs))
    )


class Overwrite(unittest.TestCase):
    def test_trees(self):
        for n in range(2, 9):
            for m in {n, 2 * n, 4 * n}:
                B = O.alphabet(n, m)

                def point(P, B=B, m=m):
                    a, t = evaluate(P, B, comb(m + 1, 2))
                    return sum(t.values()), a

                results = list(map(point, plans(n)))
                X = O.price(n, m)
                self.assertEqual(min(a for t, a in results), X["destructive"])
                self.assertEqual(
                    min(results), (X["best_store"], X["table_minimizer_peak"])
                )

    def test_update(self):
        # Empty and singleton named deletion subsets, followed by refills.
        n = 3
        jobs = tuple(O.slots(n))
        histories = list(product(jobs, repeat=2))
        plain = {}
        edited = set()
        for x, y in histories:
            row = tuple(test_response((x, y, z), n) for z in jobs)
            after = tuple(
                test_response((w, a, b), n) for w in (x, y) for a, b in histories
            )
            plain.setdefault(row, []).append((x, y))
            edited.add((row, after))
        self.assertEqual(len(plain), 8)
        self.assertEqual(len(edited), 36)
