"""Cross-check the Campaign XX fold assessment using independent observers."""

import json
from itertools import combinations, combinations_with_replacement, permutations, product
from math import prod
from random import Random
from unittest import TestCase

from composition import fold_pilot as f
from composition.eighteen.union import stream
from composition.nineteen import chiral, wires


def read():
    return json.loads((f.ARCHIVE.parent / "campaign20/fold_pilot.json").read_text())


class FoldTests(TestCase):
    def test_equal_prices_split_after_gluing(self):
        w = wires.w
        last = wires.partition((2, 0, 0, 0, 0, 0))
        self.assertEqual(w.profile(last), (2, 2, 0))
        for heights, rank, price in [
            ((6, 6, 6, 5, 0, 0), 21, 3),
            ((6, 6, 5, 4, 2, 0), 23, 2),
        ]:
            first = wires.partition(heights)
            self.assertEqual(w.profile(first), (23, rank, 0))
            self.assertEqual(w.price([first], 0), 23)
            self.assertEqual(w.price([first, last], 1), price)
            self.assertEqual(w.price([last, first], 1), price)

    def test_reflection_and_lift_depth(self):
        u = f.union.u
        for d in (1, 2, 3):
            n = 1 << d
            packet = set()
            sectors = set()
            for x, y in product(range(n), repeat=2):
                pair = ((x + y) % n, (x - y) % n)
                sectors.add(pair)
                packet.add((*pair, x >= n // 2))
            self.assertEqual(len(sectors), n * n // 2)
            self.assertEqual(len(packet), n * n)
            self.assertEqual(u.flags(u.reduce_flags([(0, 0)], depth=d))[-1], [])
            self.assertEqual(u.flags(u.reduce_flags([(n // 2, n // 2)], depth=d))[-1], [3])

    def test_exact_fibres(self):
        # Allow repetitions on both setting and clearing. Refine output
        # classes by all one-step actions until no pair can be separated.
        for table in product((0, 1), repeat=8):
            for clear in (False, True):
                colours = table
                while True:
                    label = {}
                    c = []
                    for m, v in enumerate(colours):
                        actions = [m | k for k in (1, 2, 4)]
                        if clear:
                            actions.extend(m & ~k for k in (1, 2, 4))
                        key = (v, *(colours[q] for q in actions))
                        c.append(label.setdefault(key, len(label)))
                    if len(set(colours)) == len(label):
                        break
                    colours = c
                keys = f.profile(list(table))
                if clear:
                    keys = [m & keys[0] for m in range(8)]
                self.assertEqual(len(set(keys)), len(label))
                self.assertEqual(len(set(zip(c, keys))), len(label))

    def test_clear_on_actual_lifts(self):
        ex = read()["unions"]["split"]
        u = f.union.u
        loops = next(r["loops"] for r in u.charts() if r["centre"] == ex["centre"])
        obs = [u.observe(loops, b) for b in ex["axes"]]
        values = [x for x, n in stream(obs, ex["level"], len(loops), range(256))]
        a, b = ex["masks"]
        self.assertTrue(a & b & ex["clear"])
        self.assertTrue(all(values[a | m] == values[b | m] for m in range(256)))
        self.assertEqual([values[m & ~ex["clear"]] for m in (a, b)], ex["after"])
        self.assertNotEqual(*ex["after"])

    def test_all_orders(self):
        rng = Random(235)
        m = 6
        for size in (0, 1, 3, 8, 24):
            for _ in range(6):
                records = [
                    (rng.randrange(64), rng.randrange(1, 64), rng.randrange(1, 10))
                    for _ in range(size)
                ]
                state = f.Support(m, False)
                for mask, u, c in records:
                    state.update([(u, [0])], mask, [c], 1)
                result = f.schedule(m, state.base, state.values)

                # Reprice every permutation using the uncompressed stopping test.
                def charge(order):
                    return sum(
                        c
                        for mask, u, c in records
                        if next(1 << j for j in order if (mask | u) >> j & 1) & u
                    )

                options = [(charge(v), v) for v in permutations(range(m))]
                cost, order = min(options)
                self.assertEqual(
                    (result["price"], result["order"], result["ties"]),
                    (cost, list(order), sum(x == cost for x, v in options)),
                )

    def test_actual_currents(self):
        # Evaluate the collision by matrix multiplication and commutators.
        a, b, before, k, x, y = read()["currents"]["example"]

        def observed(key, after):
            d, i, j = key
            word = [i, j, *f.indices(d ^ (1 << i) ^ (1 << j))]
            if after:
                word.append(k)
            value = 0
            for t in range(16):
                for u in range(1, 16):
                    if u & ~t:
                        continue
                    z = chiral.ch.matrix(t, u, word[0])
                    for r in word[1:]:
                        z = chiral.ch.bracket(z, chiral.ch.matrix(t, u, r))
                    value += u * z[1]
            return value

        self.assertEqual(
            [observed(v, h) for h in (False, True) for v in (a, b)], [before, before, x, y]
        )
        self.assertNotEqual(x, y)

    def test_rank_by_coefficients(self):
        # Expand the selected quintics symbolically. This uses no integer
        # evaluation points and a different prime from the main certificate.
        r = read()["fox"]
        types, basis, weights = f.pencil()
        self.assertEqual(r["weights"], weights)
        # Work with the ordinary Hessian, indexing only its first five rows.
        matrices = []
        for v in basis:
            mat = [[0] * 6 for i in range(6)]
            for (i, j), q in zip(types, v, strict=True):
                mat[i - 1][j - 1] += q
                mat[j - 1][i - 1] += q
            self.assertTrue(all(sum((k + 1) * x for k, x in enumerate(row)) == 0 for row in mat))
            matrices.append(mat)
        quadratics = list(combinations_with_replacement(range(6), 2))
        choices = list(combinations_with_replacement(combinations(range(5), 3), 2))
        monomials = list(combinations_with_replacement(range(6), 5))
        p = 1000003
        piv = {}
        for column in r["columns"]:
            q, h = divmod(column, len(choices))
            rows, cols = choices[h]
            coefficients = dict.fromkeys(monomials, 0)
            for sigma in permutations(cols):
                sign = (-1) ** sum(a > b for a, b in combinations(sigma, 2))
                for abc in product(range(6), repeat=3):
                    a = prod(matrices[k][i][j] for i, j, k in zip(rows, sigma, abc))
                    coefficients[tuple(sorted((*quadratics[q], *abc)))] += a * sign
            v = [x % p for x in coefficients.values()]
            for i in range(len(v)):
                if not v[i]:
                    continue
                if i not in piv:
                    inv = pow(v[i], -1, p)
                    piv[i] = [x * inv % p for x in v]
                    break
                v = [(a - v[i] * b) % p for a, b in zip(v, piv[i])]
        self.assertEqual(len(piv), 252)

    def test_archive(self):
        self.assertEqual(json.loads(f.render(f.run())), read())
