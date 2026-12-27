from itertools import permutations
from random import Random
from unittest import TestCase

from composition.fiftyfive.partialtail import instance, safe, subsets, take
from composition.fiftyfour.common import past


class PartialTail(TestCase):
    def test_orders(self):
        gen = Random(55)
        for n in range(2, 7):
            free = (1 << n) - 1
            for k in (3, 7):
                d = {i: [gen.randrange(4) for _ in range(k)] for i in range(1, free)}
                d[free] = [0] * k
                need = 0
                for p in permutations(range(n)):
                    cuts = [sum(1 << j for j in p[:m]) for m in range(1, n)]
                    need = max(need, min(max(d[c][i] for c in cuts) for i in range(k)))
                for z in range(4):
                    self.assertEqual(safe(list(d.items()), free, z, k), z >= need)

    def test_four(self):
        S, L, G, _ = instance()
        q = {tuple(i): v for i, v in past(55, "partialtail")["at_cut"]}
        self.assertEqual([x for x, w in q[3, 1][1]], [4, 8, 40])
        for i, (amt, (y, A, w)) in enumerate(q[3, 1][1][:2]):
            H = {x: S[x] for x in G[L[tuple(w)]] if set(y) <= set(x)}
            T = [take(x, subsets(len(w))[A]) for x in H if H[x] == min(H.values())]
            F = min(S[x] for x in G[L[T[0]]])
            self.assertEqual((min, max)[i](S[x] for x in T) - F, amt)
