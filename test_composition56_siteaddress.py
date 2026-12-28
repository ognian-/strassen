import json
import unittest
from itertools import combinations
from math import gcd
from pathlib import Path

from sympy import Matrix, isprime

from composition.fiftyfive.ulamrank import smith
from composition.fiftysix.siteaddress import review, schedules, table


class TestSiteAddress(unittest.TestCase):
    def test_table(self):
        for m in (3, 4):
            T, _, _, D, allowed = table(m)
            for key, shifts in schedules(m):
                if key not in ("base", "0", "0_1", "2_4", "tied3"):
                    continue
                q = review(m, shifts)
                a = [(sum(t), sum(shifts[i] for i in t)) for t in T]
                E = Matrix([[int(t == k) for t in a] for k in sorted(set(a))])
                B = Matrix(D).col_join(E)
                for name, X in (
                    ("all", B),
                    ("allowed", B[:, [i for i, v in enumerate(allowed) if v]]),
                ):
                    d = smith(X)
                    self.assertEqual(
                        [X.cols - len(d), [v for v in d if v > 1]], q[name]
                    )

    def test_actual(self):
        data = json.loads(Path("artifacts/campaign56/siteaddress.json").read_text())
        for n, b in data.items():
            n = int(n)
            m = n // 2
            for record in b["bands"].values():
                for group, bank in record["labels"].items():
                    level, key, step = group.split("/")
                    inc = dict(schedules(m))[key]
                    ok = {
                        sum(1 << j for j in w)
                        for w in combinations(range(n), m)
                        if any(
                            all(gcd(i * int(step) + s, 6) == 1 for i in w)
                            for s in range(6)
                        )
                    }
                    self.assertEqual(
                        ok - set(record["visits"][group][2]), {x for x, v in bank}
                    )
                    for mask, (r, j) in bank:
                        h = 4 * r // m
                        self.assertEqual(h % 6, int(step))
                        self.assertTrue(1 < j <= h // 2)
                        delta = 6 * (h // 48 if int(level) else 1)
                        for c in (1, 2):
                            first = (2 * r - 1) ** 2 + c + j - (c - 1) - 1
                            word = sum(
                                int(isprime(first + i * h + v * delta)) << i
                                for i, v in enumerate(inc)
                            )
                            self.assertEqual(mask, word)
