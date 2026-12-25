import json
from collections import Counter
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import slides as a


class Directed(TestCase):
    def test_all_words(self):
        for p in range(2, 6):
            trees, m, index, moves, h = a.graph(p)
            d, _ = a.peel(moves, h)
            for i, tree in enumerate(trees):
                for out, l, k in a.rotations(tree):
                    j = index[a.P.matching(a.P.dyck(out))]
                    for back, x, y in [(False, i, j), (True, j, i)]:
                        cost, pivots = a.plans(m[i], l, k + 1, back)
                        self.assertEqual(cost, d[x, y])
                        if cost < 0:
                            continue
                        # Equality of multisets of labelled classes, stronger
                        # than comparing the two total shortest path counts.
                        actual = Counter(
                            a.fingerprint(w) for w in a.shortest(moves, d, x, y)
                        )
                        want = {
                            a.fingerprint(w): a.count_extensions(a.fingerprint(w))
                            for _, w in pivots
                        }
                        self.assertEqual(want, actual)

    def test_family(self):
        for b in ["", "()", "((()))", "()(()(()))", "()" * 50]:
            src = "()" * (len(b) // 2 + 1) + "(()" + b + ")"
            dst = "()" * (len(b) // 2 + 2) + "(" + b + ")"
            p = len(src) // 2
            d, q = a.plans(a.P.matching(src), p - 1, 1)
            self.assertEqual(d, len(b) + 1)
            self.assertEqual(1, len(q))
            self.assertEqual(a.sweep(a.P.matching(src), q[0][1]), a.P.matching(dst))

    def test_early(self):
        r = a.audit(6)
        self.assertEqual(
            json.loads(json.dumps(r)),
            json.loads((ARCHIVE / "slides.json").read_text())["6"],
        )
        self.assertEqual([r["double"], r["shortest_words"]], [420, 2867])
        self.assertEqual(sum(f["words"] for f in r["detours"]), 166)
        self.assertEqual(sum(f["exchanges"]["changed"] for f in r["detours"]), 89)

    def test_price(self):
        r = json.loads((ARCHIVE / "interchange.json").read_text())
        for s in r["base"], r["full"]:
            v = s["directions"]
            self.assertEqual(
                [v[k] for k in ("both", "fixed", "owed", "irreversible")],
                [5, 141, 13, 23],
            )
            ex = s["witness"]["11"]["exchanged"]
            self.assertEqual(
                [ex[k] for k in ("word", "read", "old", "after", "peak")],
                [504, 772627, 0, 1, [27, 27]],
            )
        self.assertEqual(r["full"]["pairs"]["11"]["exchanged"], 1026)
