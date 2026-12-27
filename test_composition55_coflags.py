"""Check nested greedy bases and high collision counts independently."""

from collections import Counter
from itertools import combinations_with_replacement
from unittest import TestCase

import sympy as sp

from composition import jones_degree as jd
from composition.fiftyfive.coflags import Tilt, compatible
from composition.fiftyfour.common import past
from composition.fiftyfour.pivots import Filtration
from composition.fiftythree.atlas import cubic, quadratic, quartic


def leaders(g, F):
    # Independent row reduction on the projected coordinate prefixes.
    out = []
    rows = {}
    subs = {x: 0 for x in jd.INPUTS if str(x) not in F.key}
    for v, z in g.items():
        subs[v] = sp.expand(z.xreplace(subs))
        p = sp.Poly(subs[v], *jd.INPUTS)
        D = {
            "".join(str(t) * n for t, n in zip(jd.INPUTS, w, strict=True)): c
            for w, c in p.terms()
            if sum(w) > 1
        }
        while D:
            l = max(D, key=F.order)
            if l not in rows:
                rows[l] = D
                out.append(l)
                break
            vec = rows[l]
            alpha = D[l] / vec[l]
            for j, h in vec.items():
                D[j] = D.get(j, 0) - alpha * h
                if not D[j]:
                    del D[j]
    return out, subs


class Flags(TestCase):
    def test_program(self):
        for f in [quadratic, cubic, quartic]:
            g, r = f()
            A = Filtration("u")
            a, subs = leaders(g, A)
            for B in [Tilt("u"), Filtration("y")]:
                b, _ = leaders(g, B)
                self.assertTrue(compatible(a, b, A, B))
            for z, e in zip(r, jd.ORIGINAL, strict=True):
                self.assertEqual(sp.expand((z - e).xreplace(subs)), 0)

    def test_counts(self):
        row = past(55, "coflags")["quadratic"]
        for k, r in row.items():
            n = []
            for g, _, spare in r["seeds"]:
                counts = Counter(
                    "".join(sorted(x + y))
                    for x, y in combinations_with_replacement([*g, *"abdelnprstuy"], 2)
                    if len(x + y) > 9
                )
                self.assertEqual(len(spare), sum(counts.values()) - len(counts))
                if len(spare) >= 2:
                    n.append(g)
            self.assertEqual(
                len(n), {"aaarryyyy": 4, "aauuuuyyy": 0, "dduuuuuuu": 10}[k]
            )
