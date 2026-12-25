from collections import Counter
from itertools import combinations
from unittest import TestCase

from composition.fiftyfour import _pages, _slices, incoming, saving, threearms
from composition.fiftyfour.common import past
from composition.fiftythree import spaced
from composition.fiftythree.streaming import Index, reverse


class CutTests(TestCase):
    def test_denial(self):
        x, y = (spaced.walk(t, 8) for t in (227, 192))
        self.assertEqual((x[2], y[2]), ((512, 2), (48, 0)))
        self.assertEqual(x[-1], y[-1])
        self.assertGreater(x[2][0] - 9 * y[2][0], 64)
        self.assertEqual(incoming.boundary(1367, 1)[0], [1367, 4102, 2051])

    def test_groups(self):
        r = past(54, "incoming")["roots"]
        self.assertEqual(sum(sum(t["depth"]) for t in r), 4057)
        self.assertEqual(sum(x["all"][0][3] > 0 for x in r), 16)
        for t in r:
            for j, x in enumerate(t["names"]):
                states, _, _, _ = incoming.boundary(x, 12)
                for k, v in enumerate([1, 4, 5, None, None, None, t["root"]]):
                    if v is not None:
                        self.assertEqual(
                            t["events"][2][j][k], states.index(v) if v in states else -1
                        )

    def test_front(self):
        for root in (1, 2, 4, 5):
            T = saving.tree(root, 3)
            nodes, _, _, paths = T
            marks = (len(nodes) - 1).bit_length()
            for b in (2, 7):
                for leave in (False, True):
                    for local in (False, True):
                        bill = None
                        seen = set(range(len(nodes)))
                        mandatory = {p[0] for p in paths}
                        optional = {
                            i for i, z in enumerate(nodes) if not leave or not z[1]
                        } - mandatory
                        for h in range(len(optional) + 1):
                            for q in combinations(optional, h):
                                s = mandatory.union(q)
                                missed = set()
                                touched = set()
                                for p in paths:
                                    z = 0
                                    for i in p:
                                        if i in s:
                                            z = 0
                                        if z <= b:
                                            touched.add(i)
                                        else:
                                            missed.add(i)
                                        z += nodes[i][0].bit_length()
                                if seen == touched and (not local or not missed):
                                    v = sum(
                                        marks + nodes[i][0].bit_length() + (not leave)
                                        for i in s
                                    )
                                    bill = min(bill, v) if bill is not None else v
                        a = saving.service(T, b, leave, local)
                        self.assertEqual(a[0] if a else None, bill)

    def test_coverage(self):
        work = Counter({(6, 4, 2): 5, (5, 2, 7): 3})
        # Test all covers in a tiny weight universe.
        T = _pages.cover(work)
        pages = sorted({x for p in T for x in p})
        B = 128
        m, q = max(
            (
                sum(h for p, h in T.items() if not set(v).isdisjoint(p))
                - _pages.priced(v)[1],
                v,
            )
            for i in range(len(pages) + 1)
            for v in combinations(pages, i)
            if _pages.priced(v)[0] <= B
        )
        _slices.check(T, 512 + B, m, set(q))
        r = past(54, "slices")
        self.assertEqual(
            [r["winners"][str(n)]["table"]["charge"][0] for n in _pages.CAPS[1:]],
            [1155355, 499910, 214262],
        )
        W = _pages.workload()
        for b in _pages.CAPS[1:]:
            a = Index(b)
            ref = r["layers"][str((1 << a.depth) - 1)]
            self.assertEqual(
                ref["visits"], sum(reverse(*z, a)[1][0] * p for z, p in W.items())
            )

    def test_order(self):
        x, y, key = threearms.compare((2, 5, 2), (1, 1, 1))
        self.assertEqual(y[:2], [22, 24])
        self.assertEqual(len(x), len({k % 27 for k in x}))
        self.assertEqual(key[-1], 4)
        prices = past(54, "turning")["tight"]
        self.assertTrue(all(v == 3**j for j, _, v in prices))
