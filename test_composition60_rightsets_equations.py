"""Reinsert the 81 transported commitments on original directed edges."""

import unittest
from collections import defaultdict

from composition.fiftyfive import fourthlight as lv
from composition.fiftyseven.rightsets import read
from composition.fiftyseven.rightsets_eml import close
from test_composition60_rightsets_eml import hitting


class Commitments(unittest.TestCase):
    def test_insert(self):
        g = lv.extend()
        nodes = sorted(g.nodes)
        names = {x: lv.name(g, x) for t in g.dates for x in t}
        for e, q in zip(
            read("rightsets_equations", 60),
            read("rightsets_eml", 60)["options"][:3],
            strict=True,
        ):
            self.assertEqual(e["aliases"], q["links"])
            T = q["transfer"]["certificate"]
            self.assertEqual(e["alone"], T["blocked"])

            def valid(ids, q=q, T=T):
                classes = defaultdict(list)
                for x in names:
                    classes[q["codes"][names[x]]].append(x)
                for i in ids:
                    t, j = T["offers"][i]
                    classes[j].append(nodes[t])
                root, _ = close(g.next, list(classes.values()))
                return len({root(v[0]) for v in classes.values()}) == len(classes)

            U = set(range(81))
            self.assertTrue(valid(U - set(e["drops"])))
            self.assertTrue(set(e["alone"]) <= set(e["drops"]))
            C = e["cores"]
            for row in C:
                self.assertFalse(valid(row))
                self.assertTrue(set(e["cover"]) & set(row))
                self.assertFalse(set(e["alone"]) & set(row))
            self.assertEqual(len(e["alone"]) + hitting(C), len(e["cover"]))
            self.assertEqual(
                len(e["alone"]) + hitting([row for row in C if len(row) == 2]),
                len(e["pair_price"]),
            )
            self.assertEqual(len(e["cover"]), len(e["drops"]))
            self.assertLessEqual(len(e["drops"]), len(T["remove"]))
