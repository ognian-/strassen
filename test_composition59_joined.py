"""Independent order and subtree checks for sharing signed repayments."""

import unittest
from itertools import combinations, permutations, product

from composition.fiftynine._joined import connect, steiner
from composition.fiftynine.loops import inverse, ledger
from composition.fortyseven.common import past


def reduced(group):
    word = []
    for p in group:
        for i in p:
            if word and word[-1] == -i:
                word.pop()
            else:
                word.append(i)
    return word


class Sharing(unittest.TestCase):
    def test_orders(self):
        # Four chords between adjacent depths, with stem segments shared.
        cycles = [
            [1, 2, 3, 11, -4, -1],
            [1, 4, 5, 12, -2, -1],
            [1, 4, 6, 13, -8, -7],
            [7, 8, 9, 14, -4, -1],
        ]
        for c in product([1, -1], repeat=4):
            words = [w if a > 0 else inverse(w) for a, w in zip(c, cycles, strict=True)]
            best = min(len(reduced(order)) for order in permutations(words))
            merged, (required, _components, extra) = connect(
                list(zip(cycles, c, strict=True))
            )
            self.assertEqual(len(merged), best)
            self.assertEqual(len(merged), required + 2 * extra)
            self.assertEqual(ledger(merged), ledger([i for w in words for i in w]))

    def test_steiner(self):
        V = list(range(6))
        E = [(0, 1), (1, 3), (3, 4), (1, 2), (2, 5), (5, 4), (1, 4)]
        for size in (2, 3, 4, 5):
            for S in combinations(V, size):

                def enough(links, S=S):
                    component = {S[0]}
                    for _ in V:
                        for a, b in links:
                            if a in component or b in component:
                                component.update((a, b))
                    return component.issuperset(S)

                k = next(
                    n for n in range(len(V)) if any(map(enough, combinations(E, n)))
                )
                T = steiner(V, S, E)
                self.assertEqual(k, len(T))
                self.assertTrue(enough([E[j] for j in T]))

    def test_priced(self):
        data = past(59, "joined")
        self.assertEqual(len(data), 16)
        self.assertEqual(
            [x["with_visit"] for x in data],
            [
                312,
                312,
                314,
                314,
                408,
                378,
                424,
                396,
                400,
                412,
                390,
                434,
                432,
                426,
                400,
                416,
            ],
        )
        for x in data:
            u, s = x["dual"]
            minimum = 2 * ((u + 2 * s - 1) // (2 * s))
            self.assertEqual(x["cost"], minimum + 2 * (x["j"] in (21805, 24816)))
            self.assertEqual(sum(r[1] for r in x["tree"]), x["cost"])
            b = sum(r[2] + 2 * r[4] for r in x["tree"])
            self.assertLess(b, x["cost"])
            self.assertEqual(x["with_visit"], b + x["route"] + 2 * (x["j"] < 20000))
            self.assertEqual(len(x["path"]), x["with_visit"])
            a, d = x["pivot"], x["to"]
            pair = x["path"][a]
            self.assertEqual(pair[1], 2)
            self.assertEqual(x["path"][d][1:], [1, pair[4], pair[2], pair[3]])
