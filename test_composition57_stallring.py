import unittest
from collections import Counter
from itertools import combinations, pairwise, permutations
from math import comb

from composition.fiftyseven import stalldates as d
from composition.fiftyseven import stallring as s
from composition.fortyseven.common import past


class SignedTurns(unittest.TestCase):
    def test_live_and_guard(self):
        D = past(57, "stallring")
        self.assertEqual(len(D["guards"]), 10)
        self.assertTrue(all(b > a for _, _, a, b in D["guards"]))
        self.assertEqual(Counter(t["arity"] for t in D["contests"]), {42: 13, 44: 7})
        self.assertEqual(sum(r[2] for r in D["staged"]["pairs"]), 1)
        for i, (_, j, params, base, root) in enumerate(s.instances()):
            for k in (0, 1):
                u, p, _ = s.pairset(params, root, base[j + 2 * k])
                data = D["contests"][2 * i + k]
                self.assertEqual(data["admissible"], list(map(list, p)))
                for a in d.drivers(3):
                    w = s.path(root[0], u, p, s.double(3, a))
                    self.assertEqual(len(w), 18)
                    self.assertEqual(s.local(params[2], root, w)[-1], root)
                    self.assertEqual(
                        s.wordtrace(params, base, j, w)[:2], data["full_check"][:2]
                    )

    def test_loose_paths(self):
        _, j, params, base, root = next(s.instances())
        u, p, _ = s.pairset(params, root, base[j])
        all0 = set(permutations((1, 2, 2, 0, 3, 3, 3)))
        self.assertEqual(len(all0), 420)
        paired = Counter()
        direct = Counter(
            [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3), (3, 0), (3, 1), (3, 2)]
        )
        for body in sorted(all0):
            trail = (0, 1, *body, 0)
            raw = s.path(root[0], u, p, trail)
            self.assertEqual(s.local(params[2], root, raw)[-1], root)
            if Counter(pairwise(trail)) == direct:
                paired[
                    tuple(
                        int(trail[trail.index(i) - 1 if i else -2] == 3)
                        ^ int(trail[trail.index(i) + 1] == 3)
                        for i in range(3)
                    )
                ] += 1
        self.assertEqual(len(paired), 7)
        self.assertEqual(set(paired.values()), {2})
        self.assertNotIn((0, 0, 0), paired)

    def test_fixed(self):
        for row in past(57, "stalldates")["bills"]:
            r = row["r"]
            W = [s.double(r, a) for a in d.drivers(r)]
            for j in range(2):
                size = len(row["plans"][j][0][0])
                self.assertEqual(row["plans"][j][1][0], r - 1 + j)
                self.assertEqual(size, ((3 * r - 2) // 2 - (r == 4)) if j else r - 1)
                if r <= 5:
                    for m in combinations(range(2, 3 * r), size - 1):
                        self.assertTrue(
                            any(
                                sum(x[t] != y[t] for t in m) <= j
                                for x, y in combinations(W, 2)
                            )
                        )
            self.assertEqual(row["adjacent"], len(set(d.swap_windows(r))))
            self.assertEqual(
                row["minimal"], row["adjacent"] + r - 1 + len(row["extra"])
            )

    def test_lost_step(self):
        for r in range(3, 10):
            for a in d.drivers(r):
                w = s.double(r, a)
                for failure in range(1, r):
                    j = 1
                    for i in range(1, r):
                        b = (
                            int(w[j + 2] == (i + 1) % r)
                            if i == failure
                            else int(w[j + 1] == r)
                        )
                        self.assertEqual(a[i], b)
                        j += 1 + b
                        self.assertEqual(w[j], (i + 1) % r)
                self.assertEqual(sum(s.turns(a)) % 2, 1)
            self.assertEqual(
                len(d.drivers(r)), sum(comb(r, k) for k in range(1, r + 1, 2))
            )
