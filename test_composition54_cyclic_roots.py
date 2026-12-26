"""Independent recovery checks at real roots and on the recorded adaptive trees."""

from fractions import Fraction
from itertools import accumulate, combinations, product
from unittest import TestCase

from composition.fiftyfour._cutdata import audit, row
from composition.fiftyfour.common import past
from composition.fiftyfour.prefixtrits import triples
from composition.fiftyfour.rootprices import universal
from composition.fiftyfour.twopositions import panel
from composition.fiftythree.rootmarks import frame
from composition.fiftytwo.histories import offset


class RootQuestions(TestCase):
    def test_incoming(self):
        for n in range(1, 9):
            for w in product((0, 1), repeat=n):
                x = row(w)
                y = audit(x)
                self.assertEqual((2**n * y - offset(w)) % 3 ** sum(w), 0)
                for k in range(n):
                    z = w[k:] + w[:k]
                    self.assertEqual(frame(z)[0], x.R[k])
                    self.assertEqual(w[k], int(bool(x.G[k])))
                if sum(w):
                    self.assertEqual(sum(Fraction(1, i) for i in x.g), sum(w))
                    self.assertEqual(sum(x.R), n * (n * n - sum(x.g)))
        self.assertEqual(past(54, "prefixtrits")["first"]["3"][0:3], [11, 1, 4])

    def test_ternary(self):
        for u in [(1,), (1, 1, 0), (1, 0, 1, 1)]:
            s = sum(u)
            seen = set()
            target = set()
            for code in product(range(3), repeat=s):
                n, pos = triples(s, code, u)
                h = 3 ** len(pos)
                old = sum(pow(2, k, h) * 3**j for j, k in enumerate(reversed(pos)))
                after = (3**s * old + (pow(2, n, h) - h) * offset(u)) * pow(
                    2, -len(u), h
                )
                seen.add(old % h)
                target.add((after % h, n))
            self.assertEqual(len(seen), 3**s)
            self.assertEqual(len(target), 1)

    def test_trees(self):
        for name in ("first", "stem", "gain"):
            _n, s, z, W, methods = past(54, "cutsaudit")[name]
            for label, ((f, d, _cost, qs, tree), _) in methods.items():
                self.assertEqual(f, len(qs))
                fixed = set()
                for i, w in enumerate(W):
                    x = row(tuple(map(int, w)))
                    self.assertEqual((x.s, x.z), (s, z))
                    pair = list(zip(x.g, x.R, strict=True))
                    readings = {
                        "gap": x.g,
                        "stem": x.G,
                        "displacement": x.R,
                        "both": pair,
                        "separate": pair + list(x.G),
                    }[label]
                    fixed.add(tuple(readings[j] for j in qs))
                    t = tree
                    depth = 0
                    while isinstance(t, list):
                        q, children = t
                        (t,) = [
                            child
                            for a, child in children
                            if (tuple(a) if isinstance(a, list) else a) == readings[q]
                        ]
                        depth += 1
                    self.assertLessEqual(depth, d)
                    self.assertEqual(t, i)
                self.assertEqual(len(fixed), len(W))

    def test_bounds(self):
        for n, stats, _ in past(54, "rootprices")["byLength"]:
            for l in ("gap", "displacement", "both"):
                self.assertEqual(
                    [(r[1], r[3]) for k, r in stats[l]["worst"]],
                    [(r[1], r[3]) for k, r in stats["gap"]["worst"]],
                )
            for s, (_, r) in enumerate(stats["gap"]["worst"]):
                if universal(n, s) is not None:
                    self.assertEqual(universal(n, s), r[1])
        self.assertEqual(
            max(
                v[3]
                for k, v in past(54, "incomingcuts")["byLength"][-1][1]["both"]["worst"]
            ),
            3,
        )
        self.assertEqual(len(past(54, "twopositions")["verified"]), 252)

    def test_two(self):
        for n in range(5, 35):
            by = {}
            for i, j in combinations(range(n), 2):
                w = tuple(int(k in (i, j)) for k in range(n))
                a = next(j for j in range(6) if pow(2, j, 9) == offset(w) % 9)
                r = tuple(frame(w[k:] + w[:k])[0] for k in range(n))
                cuts = panel(n, a)
                self.assertLessEqual(len(cuts), (n - 2) // 3)
                key = a, tuple(r[k] for k in cuts)
                self.assertEqual(by.setdefault(key, r), r)

    def test_lengths(self):
        a = past(54, "rulers")
        self.assertEqual([x[0] for x in a["impossible"]], [9, 12, 21, 24])
        complete = sorted(a["thresholds"] + a["padded"], key=lambda w: w[1])
        self.assertEqual([r[1] for r in complete], list(range(2, 572)))
        for r, n, paths, nd, hit, other in complete:
            p = 0
            W = set()
            lengths = []
            for path in paths:
                starts = list(accumulate(path, initial=p))
                W.update(starts)
                lengths.extend(b - a for a, b in combinations(starts, 2))
                p = starts[-1] + 1
            self.assertLessEqual(p, n)
            self.assertEqual(len(W) - len(paths), r)
            self.assertEqual(len(lengths), len(set(lengths)))
            self.assertEqual(len(lengths), nd)
            self.assertEqual(hit + other, n * (n - 1) // 2)
            if n % 2 == 0:
                self.assertLessEqual(sum(t + n // 2 in W for t in W), 1)
        self.assertGreater(Fraction(past(54, "rulerharmonics")["budgets"][1][-1]), 0)
