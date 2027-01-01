"""Recheck the pilot tariff, proof suffixes and the two obstruction thresholds."""

import json
from itertools import combinations
from pathlib import Path
from unittest import TestCase


def data(k, n):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign{k}/{n}.json").read_text()
    )


class RenewalChecks(TestCase):
    def test_gain(self):
        new = data(63, "renewal")
        for d, (p, records) in zip(
            data(62, "renewal_marks"), new["marks"], strict=True
        ):
            strict = []
            for old, (a, pair, blind) in zip(d["arms"], records, strict=True):
                early, late = old["plans"][:2]
                self.assertEqual(min(early[0], late[0]), pair[1][0])
                if pair[0][0] < pair[1][0]:
                    strict.append(a)
                for q in (pair, blind):
                    if q[0] is None:
                        self.assertEqual(p, 17)
                        self.assertIn(a, (2, 8, 11))
                        continue
                    w, _, plan, _ = q[0]
                    self.assertLessEqual(w, q[1][0])
                    codes = {i + 1: v for i, (v, k) in enumerate(plan)}
                    early = {
                        i * z % p for i in codes if not codes[i] for z in old["mixed"]
                    }
                    for i, oldcode in codes.items():
                        for r in old["both"]:
                            self.assertNotEqual(oldcode, codes[i * r % p])
                        for r in old["mixed"]:
                            j = i * r % p
                            self.assertNotEqual(oldcode, codes[j] if j in early else 0)
            self.assertEqual(strict, [] if p == 13 else [7, 11, 12])
        self.assertEqual(new["green"]["runs"], 432)
        self.assertEqual(new["green"]["old"]["price"], 26)

    def test_renewal_versus_veto(self):
        for k in range(2, 7):
            A = [(x, y) for x in range(k) for y in range(k)]
            test = [{u for u in A if u[g] != x} for g in (0, 1) for x in range(k)]

            def renew(J):
                return any(
                    set.intersection(*J[:i]) and set.intersection(*J[i:])
                    for i in range(1, len(J))
                )

            self.assertFalse(renew(test))
            self.assertTrue(all(renew(test[:i] + test[i + 1 :]) for i in range(2 * k)))
            p = (k + 2) // 2
            m = k - p + 1
            L = [
                set(range(p)) - {i} | set(range(p + i * m, p + i * m + m))
                for i in range(p)
            ]
            self.assertFalse(set.intersection(*L))
            U = set.union(*L)
            self.assertEqual(len(U), (k + 2) ** 2 // 4)
            self.assertTrue(
                all(set.intersection(*(e for e in L if x not in e)) for x in U)
            )

    def test_masks(self):
        for d, stage in zip(
            data(63, "renewal_clients"), data(62, "renewal_clients"), strict=True
        ):
            self.assertEqual(stage["opening"], d["opening"])
            opened = {n for n, _ in d["opening"]}
            for (w, arms, typed, suffix), best in zip(
                d["cells"], d["live"], strict=True
            ):
                for i, r in arms:
                    est = sum(
                        (k >> i & 1) << j for j, (_, k) in enumerate(d["opening"])
                    )
                    self.assertEqual((est ^ w).bit_count(), 1 - r)
                self.assertEqual(len(best[2]), min(len(row[2]) for row in suffix))
                for z, clean, order in typed + suffix:
                    self.assertFalse(opened & {n for n, k in order})
                    self.assertEqual(len({n for n, k in order}), len(order))
                    self.assertNotIn(clean, {n for n, k in order})
                    for (i, u), (j, v) in combinations(arms, 2):
                        if (z >> i ^ z >> j) & 1:
                            continue
                        self.assertGreater(
                            sum((k >> i ^ k >> j) & 1 for n, k in order), u + v
                        )
