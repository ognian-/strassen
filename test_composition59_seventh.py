"""Literal address tests after reopening six invertible cells."""

import unittest
from collections import Counter
from itertools import product

from composition.fortyseven.common import past


def t(a, b):
    return (a & b).bit_count() % 2


class Seventh(unittest.TestCase):
    def test_return(self):
        for u, v, h in zip(
            past(59, "six"), past(59, "sixlift"), past(59, "seventh"), strict=True
        ):
            n = u["n"]
            self.assertEqual(past(57, "voidcells")[6 - n]["stages"][6][1], u["stages"])
            self.assertEqual(sum(u["statuses"].values()), u["words"])
            self.assertEqual(len(u["classes"]), 1554 if n == 5 else 1052)
            live = set()
            for (i, c, case, *_rest), (_d, L) in zip(
                v["classes"], u["classes"], strict=True
            ):
                if case == "live":
                    live.add(i)
                self.assertEqual(c, len(L))
                for w in L:
                    row = [a // 16 ^ (a % 16) for a in w]
                    self.assertEqual(
                        6, sum(t(x, y) for x, y in product(row[:n], row[n:]))
                    )
            self.assertEqual(live, {i for i, *_r in h["live"]})
            self.assertEqual(
                h["outcomes"], {"lines": 44} if n == 5 else {"extra": 536, "tests": 12}
            )
            if n == 5:
                continue
            outcomes = Counter()
            cycles = Counter()
            for i, _c, k, L in h["live"]:
                if i not in (998, 1008):
                    continue
                self.assertEqual(k, "finite")
                for _vals, checks in L:
                    for w, (z, trials) in zip(u["classes"][i][1], checks, strict=True):
                        self.assertEqual(z, "tests")
                        self.assertEqual(sum(m[2] == "accepted" for m in trials), 1)
                        for x, y, status, e, *data in trials:
                            if status != "accepted":
                                self.assertEqual(status, "direct")
                                outcomes[e] += 1
                                continue
                            a, b, count, (R, S, k) = data[0]
                            self.assertEqual(count, 10)
                            cycles[i, k] += 1
                            for leg, origin, seq, extra in (
                                (w[:4], a, R, x),
                                (w[4:], b, S, y),
                            ):
                                observed = {
                                    tuple(sorted(q ^ origin for q in v))
                                    for v in [*(divmod(q, 16) for q in leg), extra]
                                }
                                expected = {
                                    tuple(
                                        sorted(
                                            (
                                                seq[h] ^ seq[(h + 1) % 5],
                                                seq[(h + 2) % 5] ^ seq[(h + 4) % 5],
                                            )
                                        )
                                    )
                                    for h in range(5)
                                }
                                self.assertEqual(observed, expected)
                                self.assertEqual(
                                    {q for e in observed for q in e},
                                    set(range(1, 16)) - set(seq),
                                )
                            for h, j in product(range(5), repeat=2):
                                self.assertEqual(
                                    t(R[h], S[j]), (j - 2 * h) % 5 in [0, 1]
                                )
            self.assertEqual(
                cycles, {(998, 0): 4, (998, 1): 4, (1008, 0): 2, (1008, 1): 2}
            )
            self.assertEqual(
                outcomes, {"1/5": 4, "-1 + 2*sqrt(5)/5": 4, "-1 - 2*sqrt(5)/5": 4}
            )
