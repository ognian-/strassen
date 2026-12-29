from collections import Counter
from itertools import permutations
from unittest import TestCase

from composition.fiftyseven import sixturns as a
from composition.fiftyseven import turncost as b
from composition.fortyseven.common import past


class TurnPrice(TestCase):
    def test_ties(self):
        D = past(57, "sixturns")
        self.assertEqual([x["separation"][0] for x in D], [16, 8, 48, 24])
        f = D[-1]["tied"]
        self.assertEqual(f["joint_gap"], 22)
        p, X = a.loops()
        B = [v for v in X if 2 * v[0] < p]
        self.assertEqual(len(B), 2880)
        for t in (2, 3):
            T = Counter((x[0] + x[1] + x[t]) // p for x in B)
            self.assertEqual([T[i] for i in range(6)], f["given_15"][t - 2][1])
        for x in X:
            floors = [sum(x[:k]) // p for k in range(7)]
            y = [-v % p for v in x[::-1]]
            self.assertTrue(
                all(
                    sum(y[:k]) // p == floors[6 - k] + k - floors[6]
                    for k in range(1, 6)
                )
            )

    def test_every_marginal_witness(self):
        D = past(57, "sixturns")
        Y = past(57, "turncost")
        for r in Y:
            n, mark, err, lost = r["case"]
            data = D[2 * (n - 5) + mark]
            C = next(row for row in data["separation"][1] if row[0] == err)
            if C[-1] is None:
                C = data["separation"][1][1 if n == 5 and mark else 0]
            for i, V in enumerate(r["amounts"]):
                if V is None:
                    self.assertEqual((n, mark, lost), (5, 0, 2))
                    continue
                W = V["queries"]
                self.assertEqual(len(set(W)), len(W))
                Q = sum(1 << j for j in W)
                self.assertGreater(
                    min((Q & clause).bit_count() for clause in C[-1]), lost
                )
                if i:
                    X, Z = b.replay(n - 1, V["path"])
                    self.assertEqual(Z, W)
                    if i == 2:
                        self.assertEqual(X, list(range(n - 1)))
        self.assertEqual(
            [r["amounts"][2]["total"] for r in Y if r["case"][:3] == [6, 0, 0]],
            [9, 12, 18],
        )

    def test_joint_route(self):
        J = past(57, "turnjoint")
        for r in J:
            self.assertEqual([v[0] for v in r["joint"]], [5, 6])
            self.assertEqual(r["joint"][1][1], [-13, 3, -4, 3])
        # Fresh check of the actual order and orientation colours
        # on the distinguishing layouts using the directly counted floors.
        p, X = a.loops()
        for mark in (0, 1):
            B = [v for v in X if not mark or v[0] * 2 < p]
            W = Counter(a.record(p, v) for v in B)
            C = set()
            for order in permutations(range(5)):
                k = 1 << order[0]
                u = k | (1 << order[1])
                y = u | (1 << order[2])
                z = y | (1 << order[3])
                h = u | (1 << order[3])
                for s in range(1 + mark):
                    first = Counter()
                    second = Counter()
                    for row, v in W.items():
                        a0, b0, c0, d0 = row[k], row[y], row[z], row[h]
                        if s:
                            a0, b0, c0, d0 = 1 - a0, 3 - b0, 4 - c0, 3 - d0
                        first[a0, b0, c0] += v
                        second[d0] += v
                    C.add((tuple(sorted(first.items())), tuple(sorted(second.items()))))
            self.assertEqual(len(C), 120 * (1 + mark))

    def test_bits(self):
        D = past(57, "tupleturns")
        self.assertEqual(
            [r[2]["worst"][1] for r in D["single"]],
            [[8, 5, 3, 2, 1], [13, 8, 5, 3, 2, 1]],
        )
        self.assertEqual(D["prefix"]["same_shortcut_different_third"], 360)
        self.assertEqual(
            [h["full"][-1] for h in D["pins"]], [[1, 0, 1], [1, 0, 0], [1, 0, 0]]
        )
        self.assertEqual(D["single"][1][1]["known"][0], [1, 308])
