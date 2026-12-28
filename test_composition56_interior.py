"""Recompute the winning workloads on abstract ideals, then extend the e price."""

import unittest
from collections import Counter

from composition.fiftyfive import seedlookup as lv
from composition.fiftysix import idleclocks as tt
from composition.fiftysix import interior as ii


def alternative(w):
    # First seed with a delayed i. The other seed exchanges e's two children.
    if w == "bdfg":
        return 12
    value = 0
    for bit, x in enumerate(["a", "b", "d", "f", "h", "k", "mi", "o", "gjln"]):
        for j in x:
            if j in w and not (j == "i" and any(v in w for v in "ahk")):
                value ^= 1 << bit
    return value


class Interior(unittest.TestCase):
    def test_histories(self):
        H, _, _ = tt.ideals()
        for code, counts, target in [
            (ii.branch, [6033, 6033], 4),
            (alternative, [6037, 6037], 2),
            (ii.ten, [5895, 6064], 1),
            (ii.eleven, [5868, 6037], 4),
        ]:
            common = code in (ii.ten, ii.eleven)
            traffic = [0, 0]
            surcharge = 0
            edges = {}
            for level in H:
                occupied = {}
                for seed in range(2):
                    for w in level:
                        path = "".join(lv.swap(j) for j in w) if seed else w
                        mask = "ac"[1 - seed]
                        ledger = code(mask) if common else (511 if seed else 0)
                        flips = 0
                        for j, b in enumerate(path, 1):
                            mask = "".join(sorted(mask + b))
                            expected = (
                                code(mask)
                                if common
                                else (511 if seed else 0) ^ code("".join(sorted(w[:j])))
                            )
                            self.assertEqual(
                                edges.setdefault((ledger, b), expected), expected
                            )
                            flips += (ledger ^ expected).bit_count()
                            ledger = expected
                        self.assertEqual(occupied.setdefault(ledger, mask), mask)
                        self.assertLessEqual(flips, len(w))
                        traffic[seed] += flips
                        if w == "ei":
                            surcharge += flips
            self.assertEqual(traffic, counts)
            self.assertEqual(surcharge, target)

    def test_continuation(self):
        g, _, _, one, two, _ = lv.panel()
        table = {}
        for w, m in one.items():
            table[0, m] = alternative(w)
            table[1, two[lv.swap(w)]] = 511 ^ alternative(w)
        result = lv.replay(g, True, table, 9)
        self.assertEqual(result["total"], 12074)
        self.assertEqual(result["graph"], [6272, 26179, 3122, 236, 262, 263])

    def test_savings(self):
        h, _, _ = tt.ideals()
        n = Counter("".join(sorted(w)) for a in h for w in a)
        for k, r in {
            "ehm": 3,
            "abhm": 12,
            "ehim": 6,
            "ahmn": 4,
            "aeil": 5,
            "abel": 8,
        }.items():
            self.assertEqual(n[k], r)
        for k, n, target in [
            ("h", 3, 6033),
            ("e", 3, 6037),
            ("h", 6, 5970),
            ("e", 6, 5974),
        ]:
            subsets = [set()]
            for x, v in tt.P.items():
                if not v and x != k:
                    subsets += [s | {x} for s in subsets]
            base = sum(len(w) - (k in w) for a in h for w in a)
            best = max(
                ii.lower(k, S)
                for S in subsets
                if len(S) <= n and (len(S) != 3 or "a" in S or n > 3)
            )
            self.assertEqual(base - best, target)
