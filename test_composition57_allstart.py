from functools import lru_cache
from unittest import TestCase

from composition.fiftyfour._excess import replay
from composition.fiftyseven import allstart as a
from composition.fiftythree._cut import check
from composition.fortyseven.common import past


class Population(TestCase):
    def test_histogram(self):
        z = past(57, "allstart")
        d = z["table"]
        T, sizes = a.unpack(d)

        @lru_cache(None)
        def intersection(u, v):
            if u == v:
                return sizes[u]
            if not u or not v:
                return 0
            return sum(intersection(q, T[v].get(k, 0)) for k, q in T[u].items())

        groups = z["populations"]
        self.assertEqual(len(T), 3957)
        self.assertEqual([r["improved"] for r in groups], [16329600, 15552000])
        self.assertEqual(sum(r["actual"][-1] for r in groups), 523560960)
        self.assertEqual(intersection(d["roots"][10], d["roots"][32]), 0)
        for j, r in enumerate(groups):
            roots = d["roots"][22 * j : 22 * j + 22]
            for x in range(11):
                for y in range(11):
                    self.assertEqual(
                        intersection(roots[x], roots[11 + y]),
                        sum(
                            n
                            for v, w, n in r["distribution"]
                            if v <= x + 4 and w <= y + 4
                        ),
                    )
            self.assertEqual(r["savings"][1], [1, r["improved"]])
            self.assertTrue(all(0 <= w - v <= 1 for v, w, n in r["distribution"]))

    def test_replay(self):
        z = past(57, "allstart")
        lookup = a.classifier(z["table"])
        S, P = list(a.c.source())[2][2:]
        p = P[1]
        for j, row in enumerate(z["populations"]):
            old = past(56, "crosscuts")["groups"][j]
            self.assertEqual(lookup(old["example"]), (j, 4, 4))
            self.assertEqual(lookup(old["last"]), (j, 14 - j, 14))
            start, count, script = row["early"]
            self.assertEqual(lookup(start), (j, 5, 6))
            self.assertEqual(count, 21)
            out = []
            for l, (v, (actions, fees)) in enumerate(
                zip(zip(*start, strict=True), script, strict=True)
            ):
                w, c = replay(S, l, p, check(S, l, p, v), v, actions)
                self.assertEqual(c, fees)
                self.assertEqual(c[-1], 0)
                self.assertLessEqual(max(c), 3)
                out.append(w)
            self.assertTrue(all(not y & ~x for x, y in zip(*out, strict=True)))
            self.assertEqual(sum(len(x[0]) for x in script), 5)
