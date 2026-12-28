import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from unittest import TestCase

from sympy import Matrix

from composition.fiftysix import homeward as h


class Closure(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(Path("artifacts/campaign56/homeward.json").read_text())

    def test_explicit(self):
        sizes = []
        for w in self.info["witness"]:
            m = w["m"]
            p = list(range(2 * m))
            values = []
            rows = h.it.setup(m)[3]
            levels = []
            for k in w["open"] + w["return"]:
                self.assertIn(k, range(2 * m - 1))
                p[k], p[k + 1] = p[k + 1], p[k]
                levels.append(sum(i > j for i, j in combinations(p, 2)))
                values.append(rows[sum(2**j for j in (p + p)[k + 1 : k + 1 + m])])
            self.assertEqual(p, sorted(p))
            self.assertEqual(max(levels), w["cap"])
            self.assertEqual(
                abs(Matrix([values[j] for j in w["basis"]]).det(method="domain-ge")), 1
            )
            sizes.append([m, w["cap"], len(w["open"]), len(levels)])
        self.assertEqual(sizes, [[7, 13, 24, 30], [8, 11, 37, 48], [8, 13, 34, 42]])

    def test_prefix(self):
        # Independent check at length 36. Relax the consecutive-run condition
        # to five arbitrary gates. Keep actual line states and rational ranks.
        rows = h.it.setup(8)[3]
        counts = Counter()

        def rank(vectors):
            basis = {}
            for v in vectors:
                while any(v):
                    pivot = next(j for j, a in enumerate(v) if a)
                    if pivot not in basis:
                        basis[pivot] = v
                        break
                    u = basis[pivot]
                    v = [u[pivot] * a - v[pivot] * b for a, b in zip(v, u, strict=True)]
            return len(basis)

        def visit(p, seen, record):
            counts[len(record)] += 1
            self.assertLess(len(record), 7)
            for i in range(15):
                q = list(p)
                q[i], q[i + 1] = q[i + 1], q[i]
                S = seen | {i % 8}
                row = rows[sum(2**j for j in (q + q)[i + 1 : i + 9])]
                H = record + [row]
                changed = sum(
                    set(q[j + 1 : j + 9]) != set(range(j + 1, j + 9)) for j in S
                )
                blank = changed + max(0, 5 - len(S))
                if len(H) - rank(H) + blank <= 6:
                    visit(q, S, H)

        visit(list(range(16)), set(), [])
        self.assertEqual(max(counts), 6)
        self.assertEqual(
            self.info["excluded"], [[7, 14, 28, 8396063], [8, 18, 36, 244]]
        )
