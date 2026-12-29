from collections import Counter
from itertools import combinations_with_replacement, product
from unittest import TestCase

from composition.fiftyseven import conflicts as c, missed as m
from composition.fortyseven.common import past


class FullTape(TestCase):
    def test_histories(self):
        V = [1, 2, 4]
        known, late, optional = {}, {}, {}
        for s in product(V, repeat=3):
            optional.setdefault(s, set()).add(s)
            for i, n in enumerate(s):
                for d in range(1, n + 1):
                    D = list(s)
                    D[i] = next(j for j in range(1, 2 * n + 1) if not j % n and j != d)
                    known.setdefault((tuple(D), i, d), set()).add(s)
                    if d == n:
                        late.setdefault(tuple(D), set()).add(s)
                        optional.setdefault(tuple(D), set()).add(s)
        result = m.board(V)
        for tag, raw in zip(
            ("erased", "missed", "at_most"), (known, late, optional), strict=True
        ):
            self.assertEqual(
                result[tag]["histogram"],
                sorted(Counter(map(len, raw.values())).items()),
            )

    def test_whole_partition(self):
        for s in product((1, 2, 4, 6), repeat=3):
            for one in (False, True):
                D = {} if one else {-1: s}
                for j, v in enumerate(s):
                    if v % 2:
                        continue
                    L = list(s)
                    L[j] //= 2
                    D[j] = tuple(L)
                if not D:
                    continue
                P, _ = m.offers(s, D, False)
                for k, f in enumerate(
                    [lambda x: m.truth(x)[0], lambda x: m.truth(x)[1], m.truth, tuple]
                ):
                    W = Counter()
                    for i, r in D.items():
                        if i >= 0:
                            W[f(r)] += s[i] // 2
                    untested = max(W.values()) if one else W[f(s)]
                    self.assertEqual(P[k], sum(W.values()) - untested)
                self.assertEqual(m.offers(s, D, True)[0], [2 * z for z in P])

    def test_exceptional_families(self):
        for k in range(2, 7):
            E, O = c.census(k)
            H = {(one, x, r) for one, L in [(True, E), (False, O)] for x, r, *_ in L}
            for a in combinations_with_replacement(range(1, 7), k):
                for r in range(2, 2 * sum(a) + 1, 2):
                    for tag in [True, False]:
                        self.assertEqual(bool(c.check(a, r, tag)), (tag, a, r) in H)
            self.assertEqual(len(E), 1)
        self.assertIn(
            [[1, 1, 1, 2], 4], [w[:2] for w in past(57, "conflicts")[2]["records"][1]]
        )

    def test_disintegration(self):
        for z in past(57, "missed"):
            for h in range(2):
                self.assertEqual(
                    z["erased"]["fees"][h]["separate"],
                    z["at_most"]["fees"][h]["separate"],
                )
            self.assertFalse(z["erased"]["late"])
